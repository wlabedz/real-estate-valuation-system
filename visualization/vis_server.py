import psycopg2
import geopandas as gpd
import pandas as pd
from shapely.geometry import Point
import folium
import requests
import seaborn as sns
import os
from folium.plugins import BeautifyIcon
import tempfile
from flask import Flask, request, jsonify
from flask_cors import CORS
from shapely.geometry import Polygon, MultiPolygon
from dotenv import load_dotenv
import os

load_dotenv()

user = os.getenv('PG_USER')
password = os.getenv('PG_PASSWORD')
host = os.getenv('PG_HOST')        
port = os.getenv('PG_PORT')             
database = os.getenv('PG_DATABASE')

conn_params = {
    "host": host,
    "port": port,
    "dbname": database,
    "user": user,
    "password": password
}

ors_api_key = os.getenv('ORS_API_KEY')
transport_mode = "foot-walking"

from folium.plugins import HeatMap
import matplotlib
matplotlib.use('Agg')  
import matplotlib.pyplot as plt

import numpy as np
import re

def to_float(x):
    if pd.isna(x):
        return None
    if isinstance(x, (int, float)):
        return x
    x_clean = re.sub(r"[^\d,\.]", "", str(x))
    x_clean = x_clean.replace(",", ".")
    try:
        return float(x_clean)
    except:
        return None

def to_int_rooms(x):
    if pd.isna(x):
        return None
    if isinstance(x, int):
        return x
    if "-" in str(x):
        return None
    x_clean = re.sub(r"[^\d]", "", str(x))
    try:
        return int(x_clean)
    except:
        return None

def get_lat_lon(df, src):
    if src == "otodom":
        lat_col = None
        lon_col = None
        for col in df.columns:
            if col.lower() == "loc_lat":
                lat_col = col
            if col.lower() == "loc_lon":
                lon_col = col
        df['final_lat'] = df[lat_col]
        df['final_lon'] = df[lon_col]
    elif src == "sprzedajemy":
        df['final_lat'] = df['Loc_lat']
        df['final_lon'] = df['Loc_lon']
    return df

def load_apartments(dates, conn):
    frames = []
    for d in dates:
        for source in ["otodom", "sprzedajemy"]:
            table = f"apartments_{source}_{d}"
            try:
                df = pd.read_sql(f'SELECT * FROM "{table}"', conn)
                df.columns = [c.lower() for c in df.columns]

                if source == "otodom":
                    if "loc_lat_bez_ul" in df.columns or "loc_lat" in df.columns:
                        df["lat"] = df.get("loc_lat_bez_ul", df.get("loc_lat"))
                    if "loc_lon_bez_ul" in df.columns or "loc_lon" in df.columns:
                        df["lon"] = df.get("loc_lon_bez_ul", df.get("loc_lon"))
                else:  
                    if "loc_lat" in df.columns:
                        df["lat"] = df["loc_lat"]
                    if "loc_lon" in df.columns:
                        df["lon"] = df["loc_lon"]

                df["date"] = d
                df["source"] = source

                if "price" not in df.columns or "area" not in df.columns:
                    continue
                df["area"] = df["area"].apply(to_float)
                df["price"] = df["price"].apply(to_float)
                if "rooms" in df.columns:
                    df["rooms"] = df["rooms"].apply(to_int_rooms)

                df = df[df["area"] > 0]
                df["price_m2"] = df["price"] / df["area"]

                frames.append(df)

                print(f"Loaded {len(df)} records from {table}")
            except Exception as e:
                print(e)
                print(f"Table {table} does not exist or error occurred.")

    if not frames:
        return pd.DataFrame()
    
    df_all = pd.concat(frames, ignore_index=True)

    df_all = df_all[df_all["price"].apply(lambda x: isinstance(x, (int, float)) and x > 10000)]
    df_all = df_all[df_all["area"].apply(lambda x: isinstance(x, (int, float)) and x < 1000)]

    return df_all


import datetime
def convert_to_date(date_str):

        year = date_str[:4]
        month = date_str[4:6]
        day = date_str[6:]
        
        month_name = datetime.date(int(year), int(month), int(day)).strftime('%B')


        return month_name + ', ' + year


import matplotlib.pyplot as plt
import matplotlib.dates as mdates
import base64
from io import BytesIO
import pandas as pd
import numpy as np
import plotly.graph_objects as go
import plotly.express as px
from plotly.subplots import make_subplots
import json
import numpy as np
import datetime


def calculate_overall_metrics(df_all):
    df_t = df_all.groupby("date").agg({
        "price_m2": ["mean", "median", "count", "std"],
        "price": ["mean", "count"],
        "area": "mean",
        "rooms": lambda x: x.dropna().mean() if len(x.dropna()) > 0 else None
    }).reset_index()

    df_t.columns = ['date', 'avg_price_m2', 'median_price_m2', 'offer_count', 'price_m2_std',
                            'avg_total_price', 'total_offers', 'avg_area', 'avg_rooms']
    
    return df_t

def create_overall_trend_chart(df_all):

    df_t = calculate_overall_metrics(df_all)
    fig = go.Figure()

    dates = [convert_to_date(d) for d in df_t['date']]
    prices = df_t['avg_price_m2']
    offers = df_t['offer_count']
    colors = px.colors.qualitative.Set3

    fig.add_trace(go.Scatter(
        x=dates,
        y=prices,
        mode='lines+markers',
        name='Average Price per m²',
        line=dict(width=3, color=colors[0]),
        marker=dict(size=8, color=colors[0]),
        hovertemplate="Date: %{x}<br>Price: %{y:,.0f} PLN/m²<extra></extra>"
    ))

    fig.add_trace(go.Scatter(
        x=dates,
        y=offers,
        mode='lines+markers',
        name='Number of Offers',
        line=dict(width=3, color=colors[1]),
        marker=dict(size=8, color=colors[1]),
        yaxis='y2',
        hovertemplate="Date: %{x}<br>Offers: %{y}<extra></extra>"
    ))

    fig.update_layout(
        title={
            'text': 'Overall Market Price Trend in Kraków',
            'x': 0.5,
            'xanchor': 'center',
            'font': {'size': 20, 'color': '#f5f5f5'}
        },
        plot_bgcolor='#2d2d2d',
        paper_bgcolor='#2d2d2d',
        font=dict(color='#f5f5f5'),
        xaxis=dict(
            title='Period',
            gridcolor='rgba(255,255,255,0.1)',
            color='#a0a0a0'
        ),
        yaxis=dict(
            title='Price [PLN/m²]',
            gridcolor='rgba(255,255,255,0.1)',
            color='#a0a0a0',
            tickformat=',.0f'
        ),
        yaxis2=dict(  
            title='Number of Offers',
            overlaying='y',    
            side='right',     
            showgrid=False,
            color='#a0a0a0'
        ),
        legend=dict(
            bgcolor='rgba(45,45,45,0.8)',
            bordercolor='#f5f5f5',
            borderwidth=1
        ),
        hovermode='x unified',
        height=500
    )

    return fig.to_html(include_plotlyjs='cdn', div_id='overall-trend-chart')

def calculate_trend_metrics(df_all, gdf_sim):
    df_trends = (
        df_all.groupby(["date", "kod_sim"])
        .agg({
            "price_m2": ["mean", "median", "count", "std"],
            "price": ["mean", "count"],
            "area": "mean",
            "rooms": lambda x: x.dropna().mean() if len(x.dropna()) > 0 else None
        })
        .reset_index()
    )
    
    df_trends.columns = ['date', 'kod_sim', 'avg_price_m2', 'median_price_m2', 'offer_count', 
                        'price_m2_std', 'avg_total_price', 'total_offers', 'avg_area', 'avg_rooms']
    
    df_trends = df_trends.merge(
        gdf_sim[['ogc_fid', 'nazwa_sim']], 
        left_on='kod_sim', 
        right_on='ogc_fid', 
        how='left'
    )
    
    district_metrics = []
    
    for kod_sim in df_trends['kod_sim'].unique():
        district_data = df_trends[df_trends['kod_sim'] == kod_sim].sort_values('date')
        
        if len(district_data) < 2:
            continue
            
        nazwa_sim = district_data['nazwa_sim'].iloc[0]
        
        prelast_price = district_data['avg_price_m2'].iloc[-2]
        last_price = district_data['avg_price_m2'].iloc[-1]
        price_change_pct = ((last_price - prelast_price) / prelast_price) * 100 if prelast_price > 0 else 0
        
        prelast_offers = district_data['offer_count'].iloc[-2]
        last_offers = district_data['offer_count'].iloc[-1]
        activity_change_pct = ((last_offers - prelast_offers) / prelast_offers) * 100 if prelast_offers > 0 else 0
        
        volatility = (district_data['avg_price_m2'].std() / district_data['avg_price_m2'].mean()) * 100
        
        if len(district_data) >= 3:
            recent_avg = district_data['avg_price_m2'].iloc[-2:].mean()
            older_avg = district_data['avg_price_m2'].iloc[:2].mean()
            momentum = ((recent_avg - older_avg) / older_avg) * 100 if older_avg > 0 else 0
        else:
            momentum = price_change_pct
            
        liquidity_score = district_data['offer_count'].mean() / max(district_data['offer_count'].std(), 1)
        
        district_metrics.append({
            'kod_sim': kod_sim,
            'nazwa_sim': nazwa_sim,
            'current_price_m2': last_price,
            'price_change_pct': price_change_pct,
            'activity_change_pct': activity_change_pct,
            'volatility': volatility,
            'momentum': momentum,
            'liquidity_score': liquidity_score,
            'avg_offers_per_period': district_data['offer_count'].mean(),
            'total_periods': len(district_data),
            'trend_data': district_data[['date', 'avg_price_m2', 'offer_count', 'median_price_m2']].to_dict('records')
        })
    
    return district_metrics

def create_trends_visualization(district_metrics, first, selected_districts=None, chart_type='price_trends'):

    if not selected_districts:
        selected_districts_momentum = [d['kod_sim'] for d in district_metrics]
    else:
        selected_districts_momentum = selected_districts
    
    if str(first) == 'True':
        sorted_by_change = sorted(district_metrics, key=lambda x: abs(x['price_change_pct']), reverse=True)
        selected_districts_momentum = [d['kod_sim'] for d in sorted_by_change[:6]]
        
    selected_data_momentum = [d for d in district_metrics if d['kod_sim'] in selected_districts_momentum]
    
    if chart_type == 'price_trends':
        return create_price_trends_chart(selected_data_momentum)
    elif chart_type == 'market_activity':
        return create_market_activity_chart(selected_data_momentum)
    elif chart_type == 'volatility_analysis':
        return create_volatility_analysis_chart(selected_data_momentum)
    elif chart_type == 'momentum_heatmap':
        return create_momentum_heatmap(selected_data_momentum)
    
    return create_price_trends_chart(selected_data_momentum)

def create_price_trends_chart(selected_data):
    fig = go.Figure()
    
    colors = px.colors.qualitative.Set3
    
    for i, district in enumerate(selected_data):
        trend_data = district['trend_data']
        dates = [d['date'] for d in trend_data]
        prices = [d['avg_price_m2'] for d in trend_data]
        
        formatted_dates = [convert_to_date(date) for date in dates]
        
        color = colors[i % len(colors)]
        
        fig.add_trace(go.Scatter(
            x=formatted_dates,
            y=prices,
            mode='lines+markers',
            name=district['nazwa_sim'],
            line=dict(width=3, color=color),
            marker=dict(size=8, color=color),
            hovertemplate=f"<b>{district['nazwa_sim']}</b><br>" +
                         "Date: %{x}<br>" +
                         "Price: %{y:,.0f} PLN/m²<br>" +
                         f"Change: {district['price_change_pct']:+.1f}%<br>" +
                         "<extra></extra>"
        ))
    
    fig.update_layout(
        title={
            'text': 'Market Price Trends Comparison',
            'x': 0.5,
            'xanchor': 'center',
            'font': {'size': 20, 'color': '#f5f5f5'}
        },
        plot_bgcolor='#2d2d2d',
        paper_bgcolor='#2d2d2d',
        font=dict(color='#f5f5f5'),
        xaxis=dict(
            title='Period',
            gridcolor='rgba(255,255,255,0.1)',
            color='#a0a0a0'
        ),
        yaxis=dict(
            title='Price [PLN/m²]',
            gridcolor='rgba(255,255,255,0.1)',
            color='#a0a0a0',
            tickformat=',.0f'
        ),
        legend=dict(
            bgcolor='rgba(45,45,45,0.8)',
            bordercolor='#f5f5f5',
            borderwidth=1
        ),
        hovermode='x unified',
        height=500
    )
    
    return fig.to_html(include_plotlyjs='cdn', div_id='price-trends-chart')

def create_market_activity_chart(selected_data):
    fig = make_subplots(
        rows=2, cols=1,
        subplot_titles=('Price Trends', 'Market Activity (Offer Count)'),
        vertical_spacing=0.1,
        shared_xaxes=True
    )
    
    colors = px.colors.qualitative.Set3
    
    for i, district in enumerate(selected_data):
        trend_data = district['trend_data']
        dates = [convert_to_date(d['date']) for d in trend_data]
        prices = [round(d['avg_price_m2'],2) for d in trend_data]
        offers = [d['offer_count'] for d in trend_data]
        
        color = colors[i % len(colors)]
        
        fig.add_trace(go.Scatter(
            x=dates, y=prices,
            mode='lines+markers',
            name=f"{district['nazwa_sim']}",
            line=dict(width=2, color=color),
            showlegend=False
        ), row=1, col=1)
         
        fig.add_trace(go.Scatter(
            x=dates, y=offers,
            mode='lines+markers',
            name=district['nazwa_sim'],
            line=dict(width=2, color=color),
            marker=dict(size=6, color=color)
        ), row=2, col=1)
    
    fig.update_layout(
        title={
            'text': 'Price vs Market Activity Analysis',
            'x': 0.5,
            'font': {'size': 20, 'color': '#f5f5f5'}
        },
        plot_bgcolor='#2d2d2d',
        paper_bgcolor='#2d2d2d',
        font=dict(color='#f5f5f5'),
        height=600
    )
    
    fig.update_xaxes(gridcolor='rgba(255,255,255,0.1)', color='#a0a0a0')
    fig.update_yaxes(gridcolor='rgba(255,255,255,0.1)', color='#a0a0a0')
    
    return fig.to_html(include_plotlyjs='cdn', div_id='activity-chart')

def create_volatility_analysis_chart(district_metrics):
    fig = go.Figure()
    
    names = [d['nazwa_sim'] for d in district_metrics]
    volatilities = [d['volatility'] for d in district_metrics]
    returns = [d['price_change_pct'] for d in district_metrics]
    current_prices = [d['current_price_m2'] for d in district_metrics]
    
    fig.add_trace(go.Scatter(
        x=volatilities,
        y=returns,
        mode='markers',
        marker=dict(
            size=[p/1000 for p in current_prices],  
            color=current_prices,
            colorscale='Viridis',
            showscale=True,
            colorbar=dict(title="Current Price [PLN/m²]")
        ),
        text=names,
        hovertemplate="<b>%{text}</b><br>" +
                     "Volatility: %{x:.1f}%<br>" +
                     "Price Change: %{y:.1f}%<br>" +
                     "Current Price: %{marker.color:,.0f} PLN/m²<br>" +
                     "<extra></extra>"
    ))
    
    fig.add_hline(y=np.mean(returns), line_dash="dash", line_color="gray", opacity=0.5)
    fig.add_vline(x=np.mean(volatilities), line_dash="dash", line_color="gray", opacity=0.5)
    
    fig.update_layout(
        title={
            'text': 'Risk vs Return Analysis by District',
            'x': 0.5,
            'font': {'size': 20, 'color': '#f5f5f5'}
        },
        plot_bgcolor='#2d2d2d',
        paper_bgcolor='#2d2d2d',
        font=dict(color='#f5f5f5'),
        xaxis=dict(
            title='Price Volatility (%)',
            gridcolor='rgba(255,255,255,0.1)',
            color='#a0a0a0'
        ),
        yaxis=dict(
            title='Price Change (%)',
            gridcolor='rgba(255,255,255,0.1)',
            color='#a0a0a0'
        ),
        height=500
    )
    
    return fig.to_html(include_plotlyjs='cdn', div_id='volatility-chart')

def create_momentum_heatmap(district_metrics):
    sorted_districts = sorted(district_metrics, key=lambda x: x['momentum'], reverse=True)

    names = [d['nazwa_sim'] for d in sorted_districts]
    momentum = [d['momentum'] for d in sorted_districts]
    price_change = [d['price_change_pct'] for d in sorted_districts]
    activity_change = [d['activity_change_pct'] for d in sorted_districts]

    fig = make_subplots(
        rows=3, cols=1,
        shared_xaxes=True,
        subplot_titles=("Market Momentum", "Price Change", "Activity Change"),
        vertical_spacing=0.05
    )

    fig.add_trace(
        go.Heatmap(
            z=[momentum],
            x=names,
            y=["Momentum"],
            colorscale="RdYlGn",
            zmid=0,
            colorbar=dict(title="Momentum", len=0.3, y=0.85),
            hovertemplate="District: %{x}<br>Momentum: %{z:.1f}%<extra></extra>"
        ),
        row=1, col=1
    )

    fig.add_trace(
        go.Heatmap(
            z=[price_change],
            x=names,
            y=["Price Change"],
            colorscale="RdYlGn",
            zmid=0,
            colorbar=dict(title="Price Change", len=0.3, y=0.5),
            hovertemplate="District: %{x}<br>Price Change: %{z:.1f}%<extra></extra>"
        ),
        row=2, col=1
    )

    fig.add_trace(
        go.Heatmap(
            z=[activity_change],
            x=names,
            y=["Activity Change"],
            colorscale="RdYlGn",
            zmid=0,
            colorbar=dict(title="Activity Change", len=0.3, y=0.15),
            hovertemplate="District: %{x}<br>Activity Change: %{z:.1f}%<extra></extra>"
        ),
        row=3, col=1
    )

    fig.update_layout(
        title="Market Momentum Heatmaps",
        plot_bgcolor="#2d2d2d",
        paper_bgcolor="#2d2d2d",
        font=dict(color="#f5f5f5"),
        height=800,
        xaxis=dict(tickangle=45)
    )

    return fig.to_html(include_plotlyjs='cdn', div_id='momentum-heatmap')


def plot_price_trend_dark_elegant(trend_dict, sim_name):

    if not trend_dict:
        return None
    
    dates = list(trend_dict.keys())
    prices = list(trend_dict.values())
    
    data = sorted(zip(dates, prices))
    dates, prices = zip(*data)

    dates = pd.to_datetime(dates)
    prices = np.array(prices)
    
    plt.style.use('dark_background')
    fig, ax = plt.subplots(figsize=(6, 3.5), dpi=120, facecolor='#2d2d2d')
    ax.set_facecolor('#2d2d2d')
    
    trend_color = '#4ade80' if len(prices) > 1 and prices[-1] > prices[0] else '#f87171'
    
    ax.fill_between(dates, prices, alpha=0.15, color=trend_color)
    
    ax.plot(dates, prices, linewidth=3, color=trend_color, 
           marker='o', markersize=6, markerfacecolor='#f5f5f5',
           markeredgecolor=trend_color, markeredgewidth=2)
    
    ax.set_title(f'{sim_name}', 
                fontsize=14, fontweight='bold', color='#f5f5f5', pad=20)
    ax.set_xlabel('Period', fontsize=11, color='#a0a0a0', fontweight='500')
    ax.set_ylabel('Price [PLN/m²]', fontsize=11, color='#a0a0a0', fontweight='500')
    
    ax.xaxis.set_major_formatter(mdates.DateFormatter('%m/%y'))
    ax.xaxis.set_major_locator(mdates.MonthLocator(interval=max(1, len(dates)//3)))
    plt.setp(ax.xaxis.get_majorticklabels(), rotation=45, ha='right', 
             color='#a0a0a0', fontsize=10)
    
    ax.yaxis.set_major_formatter(plt.FuncFormatter(lambda x, p: f'{x:,.0f}'))
    plt.setp(ax.yaxis.get_majorticklabels(), color='#a0a0a0', fontsize=10)
    
    ax.grid(True, alpha=0.1, linestyle='-', linewidth=0.5, color='#f5f5f5')
    ax.set_axisbelow(True)
    
    if len(prices) > 1:
        trend_change = ((prices[-1] - prices[-2]) / prices[-2]) * 100
        
        ax.text(0.98, 0.95, f'{trend_change:+.1f}%', 
               transform=ax.transAxes, fontsize=12, fontweight='bold',
               bbox=dict(boxstyle='round,pad=0.5', facecolor=trend_color, 
                        alpha=0.9, edgecolor='none'),
               color='#2d2d2d', ha='right', va='top')
    
    for spine in ax.spines.values():
        spine.set_visible(False)
    
    if len(prices) > 0:
        ax.text(dates[-1], prices[-1], f'{prices[-1]:,.0f} PLN', 
               fontsize=11, fontweight='bold', color='#f5f5f5',
               bbox=dict(boxstyle='round,pad=0.3', facecolor='#2d2d2d', 
                        alpha=0.8, edgecolor=trend_color, linewidth=1),
               ha='center', va='bottom')
    
    plt.tight_layout()
    
    buffer = BytesIO()
    fig.savefig(buffer, format='png', bbox_inches='tight', 
               facecolor='#2d2d2d', edgecolor='none', dpi=120)
    buffer.seek(0)
    img_b64 = base64.b64encode(buffer.read()).decode()
    plt.close(fig)
    
    return img_b64


def generate_sim_map_dark_elegant(df_all, gdf_sim, show):
    df_agg = (
        df_all.groupby(["date", "kod_sim"])
        .agg(avg_price_m2=("price_m2", "mean"), n=("price_m2", "size"))
        .reset_index()
    )

    latest_date = max(df_agg["date"].unique())
    print("max date")
    print(df_agg["date"].unique())
    df_latest = df_agg[df_agg["date"] == latest_date]

    gdf = gdf_sim.merge(df_latest, left_on="ogc_fid", right_on="kod_sim", how="left")

    gdf_copy = gdf.copy()
    gdf_copy['avg_price_m2'] = gdf_copy['avg_price_m2'].fillna("no data")

    stats = gdf_copy[['nazwa_sim', 'avg_price_m2','ogc_fid']].sort_values(
        'avg_price_m2', ascending=False, key=lambda s: pd.to_numeric(s, errors="coerce")
    ).to_json(orient="records")
    
    m = folium.Map(
        location=[50.0614, 19.9366], 
        zoom_start=12,
        tiles=None
    )
    
    folium.TileLayer(
        'CartoDB Positron',
        name='CartoDB Positron',
        attr='&copy; <a href="https://www.openstreetmap.org/copyright">OpenStreetMap</a> contributors &copy; <a href="https://carto.com/attributions">CARTO</a>'
    ).add_to(m)
    
    custom_css = """
    <style>
        .sim-popup { 
            background: #2d2d2d !important; 
            color: #f5f5f5 !important; 
            font-family: Manrope, ui-sans-serif, system-ui, sans-serif !important;
            border-radius: 8px !important;
        }
        .leaflet-popup-content-wrapper { 
            background: #2d2d2d !important; 
            color: #f5f5f5 !important; 
            border-radius: 8px !important; 
            border: 2px solid #f5f5f5 !important; 
        }
        .leaflet-popup-tip { 
            background: #2d2d2d !important; 
            border: 2px solid #f5f5f5 !important; 
        }
        .leaflet-control-layers {
            background: #ffffff !important;
            color: #333333 !important;
            border: 1px solid #cccccc !important;
        }
        .leaflet-control-layers-expanded {
            background: #ffffff !important;
        }
    </style>
    """
    m.get_root().html.add_child(folium.Element(custom_css))
    
    folium.Choropleth(
        geo_data=gdf.to_json(),
        name="Average price SIM",
        data=df_latest,
        columns=["kod_sim", "avg_price_m2"],
        key_on="feature.properties.ogc_fid",
        fill_color="RdYlGn_r",  
        fill_opacity=0.6,
        line_opacity=0.3,
        line_color='#cccccc', 
        line_weight=0.8,
        legend_name=f"Average price per m² ({latest_date})",
        nan_fill_color='#f8f9fa',
        nan_fill_opacity=0.1
    ).add_to(m)
    
    popup_layers = {}
    target_layer_info = None
    
    for _, row in gdf.iterrows():
        kod_sim = row["ogc_fid"]
        nazwa_sim = row.get("nazwa_sim", f"SIM {kod_sim}")
        trend_data = df_agg[df_agg["kod_sim"] == kod_sim].set_index("date")["avg_price_m2"].to_dict()
        
        if not trend_data:
            continue
            
        img_b64 = plot_price_trend_dark_elegant(trend_data, nazwa_sim)
        if img_b64 is None:
            continue
            
        prices = list(trend_data.values())
        avg_price = row['avg_price_m2'] if pd.notna(row['avg_price_m2']) else 0
        n_offers = int(row['n']) if pd.notna(row['n']) else 0
        
        trend_change = 0
        trend_symbol = "—"
        if len(prices) > 1:
            trend_change = ((prices[-1] - prices[-2]) / prices[-2]) * 100
            trend_symbol = "↗" if trend_change > 0 else "↘"
        
        html = f"""
        <div class="sim-popup" data-sim-id="{kod_sim}" style="width: 320px; font-family: Manrope, ui-sans-serif, system-ui, sans-serif;">
            <div style="background: #2d2d2d; color: #f5f5f5; padding: 16px; margin: -10px -10px 15px -10px;
                        border-bottom: 2px solid #f5f5f5;">
                <div style="font-size: 18px; font-weight: bold; margin-bottom: 4px;">{nazwa_sim}</div>
            </div>
            <div style="padding: 0 5px;">
                <div style="display: flex; justify-content: space-between; margin-bottom: 12px;">
                    <div style="text-align: center; flex: 1;">
                        <div style="font-size: 20px; font-weight: bold; color: #f5f5f5;">
                            {avg_price:,.0f}
                        </div>
                        <div style="font-size: 11px; color: #a0a0a0; margin-top: 2px;">
                            PLN/m² ({convert_to_date(latest_date)})
                        </div>
                    </div>
                    <div style="text-align: center; flex: 1;">
                        <div style="font-size: 20px; font-weight: bold; color: #f5f5f5;">
                            {n_offers}
                        </div>
                        <div style="font-size: 11px; color: #a0a0a0; margin-top: 2px;">
                            offers
                        </div>
                    </div>
                    <div style="text-align: center; flex: 1;">
                        <div style="font-size: 20px; font-weight: bold; color: {'#4ade80' if trend_change > 0 else '#f87171'};">
                            {trend_symbol}{abs(trend_change):.1f}%
                        </div>
                        <div style="font-size: 11px; color: #a0a0a0; margin-top: 2px;">
                            trend
                        </div>
                    </div>
                </div>
                <div style="text-align: center; margin-top: 15px; background: #2d2d2d; 
                           border: 1px solid #404040; border-radius: 8px; padding: 8px;">
                    <img src="data:image/png;base64,{img_b64}" 
                         style="max-width: 100%; border-radius: 4px;"/>
                </div>
            </div>
        </div>
        """
        
        style_function = lambda x: {
            "fillOpacity": 0, 
            "color": "#e0e0e0",  
            "weight": 1,
            "opacity": 0.4
        }
        
        gj = folium.GeoJson(
            row["wkb_geometry"].__geo_interface__,
            style_function=style_function,
            tooltip=folium.Tooltip(
                f"<div style='padding: 0px; font-family: Manrope, ui-sans-serif, system-ui, sans-serif; "
                f"font-size: 13px; font-weight: 500; padding: 6px; background: #2d2d2d; "
                f"color: #f5f5f5; border-radius: 4px; border: 2px solid #f5f5f5;'>"
                f"<b>{nazwa_sim}</b><br>{avg_price:,.0f} PLN/m² | {n_offers} offers</div>"
            ),
            popup=folium.Popup(html, max_width=350)
        ).add_to(m)

        popup_layers[kod_sim] = gj
        
        if show is not None and kod_sim == show:
            bounds = gj.get_bounds()
            if bounds:
                center_lat = (bounds[0][0] + bounds[1][0]) / 2
                center_lng = (bounds[0][1] + bounds[1][1]) / 2
                target_layer_info = {
                    'lat': center_lat,
                    'lng': center_lng,
                    'layer_ref': gj
                }
    
    if show is not None:        
        map_var_name = m.get_name()
        popup_script = f"""
        <script>
            window.addEventListener('load', function() {{
                setTimeout(function() {{
                    if (typeof {map_var_name} === 'undefined') {{
                        setTimeout(arguments.callee, 1000);
                        return;
                    }}
                    var targetLayerFound = false;
                    try {{
                        {map_var_name}.eachLayer(function(layer) {{
                            if (layer.getPopup && layer.getPopup()) {{
                                var popup = layer.getPopup();
                                var content = popup.getContent();
                                var contentStr = '';
                                if (typeof content === 'string') {{
                                    contentStr = content;
                                }} else if (content && content.outerHTML) {{
                                    contentStr = content.outerHTML;
                                }} else if (content && content.innerHTML) {{
                                    contentStr = content.innerHTML;
                                }} else {{
                                    contentStr = String(content);
                                }}
                                if (contentStr.indexOf('data-sim-id="{show}"') !== -1) {{
                                    layer.openPopup();
                                    targetLayerFound = true;
                                    if (layer.setStyle) {{
                                        layer.setStyle({{color: '#ffcc00', weight: 3, opacity: 1}});
                                    }}
                                    if (layer.getBounds) {{
                                        var bounds = layer.getBounds();
                                        var center = bounds.getCenter();
                                        {map_var_name}.setView(center, 13);
                                    }}
                                    return false;
                                }}
                            }}
                        }});
                    }} catch (e) {{}}
                }}, 500);
            }});
        </script>
        """
        m.get_root().html.add_child(folium.Element(popup_script))

        if show is not None or True:  
            map_var_name = m.get_name()
            highlight_script = f"""
    <script>
        function resetStyle(layer) {{
            if (layer.setStyle) {{
                layer.setStyle({{color: '#e0e0e0', weight: 1, opacity: 0.4}});
            }}
        }}
        function highlightStyle(layer) {{
            if (layer.setStyle) {{
                layer.setStyle({{color: '#ffcc00', weight: 3, opacity: 1}});
            }}
        }}

        window.addEventListener('load', function() {{
            setTimeout(function() {{
                if (typeof {map_var_name} === 'undefined') {{
                    setTimeout(arguments.callee, 1000);
                    return;
                }}
                {map_var_name}.eachLayer(function(layer) {{
                    if (layer.getPopup && layer.getPopup()) {{
                        layer.on('popupopen', function() {{
                            highlightStyle(layer);
                        }});
                        layer.on('popupclose', function() {{
                            resetStyle(layer);
                        }});
                    }}
                }});
            }}, 500);
        }});
    </script>
    """
            m.get_root().html.add_child(folium.Element(highlight_script))

    
    folium.LayerControl().add_to(m)
    return m, stats



def open_popup_by_id_simple(map_object, target_id):
    if target_id is None:
        return map_object
    
    map_var_name = map_object.get_name()
    popup_script = f"""
    <script>
        window.addEventListener('load', function() {{
            setTimeout(function() {{
                console.log('Looking for popup with SIM ID: {target_id}');
                
                // Sprawdź czy mapa istnieje
                if (typeof {map_var_name} === 'undefined') {{
                    console.log('Map not ready, retrying...');
                    setTimeout(arguments.callee, 1000);
                    return;
                }}
                
                var found = false;
                
                try {{
                    {map_var_name}.eachLayer(function(layer) {{
                        if (layer.getPopup && layer.getPopup()) {{
                            var content = String(layer.getPopup().getContent());
                            if (content.indexOf('data-sim-id="{target_id}"') !== -1) {{
                                layer.openPopup();
                                console.log('Popup opened for ID: {target_id}');
                                found = true;
                                return false;
                            }}
                        }}
                    }});
                }} catch (e) {{
                    console.log('Error:', e);
                }}
                
                if (!found) {{
                    console.log('Popup with ID {target_id} not found');
                }}
                
            }}, 500); 
        }});
    </script>
    """
    
    map_object.get_root().html.add_child(folium.Element(popup_script))
    return map_object

def get_route_from_ors(start_lon, start_lat, end_lon, end_lat, api_key):
    url = f"https://api.openrouteservice.org/v2/directions/{transport_mode}/geojson"
    headers = {
        'Authorization': api_key, 
        'Content-Type': 'application/json'
    }
    body = {
        "coordinates": [[start_lon, start_lat], [end_lon, end_lat]]
    }
    
    try:
        response = requests.post(url, headers=headers, json=body)
        
        response.raise_for_status()
        data = response.json()
        return data
    except requests.exceptions.RequestException as e:
        return None


def get_poi_data(poi_types):
    gdfs = {}
    try:
        conn = psycopg2.connect(**conn_params)
        poi_tables = {
            "church": "churches",
            "school": "schools", 
            "kindergarten": "kindergartens_nurseries",
            "playground": "playgrounds",
            "pickup" : "parcels",
            "shop": "shops",
            "railway_station": "railway_stations",
            "stop": "stops",
            "first_aid" : "first_aid_points",
            "green_area": "green_areas",
            "university": "universities_points"
        }
        
        for poi_type, table_name in poi_tables.items():
            if poi_type in poi_types:
                try:
                    col_check_sql = f"""
        SELECT column_name 
        FROM information_schema.columns 
        WHERE table_name='{table_name}';
        """
                    cur = conn.cursor()
                    try:
                        cur.execute("""
        SELECT column_name 
        FROM information_schema.columns 
        WHERE table_name=%s;
    """, (table_name,))
                        result = cur.fetchall()
                        if result is None:
                            existing_cols = []
                        else:
                            existing_cols = [row[0] for row in result]
                    finally:
                        cur.close()
        
                    cols_to_select = ['name', 'geom']
                    if 'amenity' in existing_cols:
                        cols_to_select.append('amenity')

                    if 'tram' in existing_cols:
                        cols_to_select.append('tram')
                    if 'bus' in existing_cols:
                        cols_to_select.append('bus')

                    sql = f"SELECT {', '.join(cols_to_select)} FROM {table_name};"
                    gdf = gpd.read_postgis(sql, conn, geom_col='geom', crs="EPSG:4326")

                    if 'amenity' not in gdf.columns:
                        gdf['amenity'] = None

                    if 'tram' not in gdf.columns:
                        gdf['tram'] = None
                    if 'bus' not in gdf.columns:
                        gdf['bus'] = None

                    if not gdf.empty:
                        gdfs[poi_type] = gdf
                        print(f"Loaded {len(gdf)} {poi_type}s")
                    else:
                        gdfs[poi_type] = gpd.GeoDataFrame(columns=['name', 'geom', 'amenity','tram','bus'], geometry='geom', crs="EPSG:4326")

                except Exception as e:
                    print(f"Error loading the table {table_name}: {e}")
                    gdfs[poi_type] = gpd.GeoDataFrame(
                        columns=['name', 'geom'], geometry='geom', crs="EPSG:4326"
                    )
        conn.close()
        return gdfs
            
    except Exception as e:
        return {}


def find_pois_in_radius(gdfs, user_point, radius):
    user_gs = gpd.GeoSeries([user_point], crs="EPSG:4326")
    gdfs_in_radius = {}
    for poi_type, gdf in gdfs.items():
        if not gdf.empty:
            gdf_m = gdf.to_crs(epsg=3857)
            user_m = user_gs.to_crs(epsg=3857).iloc[0]
            gdf_m['distance_m'] = gdf_m.geometry.distance(user_m)
            
            nearby = gdf_m[gdf_m['distance_m'] <= radius].copy()
            gdfs_in_radius[poi_type] = nearby.to_crs(epsg=4326)
        else:
            gdfs_in_radius[poi_type] = gdf
    return gdfs_in_radius



def create_elegant_map(user_lat, user_lon, adr, gdfs_in_radius):
    
    m = folium.Map(location=[user_lat, user_lon], zoom_start=15, tiles='CartoDB Positron')
    
    m.get_root().html.add_child(folium.Element(
        '<link rel="stylesheet" href="https://cdnjs.cloudflare.com/ajax/libs/font-awesome/6.4.0/css/all.min.css" />'
    ))
    
    custom_css = """
    <style>
        .custom-popup { 
            text-wrap: nowrap !important;
            width: auto !important;
            background: #2d2d2d !important; 
            color: #f5f5f5 !important; 
            font-family: Manrope, ui-sans-serif, system-ui, sans-serif !important; 
        }
        .leaflet-popup-content-wrapper { 
            background: #2d2d2d !important; 
            color: #f5f5f5 !important; 
            border-radius: 8px !important; 
            border: 2px solid #f5f5f5 !important; 
        }
        .leaflet-popup-tip { 
            background: #2d2d2d !important; 
            border: 2px solid #f5f5f5 !important; 
        }
        .route-btn { 
            background: #2d2d2d !important; 
            color: #f5f5f5 !important; 
            border: 2px solid #f5f5f5 !important; 
            border-radius: 4px !important; 
            padding: 8px 12px !important; 
            font-size: 12px !important; 
            font-weight: 600 !important; 
            cursor: pointer !important; 
            width: 100% !important; 
            text-align: center !important; 
        }
        .route-btn:hover { 
            background: #f5f5f5 !important; 
            color: #2d2d2d !important; 
        }
        /* Poprawka dla ikon markerów */
        .leaflet-marker-icon i {
            line-height: inherit !important;
            display: flex !important;
            align-items: center !important;
            justify-content: center !important;
        }
    </style>
    """
    m.get_root().html.add_child(folium.Element(custom_css))

    colors = {"church": "blue", "school": "green", "kindergarten" : "lightred", "playground" : "pink" , "pickup" : "lightblue", "shop": "orange", "railway_station": "darkpurple", "stop": "gray", "first_aid" : "red", "green_area" : "green", "university": "darkblue"}
    icons = {
    "church": "church",
    "school": "school",
    "kindergarten" : "child",
    "playground" : "child-reaching",
    "pickup" : "shipping-fast",
    "shop": "store",
    "railway_station": "train",
    "stop": "bus",
    "first_aid" : "kit-medical",
    "green_area" : "tree",
    "university": "graduation-cap"
}
    for poi_type, gdf in gdfs_in_radius.items():
        if not gdf.empty:
            if poi_type == "green_area":
                print('GREEN AREA')
                fg = folium.FeatureGroup(name="Green areas")
                for _, row in gdf.iterrows():
                    try:
                        geom = row.get('geom') or row.get('geometry')
                        if geom is None:
                            continue
                            
                        if isinstance(geom, (Polygon, MultiPolygon)):
                            centroid = geom.centroid
                            lat, lon = centroid.y, centroid.x
                        else:
                            lat, lon = geom.y, geom.x
            
                        name = row.get('name', 'Unknown')
                        if name is None or str(name).strip() == '' or str(name).lower() == 'nan':
                            name = f"{poi_type.title()}"
            
                        distance = int(row.get('distance_m', 0))
                        walk_time = max(1, distance // 80)

                        popup_html = f"""
            <div class='custom-popup'>
                <div style='font-size: 16px; font-weight: 600; text-wrap: wrap; margin-bottom: 8px; color: #f5f5f5;'>{name}</div>
                <div style='font-size: 14px; margin-bottom: 4px; color: #a0a0a0;'>Type: {row.get('amenity') or poi_type.title()}</div>
                <div style='font-size: 14px; margin-bottom: 4px; color: #a0a0a0;'>Distance: {distance}m away</div>
                <div style='font-size: 14px; margin-bottom: 12px; color: #a0a0a0;'>Walk time: ~{walk_time} min</div>
                <button class='route-btn' onclick='showRoute({lon}, {lat}); return false;'>Show route</button>
            </div>
            """

                        folium.GeoJson(
                            geom,
                            style_function=lambda feat: {
                                'fillColor': '#4ade80',
                                'color': '#22c55e',
                                'weight': 2,
                                'fillOpacity': 0.5
                                },
                            popup=folium.Popup(popup_html, max_width=250)
                        ).add_to(fg)
                    except Exception as e:
                        print(f"Error processing green area row: {e}")
                        print(f"Problematic row data: {row}")

                fg.add_to(m)

            else:
                feature_group = folium.FeatureGroup(name=f'{poi_type.title()}s')
                for _, row in gdf.iterrows():
                    try:
                        if 'geom' in row:
                            point = row['geom']
                        elif 'geometry' in row:
                            point = row['geometry']
                        else:
                            continue
                        
                        lat, lon = point.y, point.x
                    
                        name = row.get('name', 'Unknown')
                        if name is None or str(name).strip() == '' or str(name).lower() == 'nan':
                            name = f"{poi_type.title()}"
                        
                        distance = int(row.get('distance_m', 0))
                        walk_time = max(1, distance // 80)
                    
                        popup_html = f"""
                            <div class='custom-popup'>
                            <div style='font-size: 16px; font-weight: 600; text-wrap: wrap; margin-bottom: 8px; color: #f5f5f5;'>{name}</div>
                            <div style='font-size: 14px; margin-bottom: 4px; color: #a0a0a0;'>Type: {row['amenity'] or poi_type.title()}</div>
                            <div style='font-size: 14px; margin-bottom: 4px; color: #a0a0a0;'>Distance: {distance}m away</div>
                            <div style='font-size: 14px; margin-bottom: 12px; color: #a0a0a0;'>Walk time: ~{walk_time} min</div>
                            <button class='route-btn' onclick='showRoute({lon}, {lat}); return false;'>Show route</button>
                            </div>
                        """
                        if poi_type == "stop":
                            tram = str(row.get("tram", "")).lower()
                            bus = str(row.get("bus", "")).lower()

                            if tram == "yes" and (bus == "no" or bus == "" or bus == "nan" or bus is None or bus == 'none'):
                                icon_name = "train-subway"  
                            elif bus == "yes" and (tram == "no" or tram == "" or tram == "nan" or tram is None or tram == 'none'):
                                icon_name = "bus"
                            elif tram == "yes" and bus == "yes":
                                icon_name = "bus" 
                            else:
                                icon_name = "bus"
                                print(f"Unknown stop type for {name}, defaulting to bus icon.")

                            popup_html = f"""
                                <div class='custom-popup'>
                                    <div style='font-size: 16px; font-weight: 600; text-wrap: wrap; margin-bottom: 8px; color: #f5f5f5;'>{name}</div>
                                    <div style='font-size: 14px; margin-bottom: 4px; color: #a0a0a0;'>Bus: {row['bus']}</div>
                                    <div style='font-size: 14px; margin-bottom: 4px; color: #a0a0a0;'>Tram: {row['tram']}</div>
                                    <div style='font-size: 14px; margin-bottom: 4px; color: #a0a0a0;'>Distance: {distance}m away</div>
                                    <div style='font-size: 14px; margin-bottom: 12px; color: #a0a0a0;'>Walk time: ~{walk_time} min</div>
                                    <button class='route-btn' onclick='showRoute({lon}, {lat}); return false;'>Show route</button>
                                </div>
                            """
                            folium.Marker(
                                location=[lat, lon],
                                popup=folium.Popup(popup_html, max_width=250),
                                icon=folium.Icon(
                                    color=colors.get(poi_type, 'gray'),
                                    icon=icon_name,
                                    prefix='fa' 
                                )
                            ).add_to(feature_group) 

                        else:
                            folium.Marker(
                                location=[lat, lon],
                                popup=folium.Popup(popup_html, max_width=250),
                                icon=folium.Icon(
                                    color=colors.get(poi_type, 'gray'),
                                    icon=icons.get(poi_type, 'info-sign'),
                                    prefix='fa' 
                                )
                            ).add_to(feature_group)
                    except Exception as e:
                        print(f"Error processing POI data for type {poi_type}: {e}")
                        print(f"Problematic row data: {row}")
                feature_group.add_to(m)

    fg = folium.FeatureGroup(name="User marker", overlay=True, control=False, show=True)
    folium.Marker(
        location=[user_lat, user_lon],
        popup=folium.Popup(f"""<div class='custom-popup'>
        <div style='margin-bottom:5px; font-size:16px; '>
            <i class="fa fa-home"></i> <b>Your property</b>
        </div>
        <div style='font-size:14px'>{adr}</div>
    </div> """),
        icon=BeautifyIcon(
            icon='home',
            prefix='fa',            
            background_color='transparent',
            border_color="#000000",
            text_color="#000000",
            icon_size=[45, 45],    
            inner_icon_style="font-size:28px; color:#000000"  
        ),
        zIndexOffset=1000
    ).add_to(fg)

    fg.add_to(m)
    js_code = f"""
            <script>
                document.addEventListener('DOMContentLoaded', function() {{
                    if (typeof L === 'undefined') {{
                        return;
                    }}
                    
                    var mapContainer = document.querySelector('.folium-map');
                    if (!mapContainer) {{
                        return;
                    }}
                    
                    var mapId = mapContainer.getAttribute('id');
                    if (mapId && window[mapId]) {{
                        window.currentMap = window[mapId];
                    }} else {{
                        setTimeout(function() {{
                            var maps = Object.keys(window).filter(key => window[key] && window[key]._container);
                            if (maps.length > 0) {{
                                window.currentMap = window[maps[0]];
                            }}
                        }}, 1000);
                    }}
                }});
                

                function showRoute(endLon, endLat) {{
                    
                    if (!window.currentMap) {{
                        console.error('Map is not initialized or not found');
                        return;
                    }}

                    var userLat = {user_lat};
                    var userLon = {user_lon};
                    var url = 'http://127.0.0.1:5000/get_route';  // Absolute URL
                    var data = {{
                        'start_lon': userLon,
                        'start_lat': userLat,
                        'end_lon': endLon,
                        'end_lat': endLat
                    }};
                    
                    
                    var button = null;
                    var originalText = 'Show route';
                    
                    try {{
                        if (typeof event !== 'undefined' && event.target) {{
                            button = event.target;
                            originalText = button.innerHTML;
                            button.innerHTML = 'Loading...';
                            button.disabled = true;
                        }} 
                    }} catch (e) {{
                        console.warn(e);
                    }}
                    
                    
                    fetch(url, {{
                        method: 'POST',
                        headers: {{'Content-Type': 'application/json'}},
                        body: JSON.stringify(data)
                    }})
                    .then(response => {{
                        if (!response.ok) {{
                            return response.json().then(err => {{
                                console.error('Server error response:', err);
                                throw new Error(err.error || err.message || 'Server error: ' + response.status);
                            }});
                        }}
                        return response.json();
                    }})
                    .then(responseData => {{
                        
                        if (responseData.success && responseData.route) {{
                            
                            if (window.routeLayer) {{
                                window.currentMap.removeLayer(window.routeLayer);
                            }}
                            
                            try {{
                                window.routeLayer = L.geoJSON(responseData.route, {{
                                    style: function(feature) {{
                                        return {{
                                            color: '#f59e0b', 
                                            weight: 5, 
                                            opacity: 0.8,
                                            dashArray: '10,5'
                                        }};
                                    }}
                                }}).addTo(window.currentMap);

                                window.currentMap.fitBounds(window.routeLayer.getBounds(), {{padding: [20, 20]}});
                                
                            }} catch (geoError) {{
                                console.error('Error creating geoJSON:', geoError);
                            }}
                        }} else {{
                            console.error('No route in response:', responseData);
                            throw new Error(responseData.error || 'No route data returned');
                        }}
                    }})
                    .catch(error => {{
                        console.error(error.message || 'Error showing the route', error);
                    }})
                    .finally(() => {{
                        if (button) {{
                            button.innerHTML = originalText;
                            button.disabled = false;
                        }}
                    }});
                }}
            </script>
            """
    m.get_root().html.add_child(folium.Element(js_code))
    
    return m

def generate_api_ready_map(lat, lon, adr, radius, poi_types):
    user_point = Point(lon, lat)
    gdfs = get_poi_data(poi_types)
    gdfs_in_radius = find_pois_in_radius(gdfs, user_point, radius)
    map_obj = create_elegant_map(lat, lon, adr, gdfs_in_radius)
    
    stats = {}
    for poi_type, gdf in gdfs_in_radius.items():
        if not gdf.empty:
            nearest = gdf.sort_values('distance_m').head(3)
            stats[poi_type] = []
            for _, row in nearest.iterrows():
                if 'geom' in row:
                    point = row['geom']
                elif 'geometry' in row:
                    point = row['geometry']
                else:
                    continue
                    
                name = row.get('name', f'Unknown {poi_type.title()}')
                if pd.isna(name) or str(name).strip() == '' or str(name).lower() == 'nan':
                    name = f"Unknown {poi_type.title()}"
                    
                distance = int(row.get('distance_m', 0))
                walk_time = max(1, distance // 80)
                
                if isinstance(point, (Polygon, MultiPolygon)):
                    centroid = point.centroid
                    lat_val, lon_val = centroid.y, centroid.x
                else:
                    lat_val, lon_val = point.y, point.x

                stats[poi_type].append({
                    'name': str(name),
                    'distance': distance,
                    'walk_time': walk_time,
                    'lat': lat_val,
                    'lon': lon_val
                })

        else:
            stats[poi_type] = []


    
    return map_obj, stats

def create_flask_api():
    app = Flask(__name__)
    CORS(app)

    conn = psycopg2.connect(**conn_params)
    gdf_sim = gpd.read_postgis("SELECT ogc_fid, nazwa_sim, wkb_geometry FROM sim", conn, geom_col="wkb_geometry")
    dates = ["20250518", "20250728", "20250906", "20251011","20251108","20251206"]
    df_all = load_apartments(dates,conn)

    print(len(df_all))
    
    @app.route('/main_map', methods=['POST'])
    def api_main_map():
        try:
            data = request.json
            show = None
            if data:
                show = data.get('show')

            m1,stats = generate_sim_map_dark_elegant(df_all, gdf_sim, show)

            with tempfile.NamedTemporaryFile(mode='w', suffix='.html', delete=False) as f:
                m1.save(f.name)
                
                with open(f.name, 'r', encoding='utf-8') as html_file:
                    html_content = html_file.read()
                
                os.unlink(f.name)
                
                return jsonify({
                    'success': True,
                    'html': html_content,
                    'stats': stats,
                    'message': 'Map was generated successfully'
                })
        except Exception as e:
            import traceback
            traceback.print_exc()
            return jsonify({
                'success': False,
                'error': str(e),
                'message': 'Failed to generate the map'
            }), 500

    @app.route('/generate_map', methods=['POST'])
    def api_generate_map():
        try:
            data = request.json
            if not data:
                raise ValueError("No data in request")
                
            lat = float(data.get('lat'))
            lon = float(data.get('lon'))
            adr = data.get('adr', '')
            radius = int(data.get('radius', 1000))
            poi_types = data.get('poi_types', [])
            
            if not poi_types:
                raise ValueError("No POIs to display")
            
            map_obj, stats = generate_api_ready_map(lat, lon, adr, radius, poi_types)
            
            with tempfile.NamedTemporaryFile(mode='w', suffix='.html', delete=False) as f:
                map_obj.save(f.name)
                
                with open(f.name, 'r', encoding='utf-8') as html_file:
                    html_content = html_file.read()
                
                os.unlink(f.name)
                
                return jsonify({
                    'success': True,
                    'html': html_content,
                    'stats': stats,
                    'message': 'Map was generated successfully'
                })
                
        except ValueError as ve:
            print(f"Validation error: {ve}")
            return jsonify({
                'success': False,
                'error': str(ve),
                'message': 'No data entered'
            }), 400
        except Exception as e:
            import traceback
            traceback.print_exc()
            return jsonify({
                'success': False,
                'error': str(e),
                'message': 'Error generating the map'
            }), 500

    @app.route('/get_route', methods=['POST'])
    def api_get_route():
        try:
            data = request.json
            print(f"Data received: {data}")
            
            if not data:
                raise ValueError("No data in request.")

            start_lon = float(data.get('start_lon'))
            start_lat = float(data.get('start_lat'))
            end_lon = float(data.get('end_lon'))
            end_lat = float(data.get('end_lat'))

            print(f"Request: route from [{start_lon}, {start_lat}] to [{end_lon}, {end_lat}]")
        
            route_data = get_route_from_ors(start_lon, start_lat, end_lon, end_lat, ors_api_key)
            
            print(f"ORS: {route_data}")

            if route_data and 'features' in route_data and len(route_data['features']) > 0:
                route_geometry = route_data['features'][0]['geometry']
                return jsonify({
                    'success': True,
                    'route': route_geometry,
                    'message': 'Route generated successfully'
                })
            else:
                error_msg = "Failed to find the route between the points."
                if route_data:
                    if 'error' in route_data:
                        error_msg = f"ORS Error: {route_data['error']}"
                    elif 'message' in route_data:
                        error_msg = f"ORS Message: {route_data['message']}"
                    else:
                        error_msg = f"Unexpected format ORS: {route_data}"
                    
                print(f"Error ORS: {error_msg}")
                return jsonify({
                    'success': False,
                    'error': error_msg,
                    'message': 'Error generating the route'
                }), 500

        except ValueError as ve:
            print(f"Value error: {ve}")
            return jsonify({
                'success': False,
                'error': str(ve),
                'message': 'Wrong data'
            }), 400
        except Exception as e:
            import traceback
            error_details = traceback.format_exc()
            print(f"Unexpected error: {e}")
            print(f"Stack trace: {error_details}")
            return jsonify({
                'success': False,
                'error': f"Unexpected error: {str(e)}",
                'message': 'Failed to generate the route',
                'details': error_details
            }), 500
    
    @app.route('/test_route', methods=['GET'])
    def test_route():
        return jsonify({
            'status': 'OK',
            'message': 'Endpoint working',
            'timestamp': str(__import__('datetime').datetime.now())
        })
    
    @app.route('/dashboard/market_trends', methods=['POST'])
    def api_market_trends_dashboard():
        try:
            data = request.json or {}
            
            selected_districts = data.get('selected_districts', [])
            chart_type = data.get('chart_type', 'price_trends')
            include_stats = data.get('include_stats', True)
            first = data.get('first', False)

            district_metrics = calculate_trend_metrics(df_all, gdf_sim)

            if chart_type == 'overall_chart':
                chart_html = create_overall_trend_chart(df_all)
            else:
                chart_html = create_trends_visualization(
                district_metrics, 
                first,
                selected_districts, 
                chart_type
            )
            
            summary_stats = None
            if include_stats:
                summary_stats = {
                    'total_districts': len(district_metrics),
                    'top_performers': sorted(district_metrics, key=lambda x: x['price_change_pct'], reverse=True)[:5],
                    'bottom_performers': sorted(district_metrics, key=lambda x: x['price_change_pct'])[:5],
                    'most_volatile': sorted(district_metrics, key=lambda x: x['volatility'], reverse=True)[:5],
                    'most_active': sorted(district_metrics, key=lambda x: x['avg_offers_per_period'], reverse=True)[:5],
                    'market_overview': {
                        'avg_price_change': np.mean([d['price_change_pct'] for d in district_metrics]),
                        'avg_volatility': np.mean([d['volatility'] for d in district_metrics]),
                        'total_markets_up': len([d for d in district_metrics if d['price_change_pct'] > 0]),
                        'total_markets_down': len([d for d in district_metrics if d['price_change_pct'] < 0])
                    }
                }
            
            return jsonify({
                'success': True,
                'chart_html': chart_html,
                'district_metrics': district_metrics,
                'summary_stats': summary_stats,
                'chart_type': chart_type,
                'message': 'Market trends dashboard generated successfully'
            })
            
        except Exception as e:
            import traceback
            traceback.print_exc()
            return jsonify({
                'success': False,
                'error': str(e),
                'message': 'Failed to generate market trends dashboard'
            }), 500
    
    plt.style.use('dark_background')
    sns.set_palette("husl")

    
    return app

if __name__ == "__main__":
    print("Flask API...")
    try:
        app = create_flask_api()
        print("Server working on http://127.0.0.1:5000")
        app.run(debug=True, host='0.0.0.0', port=5000)
    except Exception as e:
        print(f"Error: {e}")
        import traceback
        traceback.print_exc()