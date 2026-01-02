from flask import Flask, request, jsonify
import pandas as pd
import geopandas as gpd
import psycopg2
import numpy as np
import io
import base64
import matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt

from matplotlib.patches import FancyBboxPatch
from predictor import KrakowRealEstatePredictor  
from preprocessing import load_processed_last_data, load_sims  
from dotenv import load_dotenv
import os

load_dotenv() 

gdf_sim = load_sims()
df_most_current = load_processed_last_data()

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

print("Initializing predictor...")
predictor = KrakowRealEstatePredictor(gdf_sim=gdf_sim, normalize_coords=True, conn_params=conn_params)

print("Data processing...")
processed_data = predictor.load_and_preprocess_data(df_most_current)


print(f"\nData shape after POI features: {processed_data.shape}")
print(f"New columns include POI features like:")
poi_cols = [col for col in processed_data.columns if any(
    x in col for x in ['stop', 'school', 'shop', 'green', 'transport', 'location']
)]
print(poi_cols[:10])


encoded_data = predictor.encode_categorical_features(processed_data)

print("Models training...")
X_train, X_test, y_train, y_test = predictor.train_models(encoded_data)

print("Feature importance analysis...")
importance_df = predictor.analyze_feature_importance()

print("The predictor is ready.")

app = Flask(__name__)

@app.route("/predict", methods=["POST"])
def predict():
    try:
        data = request.get_json()

        if not data or "apartment_features" not in data:
            return jsonify({"error": "No data 'apartment_features'"}), 400

        apartment_features = data["apartment_features"]
        address = data.get("address")  

        result = predictor.predict_price(
            apartment_features=apartment_features,
            address=address
        )

        return jsonify({
            "predicted_price_ensemble": float(result["ensemble_prediction"]),
            "predicted_price": float(result["xgb_prediction"]),
            "predicted_price_m2": float(result["price_per_m2"])
        })

    except Exception as e:
        return jsonify({"error": str(e)}), 500

@app.route("/analyze", methods=["POST"])
def analyze():
    try:
        data = request.get_json()

        if not data or "apartment_features" not in data:
            return jsonify({"error": "No data 'apartment_features'"}), 400

        apartment_features = data["apartment_features"]
        address = data.get("address")  

        result = predictor.analyze_prediction(
            apartment_features=apartment_features,
            address=address
        )

        model_type = data.get("model_type", "xgb") 

        def to_float(val):
            if isinstance(val, np.ndarray):
                return float(val.item()) if val.size == 1 else val.tolist()
            if isinstance(val, (np.floating, np.integer)):
                return float(val)
            return val

        response = {
            "model_used": model_type,
            "predicted_price": to_float(result["prediction"][f'{model_type}_prediction']),
            "predicted_price_m2": to_float(result["prediction"]['price_per_m2']),
            "base_value": to_float(result["base_value"]),
            "top_contributions": [
                {
                    "feature": c["feature"],
                    "value": to_float(c["value"]),
                    "contribution": to_float(c["contribution"]),
                    "abs_contribution": to_float(c["abs_contribution"])
                }
                for c in result["feature_contributions"][:10]
            ]
        }

        bar_plot_base64 = generate_shap_bar_plot(
            result["shap_values"],
            result["prediction"]["features_used"],
            predictor.feature_names,
            result["base_value"]
        )

        waterfall_plot_base64 = generate_shap_waterfall(
            result["shap_values"],
            result["prediction"]["features_used"],
            predictor.feature_names,
            result["base_value"],
            result["prediction"][f'{model_type}_prediction']
        )
        
        response["shap_bar_plot"] = bar_plot_base64
        response["shap_waterfall_plot"] = waterfall_plot_base64
        

        return jsonify(response)

    except Exception as e:
        print(f"Error in /analyze: {e}")
        return jsonify({"error": str(e)}), 500


def generate_shap_bar_plot(shap_values, features_dict, feature_names, base_value):
    try:
        contributions = []
        for i, feature_name in enumerate(feature_names):
            contribution = shap_values[0][i]
            if abs(contribution) > 100:  
                contributions.append({
                    'feature': feature_name,
                    'value': features_dict.get(feature_name, 0),
                    'shap': contribution
                })
        
        contributions.sort(key=lambda x: abs(x['shap']), reverse=True)
        top_contributions = contributions[:10]
        
        fig, ax = plt.subplots(figsize=(12, 7))
        
        features = [f"{c['feature']}\n= {c['value']}" for c in top_contributions]
        shap_vals = [c['shap'] for c in top_contributions]
        colors = ['#ff0051' if x > 0 else '#008bfb' for x in shap_vals]
        
        bars = ax.barh(range(len(features)), shap_vals, color=colors, alpha=0.8)
        ax.set_yticks(range(len(features)))
        ax.set_yticklabels(features, fontsize=9)
        ax.set_xlabel('SHAP value (impact on prediction)', fontsize=11, fontweight='bold')
        ax.set_title('Top Features Impact on Price Prediction', fontsize=13, fontweight='bold', pad=20)
        
        max_abs_val = max(abs(v) for v in shap_vals)
        
        for i, (bar, val) in enumerate(zip(bars, shap_vals)):
            width = bar.get_width()
            abs_width = abs(width)
            
            if abs_width < max_abs_val * 0.15:
                label_x_pos = width + (max_abs_val * 0.02 if width > 0 else -max_abs_val * 0.02)
                ha = 'left' if width > 0 else 'right'
            else:
                label_x_pos = width * 0.5
                ha = 'center'
            
            ax.text(label_x_pos, bar.get_y() + bar.get_height()/2, 
                   f'{val:+,.0f} zł', 
                   va='center', ha=ha,
                   fontsize=9, fontweight='bold',
                   color='white' if abs_width >= max_abs_val * 0.15 else 'black')
        
        ax.axvline(x=0, color='black', linestyle='-', linewidth=0.8)
        
        ax.text(0.02, 0.98, f'Base value: {base_value:,.0f} zł', 
               transform=ax.transAxes, fontsize=10,
               verticalalignment='top', bbox=dict(boxstyle='round', facecolor='wheat', alpha=0.5))
        
        x_margin = max_abs_val * 0.1
        ax.set_xlim(min(shap_vals) - x_margin, max(shap_vals) + x_margin)
        
        plt.tight_layout()
        
        buffer = io.BytesIO()
        plt.savefig(buffer, format='png', dpi=100, bbox_inches='tight')
        buffer.seek(0)
        image_base64 = base64.b64encode(buffer.read()).decode('utf-8')
        plt.close(fig)
        
        return image_base64
        
    except Exception as e:
        print(f"Error generating SHAP bar plot: {e}")
        return None


def generate_shap_waterfall(shap_values, features_dict, feature_names, base_value, final_prediction):
    try:
        contributions = []
        for i, feature_name in enumerate(feature_names):
            contribution = shap_values[0][i]
            if abs(contribution) > 100:  
                contributions.append({
                    'feature': feature_name,
                    'value': features_dict.get(feature_name, 0),
                    'shap': contribution
                })
        
        contributions.sort(key=lambda x: abs(x['shap']), reverse=True)
        top_contributions = contributions[:10]
        
        fig, ax = plt.subplots(figsize=(14, 8))
        
        n = len(top_contributions) + 2  
        positions = list(range(n))
        
        values = [base_value] + [c['shap'] for c in top_contributions] + [0]
        cumulative = [base_value]
        
        for val in values[1:-1]:
            cumulative.append(cumulative[-1] + val)
        cumulative.append(final_prediction)
        
        labels = ['Base\nValue'] + [f"{c['feature'][:20]}\n= {c['value']}" for c in top_contributions] + ['Final\nPrediction']
        
        for i in range(n):
            if i == 0: 
                ax.bar(i, cumulative[i], color='lightgray', alpha=0.7, width=0.6)
                ax.text(i, cumulative[i]/2, f'{cumulative[i]:,.0f} zł', 
                       ha='center', va='center', fontweight='bold', fontsize=9)
            elif i == n - 1:  
                ax.bar(i, cumulative[i], color='gold', alpha=0.8, width=0.6, edgecolor='darkgoldenrod', linewidth=2)
                ax.text(i, cumulative[i]/2, f'{cumulative[i]:,.0f} zł', 
                       ha='center', va='center', fontweight='bold', fontsize=10, color='darkred')
            else: 
                val = values[i]
                start = cumulative[i-1]
                color = '#ff0051' if val > 0 else '#008bfb'
                
                if val > 0:
                    ax.bar(i, val, bottom=start, color=color, alpha=0.8, width=0.6)
                    text_y = start + val/2
                else:
                    ax.bar(i, abs(val), bottom=start + val, color=color, alpha=0.8, width=0.6)
                    text_y = start + val/2
                
                ax.text(i, text_y, f'{val:+,.0f} zł', 
                       ha='center', va='center', fontweight='bold', fontsize=8, color='white')
                
                if i < n - 1:
                    ax.plot([i + 0.3, i + 0.7], [cumulative[i], cumulative[i]], 
                           'k--', linewidth=1, alpha=0.5)
        
        ax.set_xticks(positions)
        ax.set_xticklabels(labels, rotation=45, ha='right', fontsize=8)
        ax.set_ylabel('Price (zł)', fontsize=11, fontweight='bold')
        ax.set_title('Waterfall Chart: How Each Feature Contributes to Final Price', 
                    fontsize=13, fontweight='bold', pad=20)
        
        ax.yaxis.grid(True, linestyle='--', alpha=0.3)
        ax.set_axisbelow(True)
        
        ax.yaxis.set_major_formatter(plt.FuncFormatter(lambda x, p: f'{x:,.0f}'))
        
        plt.tight_layout()
        
        buffer = io.BytesIO()
        plt.savefig(buffer, format='png', dpi=100, bbox_inches='tight')
        buffer.seek(0)
        image_base64 = base64.b64encode(buffer.read()).decode('utf-8')
        plt.close(fig)
        
        return image_base64
        
    except Exception as e:
        print(f"Error generating waterfall plot: {e}")
        return None

if __name__ == "__main__":
    app.run(host="0.0.0.0", port=5001, debug=True, use_reloader=False)
