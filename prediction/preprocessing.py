import pandas as pd
import geopandas as gpd
import psycopg2
import os
import re
import datetime
import numpy as np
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

def standardize_floor(value):
    if pd.isna(value) or str(value).strip() == "":
        return np.nan
    
    v = str(value).strip().lower()
    
    if v in ["parter", "0"]:
        return 0
    if v in ["suterena", "piwnica"]:
        return -1
    if v in ["brak informacji", "brak", "none", "nan"]:
        return np.nan
    if v.startswith(">"):
        return 11  
    
    try:
        num = int(v)
        if num > 10:
            return 11
        return num
    except:
        return np.nan


def extract_floor_info(value):
    try:
        floor_v, max_floor = str(value).split('/')
    except:
        floor_v, max_floor = value, None
    return floor_v, max_floor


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


def load_sims():
    conn = psycopg2.connect(**conn_params)
    gdf_sim = gpd.read_postgis("SELECT ogc_fid, nazwa_sim, wkb_geometry FROM sim", conn, geom_col="wkb_geometry")
    return gdf_sim

def load_processed_last_data():
    conn = psycopg2.connect(**conn_params)
    dates = ["20250518", "20250728", "20250906", "20251011", "20251108","20251206"]
    df_all = load_apartments(dates,conn)
    df_most_current = df_all[df_all['date'] == '20251206']
    df_most_current.reset_index(inplace=True)
    df_most_current.drop(columns=['index'],inplace=True)
    df_most_current.drop(columns=['description'],inplace=True)
    df_most_current.drop(columns=['locationfromdescription'],inplace=True)
    df_most_current.drop(columns=['loc_lat'],inplace=True)
    df_most_current.drop(columns=['loc_lon'],inplace=True)
    df_most_current.drop(columns=['desc_lat'],inplace=True)
    df_most_current.drop(columns=['desc_lon'],inplace=True)
    df_most_current.drop(columns=['location_bez_ul'],inplace=True)
    df_most_current.drop(columns=['locationfromdescription_bez_ul'],inplace=True)
    df_most_current.drop(columns=['loc_lat_bez_ul'],inplace=True)
    df_most_current.drop(columns=['loc_lon_bez_ul'],inplace=True)
    df_most_current.drop(columns=['desc_lat_bez_ul'],inplace=True)
    df_most_current.drop(columns=['desc_lon_bez_ul'],inplace=True)
    df_most_current.drop(columns=['property'],inplace=True)
    df_most_current.drop(columns=['privpub'],inplace=True)
    df_most_current.drop(columns=['windows'],inplace=True)
    df_most_current.drop(columns=['telefon'],inplace=True)
    df_most_current['winda'] = df_most_current['winda'] | (df_most_current['lift'] == 'tak')
    df_most_current.drop(columns=['lift'],inplace=True)
    df_most_current.drop(columns=['dwupoziomowe'],inplace=True)
    df_most_current.drop(columns=['oddzielna kuchnia'],inplace=True)
    df_most_current.drop(columns=['tylko dla niepalących'],inplace=True)


    df_most_current[["floor_pk", "floor_max"]] = df_most_current["floor"].apply(extract_floor_info).apply(pd.Series)

    df_most_current["floor_pk"] = df_most_current["floor_pk"].apply(standardize_floor)
    df_most_current['rent'] = df_most_current['rent'].apply(to_float)
    df_most_current['floor_max'] = df_most_current['floor_max'].apply(standardize_floor)


    return df_most_current