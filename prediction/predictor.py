import pandas as pd
import numpy as np
import xgboost as xgb
import lightgbm as lgb
from sklearn.model_selection import train_test_split, cross_val_score, GridSearchCV
from sklearn.preprocessing import LabelEncoder, StandardScaler, MinMaxScaler
from sklearn.metrics import mean_squared_error, mean_absolute_error, r2_score
import matplotlib.pyplot as plt
import seaborn as sns
import requests
import geopandas as gpd
from shapely.geometry import Point
from poi_features import POIFeatureEngineer
import warnings
import time
warnings.filterwarnings('ignore')

class KrakowRealEstatePredictor:
    def __init__(self, gdf_sim=None, normalize_coords=True, conn_params=None):
        self.xgb_model = None
        self.lgb_model = None
        self.label_encoders = {}
        self.target_encoders = {}
        self.ordinal_mappings = {}
        self.one_hot_columns = []
        self.coord_scaler = None
        self.feature_names = None
        self.target_col = 'price'
        self.gdf_sim = gdf_sim  
        self.normalize_coords = normalize_coords
        self.training_history = {'xgb': None, 'lgb': None}
        self.feature_stats = None  

        if conn_params:
            print("Initializing POI Feature Engineer...")
            self.poi_engineer = POIFeatureEngineer(conn_params)
            self.poi_engineer.load_poi_data()
        else:
            self.poi_engineer = None
            print("No conn_params provided")
        
    def load_and_preprocess_data(self, df):
        data = df.copy()

        initial_count = len(data)
    
        data = data.dropna(subset=['lat', 'lon'])
    
        if 'kod_sim' in data.columns:
            data = data[data['kod_sim'].notna()]
    
        dropped = initial_count - len(data)
        if dropped > 0:
            print(f"Dropped {dropped} records without location data ({dropped/initial_count*100:.1f}%)")
    
        return self._feature_engineering(data)
    
    def _add_poi_features(self, data):
        
        if self.poi_engineer is None:
            print("Skipping POI features - POI engineer not initialized")
            return data
        
        lat_col = None
        lon_col = None
        
        for lat_name in ['lat', 'loc_lat']:
            if lat_name in data.columns:
                lat_col = lat_name
                break
        
        for lon_name in ['lon', 'loc_lon']:
            if lon_name in data.columns:
                lon_col = lon_name
                break
        
        if lat_col is None or lon_col is None:
            print("Skipping POI features - no coordinates in data")
            return data
        
        print(f"Enriching data with POI features using {lat_col}, {lon_col}...")
        enriched = self.poi_engineer.enrich_dataset(data, lat_col=lat_col, lon_col=lon_col)
        
        return enriched
    
    def _feature_engineering(self, data):
        print("Engineering features...")
        
        if data['price'].dtype == 'object':
            data['price'] = pd.to_numeric(data['price'], errors='coerce')
        
        data['price_m2_calculated'] = data['price'] / data['area']
        
        current_year = 2025
        if 'year' in data.columns:
            data['building_age'] = current_year - pd.to_numeric(data['year'], errors='coerce')
        
        if 'floor_pk' in data.columns and 'floor_max' in data.columns:
            data['floor_pk'] = pd.to_numeric(data['floor_pk'], errors='coerce')
            data['floor_max'] = pd.to_numeric(data['floor_max'], errors='coerce')
            data['floor_ratio'] = data['floor_pk'] / data['floor_max']
            
        if 'area' in data.columns and 'rooms' in data.columns:
            data['area_per_room'] = data['area'] / pd.to_numeric(data['rooms'], errors='coerce')
        
        boolean_features = [
            'rolety antywłamaniowe', 'drzwi / okna antywłamaniowe',
            'domofon / wideofon', 'monitoring / ochrona', 'system alarmowy',
            'teren zamknięty', 'internet', 'telewizja kablowa', 'balkon',
            'pom. użytkowe', 'garaż/miejsce parkingowe', 'piwnica', 'ogródek',
            'taras', 'winda', 'meble', 'pralka', 'zmywarka', 'lodówka',
            'kuchenka', 'piekarnik', 'telewizor', 'klimatyzacja'
        ]
        
        for feature in boolean_features:
            if feature in data.columns:
                data[f'{feature}_bool'] = data[feature].astype(int)
        
        safety = [
            'rolety antywłamaniowe_bool', 'drzwi / okna antywłamaniowe_bool',
            'domofon / wideofon_bool', 'monitoring / ochrona_bool', 'system alarmowy_bool',
            'teren zamknięty_bool'
        ]

        media = ['internet_bool', 'telewizja kablowa_bool']

        add_rooms = [
            'balkon_bool', 'pom. użytkowe_bool', 'garaż/miejsce parkingowe_bool', 
            'piwnica_bool', 'ogródek_bool', 'taras_bool'
        ]

        comfort = [
            'meble_bool', 'pralka_bool', 'zmywarka_bool', 'lodówka_bool',
            'kuchenka_bool', 'piekarnik_bool', 'telewizor_bool', 'klimatyzacja_bool', 'winda_bool'
        ]

        existing_safety = [f for f in safety if f in data.columns]
        existing_media = [f for f in media if f in data.columns]
        existing_rooms = [f for f in add_rooms if f in data.columns]
        existing_comfort = [f for f in comfort if f in data.columns]
        
        data['total_amenities_safety'] = data[existing_safety].sum(axis=1) if existing_safety else 0
        data['total_amenities_media'] = data[existing_media].sum(axis=1) if existing_media else 0
        data['total_amenities_add_rooms'] = data[existing_rooms].sum(axis=1) if existing_rooms else 0
        data['total_amenities_comfort'] = data[existing_comfort].sum(axis=1) if existing_comfort else 0

        data = self._add_location_features(data)
        
        data = self._add_sim_features(data)

        data = self._add_poi_features(data)

        return self._select_and_clean_features(data)
    
    def _add_location_features(self, data):
        lat_col = None
        lon_col = None
        
        for lat_name in ['lat', 'loc_lat', 'latitude']:
            if lat_name in data.columns:
                lat_col = lat_name
                break
        
        for lon_name in ['lon', 'loc_lon', 'longitude']:
            if lon_name in data.columns:
                lon_col = lon_name
                break
        
        if lat_col and lon_col:
            data[lat_col] = pd.to_numeric(data[lat_col], errors='coerce')
            data[lon_col] = pd.to_numeric(data[lon_col], errors='coerce')
            
            center_lat, center_lon = 50.0619, 19.9368
            data['dist_to_center'] = self._haversine_distance(
                data[lat_col], data[lon_col], center_lat, center_lon
            )
            
            landmarks = {
                'wawel_castle': (50.0544, 19.9356),
                'kazimierz': (50.0500, 19.9450),
                'nowa_huta': (50.0770, 20.0330),
                'main_station': (50.0677, 19.9445)
            }
            
            for landmark_name, (landmark_lat, landmark_lon) in landmarks.items():
                data[f'dist_to_{landmark_name}'] = self._haversine_distance(
                    data[lat_col], data[lon_col], landmark_lat, landmark_lon
                )
        
        return data
    
    def _add_sim_features(self, data):
        if 'kod_sim' not in data.columns:
            print("No kod_sim column found - skipping SIM area features")
            return data
    
        data['kod_sim'] = pd.to_numeric(data['kod_sim'], errors='coerce').astype('Int64')
    
        if 'price' in data.columns:
            sim_stats = data.groupby('kod_sim').agg({
                'price': ['mean', 'median', 'std', 'count'],
                'area': ['mean', 'median'],
                'price_m2_calculated': ['mean', 'median', 'std']
            }).fillna(0)
    
            sim_stats.columns = ['_'.join(col).strip() for col in sim_stats.columns]

            sim_stats.index = sim_stats.index.astype('Int64')

            sim_stats['price_mean_rank'] = sim_stats['price_mean'].rank(pct=True)
            sim_stats['price_m2_mean_rank'] = sim_stats['price_m2_calculated_mean'].rank(pct=True)

    
            self.sim_stats = sim_stats.copy()

            data['sim_avg_price'] = data['kod_sim'].map(sim_stats['price_mean']).fillna(0)
            data['sim_median_price'] = data['kod_sim'].map(sim_stats['price_median']).fillna(0)
            data['sim_price_std'] = data['kod_sim'].map(sim_stats['price_std']).fillna(0)
            data['sim_property_count'] = data['kod_sim'].map(sim_stats['price_count']).fillna(0)
            data['sim_avg_area'] = data['kod_sim'].map(sim_stats['area_mean']).fillna(0)
            data['sim_avg_price_m2'] = data['kod_sim'].map(sim_stats['price_m2_calculated_mean']).fillna(0)
            data['sim_price_m2_std'] = data['kod_sim'].map(sim_stats['price_m2_calculated_std']).fillna(0)
            data['sim_price_m2_rank'] = data['kod_sim'].map(sim_stats['price_m2_mean_rank']).fillna(0.5)

            sim_price_high = data['sim_avg_price'].quantile(0.75)
            sim_price_low = data['sim_avg_price'].quantile(0.25)

            def categorize_sim_tier(avg_price):
                if avg_price >= sim_price_high:
                    return 'premium'
                elif avg_price <= sim_price_low:
                    return 'budget'
                else:
                    return 'mid_market'

            data['sim_market_tier'] = data['sim_avg_price'].apply(categorize_sim_tier)
            data['sim_price_volatility'] = np.where(data['sim_avg_price'] != 0,
                                                    data['sim_price_std'] / data['sim_avg_price'],
                                                    0)
            data['sim_market_liquidity'] = pd.cut(data['sim_property_count'].astype(float),
                                                  bins=[0, 5, 15, 50, float('inf')],
                                                  labels=['very_low', 'low', 'medium', 'high']).astype(str).fillna('very_low')

        return data
    
    def _haversine_distance(self, lat1, lon1, lat2, lon2):
        lat1, lon1, lat2, lon2 = map(np.radians, [lat1, lon1, lat2, lon2])
        
        dlat = lat2 - lat1
        dlon = lon2 - lon1
        a = np.sin(dlat/2)**2 + np.cos(lat1) * np.cos(lat2) * np.sin(dlon/2)**2
        c = 2 * np.arcsin(np.sqrt(a))
        r = 6371  
        return c * r
    
    def _select_and_clean_features(self, data):
        numerical_features = [
            'area', 'rooms', 'rent', 'building_age',
            'floor_pk', 'floor_max', 'floor_ratio',
            'area_per_room', 'total_amenities_safety', 'total_amenities_media',
            'total_amenities_add_rooms', 'total_amenities_comfort',
  
            'dist_to_center',
            'dist_to_wawel_castle', 'dist_to_kazimierz',
            'dist_to_nowa_huta', 'dist_to_main_station',

            'sim_avg_price', 'sim_median_price', 

            'sim_property_count',
            'sim_avg_area', 'sim_avg_price_m2', 
 
            'sim_price_m2_rank',
            'sim_price_volatility',

            #Transport
            'stops_count_500m',
            'bus_stops_500m', 'tram_stops_500m',

            'railway_station_count_2000m',

            # Education
            'school_count_500m', 'school_dist_nearest',
            'kindergarten_count_500m', 
            'university_count_2000m', 'university_dist_nearest', 'in_university_district',
            
            # Amenities
            'shop_count_500m',
            
            # Recreation
            'green_area_count_1000m', 'green_coverage_ratio',
            
        ]
        
        categorical_features = [
            'heating', 'condition', 'market', 'property', 'privpub', 
            'building', 'sim_market_tier', 'sim_market_liquidity'
        ]
        
        boolean_features = [col for col in data.columns if col.endswith('_bool')]
        
        selected_features = []
        
        for feat in numerical_features:
            if feat in data.columns:
                selected_features.append(feat)
                data[feat] = pd.to_numeric(data[feat], errors='coerce')
                data[feat].fillna(data[feat].median(), inplace=True)
        
        garbage_values = ['inne', 'brak informacji', 'brak', 'n/a', 'nie dotyczy', '']

        for feat in categorical_features:
            if feat in data.columns:
                selected_features.append(feat)
                if data[feat].dtype == 'object':
                    data[feat] = data[feat].str.lower().str.strip()
                
                data[feat] = data[feat].replace(garbage_values, 'unknown')
                    
                mode_candidates = data[feat][data[feat] != 'unknown'].mode()
                mode_value = mode_candidates[0] if len(mode_candidates) > 0 else 'unknown'
                data[feat].fillna(mode_value, inplace=True)
        
        for feat in boolean_features:
            if feat in data.columns:
                selected_features.append(feat)
        
        coord_features = ['lat', 'lon']
        for feat in coord_features:
            if feat in data.columns:
                data[feat] = pd.to_numeric(data[feat], errors='coerce')
                if not data[feat].isnull().all(): 
                    selected_features.append(feat)
                    data[feat].fillna(data[feat].median(), inplace=True)
        
        if self.normalize_coords and 'lat' in selected_features and 'lon' in selected_features:
            self.coord_scaler = MinMaxScaler()
            coord_data = data[['lat', 'lon']].values
            normalized_coords = self.coord_scaler.fit_transform(coord_data)
            data['lat_normalized'] = normalized_coords[:, 0]
            data['lon_normalized'] = normalized_coords[:, 1]
            
            selected_features.remove('lat')
            selected_features.remove('lon')
            selected_features.extend(['lat_normalized', 'lon_normalized'])
        
        self.feature_stats = {}
        for feat in selected_features:
            if data[feat].dtype in ['int64', 'float64']:
                self.feature_stats[feat] = {
                    'median': data[feat].median(),
                    'mean': data[feat].mean(),
                    'mode': data[feat].mode().iloc[0] if not data[feat].mode().empty else 0
                }
            else:
                self.feature_stats[feat] = {
                    'mode': data[feat].mode().iloc[0] if not data[feat].mode().empty else 'unknown'
                }
        
        self.feature_names = selected_features
        
        return data[selected_features + [self.target_col]].copy()
    
    def encode_categorical_features(self, data):
        print("Encoding categorical features...")
        
        data_encoded = data.copy()
        
        ordinal_features = {
        }
        
        nominal_features = [
            'heating', 'market', 'condition', 'building',
            'sim_market_tier', 'sim_market_liquidity',
            'transport_category', 'location_tier'
        ]
        
        for feature, categories in ordinal_features.items():
            if feature in data_encoded.columns and feature != self.target_col:
                category_map = {cat: i for i, cat in enumerate(categories)}
                category_map['unknown'] = len(categories)
                
                self.ordinal_mappings[feature] = category_map
                
                data_encoded[feature] = data_encoded[feature].fillna('unknown').map(category_map)
                data_encoded[feature] = data_encoded[feature].fillna(len(categories)) 
                
                print(f"Ordinal encoding for {feature}: {len(categories)} levels")
        
        nominal_cols_present = [col for col in nominal_features if col in data_encoded.columns and col != self.target_col]
        
        if nominal_cols_present:

            garbage_values = ['inne', 'brak informacji', 'brak', 'n/a', 'nie dotyczy', '']
        
            for col in nominal_cols_present:
                data_encoded[col] = data_encoded[col].str.lower().str.strip()
                data_encoded[col] = data_encoded[col].replace(garbage_values, 'unknown')
                data_encoded[col] = data_encoded[col].fillna('unknown')
            
            original_shape = data_encoded.shape[1]
            
            data_encoded = pd.get_dummies(
                data_encoded, 
                columns=nominal_cols_present, 
                drop_first=False,  
                prefix_sep='_'
            )
            
            unknown_cols = [col for col in data_encoded.columns if col.endswith('_unknown')]
            if unknown_cols:
                data_encoded = data_encoded.drop(columns=unknown_cols)
            
            new_columns = [col for col in data_encoded.columns 
                      if col not in self.feature_names 
                      and col != self.target_col
                      and not col.endswith('_unknown')]
            self.one_hot_columns.extend(new_columns)
            
            print(f"Shape change: {original_shape} -> {data_encoded.shape[1]}")
        
        remaining_categorical = data_encoded.select_dtypes(include=['object', 'category']).columns
        remaining_categorical = [col for col in remaining_categorical if col != self.target_col]
        
        return data_encoded
    
    def geocode_address(self, address):
        try:
            full_address = f"{address}, Kraków, Poland"
            
            url = "https://nominatim.openstreetmap.org/search"
            params = {
                'q': full_address,
                'format': 'json',
                'limit': 1,
                'countrycodes': 'pl', 
                'bounded': 1,
                'viewbox': '19.7,50.2,20.2,49.9'  
            }
            
            headers = {'User-Agent': 'KrakowRealEstate/1.0'}
            
            response = requests.get(url, params=params, headers=headers, timeout=10)
            response.raise_for_status()
            
            data = response.json()
            
            if data:
                lat = float(data[0]['lat'])
                lon = float(data[0]['lon'])
                
                if 49.9 <= lat <= 50.2 and 19.7 <= lon <= 20.2:
                    print(f"Geocoded: {address} → ({lat:.4f}, {lon:.4f})")
                    return lat, lon
                else:
                    print(f"Address outside Krakow area: {address}")
                    return None, None
            else:
                print(f"Address not found: {address}")
                return None, None
                
        except Exception as e:
            print(f"Geocoding error for {address}: {e}")
            return None, None
    
    def get_sim_code_from_coordinates(self, lat, lon):
        if self.gdf_sim is None:
            print("No SIM geodataframe provided")
            return None
        try:
            point = Point(lon, lat) 
            point_gdf = gpd.GeoDataFrame(geometry=[point], crs="EPSG:4326").to_crs(self.gdf_sim.crs)
            gdf_joined = gpd.sjoin(point_gdf, self.gdf_sim, how="left", predicate="within")

            sim_code = gdf_joined.iloc[0].ogc_fid
            print(f"Point ({lat:.4f}, {lon:.4f}) is in SIM area: {sim_code}")
            return int(sim_code)
            
        except Exception as e:
            print(f"Error finding SIM area: {e}")
            return None

    def train_models(self, data_encoded):
        print("Training models...")
        
        X = data_encoded.drop(columns=[self.target_col])
        y = data_encoded[self.target_col]
        
        X = X.replace([np.inf, -np.inf], np.nan)

        for col in X.columns:
            if X[col].dtype.name == 'category' or X[col].dtype == 'object':
                X[col] = X[col].fillna(X[col].mode()[0] if not X[col].mode().empty else 'unknown')
            else:
                X[col] = X[col].fillna(X[col].median())
        
        X_train, X_test, y_train, y_test = train_test_split(
            X, y, test_size=0.2, random_state=42, stratify=None
        )

        
        print(f"Training set: {X_train.shape}, Test set: {X_test.shape}")
        
        print("Training XGBoost...")
        start = time.time()
        self.xgb_model = xgb.XGBRegressor(
            n_estimators=1000,
            max_depth=6,
            learning_rate=0.1,
            subsample=0.8,
            colsample_bytree=0.8,
            random_state=42,
            early_stopping_rounds=50,
            reg_alpha=0.1,
            reg_lambda=0.1
        )
        
        self.xgb_model.fit(
            X_train, y_train,
            eval_set=[(X_train, y_train), (X_test, y_test)],
            verbose=False
        )
        
        end = time.time()
        print(f"Training completed in {end - start:.2f} seconds.")

        print("Training LightGBM...")
        self.lgb_model = lgb.LGBMRegressor(
            n_estimators=1000,
            max_depth=6,
            learning_rate=0.1,
            subsample=0.8,
            colsample_bytree=0.8,
            random_state=42,
            reg_alpha=0.1,
            reg_lambda=0.1,
            min_child_samples=20,
            min_split_gain=0.1,
            verbosity=-1
        )
        
        eval_result_lgb = {}
        self.lgb_model.fit(
            X_train, y_train,
            eval_set=[(X_train, y_train), (X_test, y_test)],
            callbacks=[
                lgb.early_stopping(50), 
                lgb.log_evaluation(0),
                lgb.record_evaluation(eval_result_lgb)
            ]
        )
        
        self.training_history['lgb'] = eval_result_lgb
        
        self.feature_names = list(X.columns)
        
        self._evaluate_models(X_test, y_test)
        
        return X_train, X_test, y_train, y_test
    
    def _evaluate_models(self, X_test, y_test):
        print("\nModel Evaluation:")
        print("="*50)
        
        models = {
            'XGBoost': self.xgb_model,
            'LightGBM': self.lgb_model
        }
        
        results = {}
        
        for name, model in models.items():
            y_pred = model.predict(X_test)
            
            mse = mean_squared_error(y_test, y_pred)
            mae = mean_absolute_error(y_test, y_pred)
            r2 = r2_score(y_test, y_pred)
            rmse = np.sqrt(mse)
            
            results[name] = {
                'RMSE': rmse,
                'MAE': mae,
                'R²': r2,
                'MAPE': np.mean(np.abs((y_test - y_pred) / y_test)) * 100
            }
            
            print(f"\n{name}:")
            print(f"  RMSE: {rmse:,.2f} zł")
            print(f"  MAE: {mae:,.2f} zł")
            print(f"  R²: {r2:.4f}")
            print(f"  MAPE: {results[name]['MAPE']:.2f}%")
        
        return results
    
    def analyze_feature_importance(self, top_n=15):
        print(f"\nAnalyzing top {top_n} most important features...")
        
        xgb_importance = self.xgb_model.feature_importances_
        lgb_importance = self.lgb_model.feature_importances_
        
        feature_importance_df = pd.DataFrame({
            'feature': self.feature_names,
            'xgb_importance': xgb_importance,
            'lgb_importance': lgb_importance
        })
        
        feature_importance_df['avg_importance'] = (
            feature_importance_df['xgb_importance'] + feature_importance_df['lgb_importance']
        ) / 2
        
        feature_importance_df = feature_importance_df.sort_values('xgb_importance', ascending=False)
        
        print("\nTop Feature Importances:")
        print("="*50)
        for idx, row in feature_importance_df.head(top_n).iterrows():
            print(f"{row['feature']:30s} | XGB: {row['xgb_importance']:.3f} | LGB: {row['lgb_importance']:.3f} | Avg: {row['avg_importance']:.3f}")
        
        return feature_importance_df

    def plot_feature_importance(self, feature_importance_df, top_n=15):
        plt.style.use('default')
        fig, (ax1, ax2) = plt.subplots(1, 2, figsize=(15, 8))
        
        top_features = feature_importance_df.head(top_n)
        
        x = np.arange(len(top_features))
        width = 0.35
        
        ax1.barh(x - width/2, top_features['xgb_importance'], width, 
                label='XGBoost', alpha=0.8, color='#1f77b4')
        ax1.barh(x + width/2, top_features['lgb_importance'], width,
                label='LightGBM', alpha=0.8, color='#ff7f0e')
        
        ax1.set_xlabel('Feature Importance')
        ax1.set_title('XGBoost vs LightGBM Feature Importance')
        ax1.set_yticks(x)
        ax1.set_yticklabels(top_features['feature'])
        ax1.legend()
        ax1.grid(axis='x', alpha=0.3)
        
        ax2.barh(range(len(top_features)), top_features['avg_importance'], 
                color='#2ca02c', alpha=0.8)
        ax2.set_xlabel('Average Feature Importance')
        ax2.set_title('Average Feature Importance (Both Models)')
        ax2.set_yticks(range(len(top_features)))
        ax2.set_yticklabels(top_features['feature'])
        ax2.grid(axis='x', alpha=0.3)
        
        plt.tight_layout()
        plt.show()
    
    def _encode_features_for_prediction(self, features_dict):
        features_encoded = features_dict.copy()
        
        for feature, category_map in self.ordinal_mappings.items():
            if feature in features_encoded:
                value = str(features_encoded[feature])
                features_encoded[feature] = category_map.get(value, category_map.get('unknown', 0))
                print(f"Ordinal encoded: {feature} : {features_encoded[feature]}")
        
        
        one_hot_base_features = set()
        for col in self.one_hot_columns:
            if '_' in col:
                base_feature = col.rsplit('_', 1)[0]  
                one_hot_base_features.add(base_feature)
        
        for base_feature in one_hot_base_features:
            if base_feature in features_encoded:
                original_value = str(features_encoded[base_feature])
                del features_encoded[base_feature]  
                
                for one_hot_col in self.one_hot_columns:
                    if one_hot_col.startswith(f'{base_feature}_'):
                        features_encoded[one_hot_col] = 0
                
                target_col = f'{base_feature}_{original_value}'
                if target_col in self.one_hot_columns:
                    features_encoded[target_col] = 1

        print(features_encoded)
        return features_encoded
    
    def predict_price(self, apartment_features=None, address=None, model_type='xgb', show_details=True):
        if apartment_features is None:
            apartment_features = {}
        
        features_dict = apartment_features.copy()
        
        if address:
            print(f"Geocoding address: {address}")
            lat, lon = self.geocode_address(address)
            
            if lat and lon:
                landmarks = {
                    'center': (50.0619, 19.9368),
                    'wawel_castle': (50.0544, 19.9356),
                    'kazimierz': (50.0500, 19.9450),
                    'nowa_huta': (50.0770, 20.0330),
                    'main_station': (50.0677, 19.9445)
                }
                
                for landmark_name, (landmark_lat, landmark_lon) in landmarks.items():
                    dist_key = f'dist_to_{landmark_name}'
                    features_dict[dist_key] = self._haversine_distance(lat, lon, landmark_lat, landmark_lon)
                
                if self.normalize_coords and self.coord_scaler:
                    normalized_coords = self.coord_scaler.transform([[lat, lon]])
                    features_dict['lat_normalized'] = normalized_coords[0][0]
                    features_dict['lon_normalized'] = normalized_coords[0][1]
                else:
                    features_dict['lat'] = lat
                    features_dict['lon'] = lon
                
                sim_code = self.get_sim_code_from_coordinates(lat, lon)
                if sim_code:
                    features_dict['kod_sim'] = int(sim_code)

                    if hasattr(self, 'sim_stats') and self.sim_stats is not None:
                        sim_idx = int(sim_code) if pd.notnull(sim_code) else None
                        if sim_idx in self.sim_stats.index:
                            sim_row = self.sim_stats.loc[sim_idx]
                            features_dict['sim_avg_price'] = float(sim_row.get('price_mean', 0))
                            features_dict['sim_median_price'] = float(sim_row.get('price_median', 0))
                            features_dict['sim_price_std'] = float(sim_row.get('price_std', 0))
                            features_dict['sim_property_count'] = int(sim_row.get('price_count', 0))
                            features_dict['sim_avg_area'] = float(sim_row.get('area_mean', 0))
                            features_dict['sim_avg_price_m2'] = float(sim_row.get('price_m2_calculated_mean', 0))
                            features_dict['sim_price_m2_std'] = float(sim_row.get('price_m2_calculated_std', 0))
                            features_dict['sim_price_m2_rank'] = float(sim_row.get('price_m2_mean_rank', 0.5))

                            sim_price_high = self.sim_stats['price_mean'].quantile(0.75)
                            sim_price_low = self.sim_stats['price_mean'].quantile(0.25)

                            if features_dict['sim_avg_price'] >= sim_price_high:
                                features_dict['sim_market_tier'] = 'premium'
                            elif features_dict['sim_avg_price'] <= sim_price_low:
                                features_dict['sim_market_tier'] = 'budget'
                            else:
                                features_dict['sim_market_tier'] = 'mid_market'

                            features_dict['sim_market_liquidity'] = str(pd.cut(
                                [features_dict['sim_property_count']],
                                bins=[0, 5, 15, 50, float('inf')],
                                labels=['very_low', 'low', 'medium', 'high']
                            )[0])

                            features_dict['sim_price_volatility'] = np.where(features_dict['sim_avg_price'] != 0,
                                                    features_dict['sim_price_std'] / features_dict['sim_avg_price'],
                                                    0)
                        else:
                            print(f"SIM code {sim_idx} not found in training SIM aggregates")

                if self.poi_engineer:
                    print("Calculating POI features for prediction...")
                    poi_features = self.poi_engineer.calculate_poi_features(lat, lon)
                    features_dict.update(poi_features)
            else:
                print("Could not geocode address, using default location features")
        
        print("Processing features...")
        for feature in self.feature_names:
            if feature not in features_dict:
                if feature in self.feature_stats:
                    if feature.endswith('_bool'):
                        features_dict[feature] = 0  
                    elif self.feature_stats[feature].get('median') is not None:
                        features_dict[feature] = self.feature_stats[feature]['median']
                    else:
                        features_dict[feature] = self.feature_stats[feature]['mode']
                else:
                    if any(feature.startswith(base + '_') for base in ['heating', 'condition', 'market', 'building', 'sim_market_tier', 'sim_market_liquidity', 
                                                                       'transport_category', 'location_tier'
                                                                       ]):
                        features_dict[feature] = 0
                    else:
                        features_dict[feature] = 0
        
        features_dict = self._recalculate_derived_features(features_dict)
        
        if show_details:
            print("Feature summary (non-zero/non-default values):")
            for key, value in features_dict.items():
                if value != 0 and value != 'unknown':
                    print(f"   {key}: {value}")
        
        features_dict = self._encode_features_for_prediction(features_dict)
        
        feature_array = []
        for feature in self.feature_names:
            if feature in features_dict:
                feature_array.append(features_dict[feature])
            else:
                feature_array.append(0) 
        
        feature_array = np.array(feature_array).reshape(1, -1)
        
        feature_array = np.nan_to_num(feature_array, nan=0.0, posinf=0.0, neginf=0.0)
        
        xgb_prediction = self.xgb_model.predict(feature_array)[0]
        lgb_prediction = self.lgb_model.predict(feature_array)[0]
        
        ensemble_prediction = (xgb_prediction + lgb_prediction) / 2
        
        if show_details:
            print("\nPredictions:")
            print("="*40)
            print(f"XGBoost:  {xgb_prediction:,.2f} zł")
            print(f"LightGBM: {lgb_prediction:,.2f} zł") 
            print(f"Ensemble: {ensemble_prediction:,.2f} zł")
            if 'area' in features_dict and features_dict['area'] > 0:
                print(f"Price/m²: {xgb_prediction/features_dict['area']:,.2f} zł/m²")
        
        return {
            'xgb_prediction': float(xgb_prediction),
            'lgb_prediction': float(lgb_prediction), 
            'ensemble_prediction': float(ensemble_prediction),
            'price_per_m2': float(xgb_prediction / features_dict.get('area', 1) if features_dict.get('area', 0) > 0 else 0),
            'features_used': features_dict
        }
    
    def _recalculate_derived_features(self, features_dict):
        if 'area' in features_dict and 'rooms' in features_dict and features_dict['rooms'] > 0:
            features_dict['area_per_room'] = features_dict['area'] / features_dict['rooms']
            print(f"   area_per_room: {features_dict['area']} / {features_dict['rooms']} = {features_dict['area_per_room']:.2f}")
        
        if 'floor_pk' in features_dict and 'floor_max' in features_dict and features_dict['floor_max'] > 0:
            features_dict['floor_ratio'] = features_dict['floor_pk'] / features_dict['floor_max']
            print(f"   floor_ratio: {features_dict['floor_pk']} / {features_dict['floor_max']} = {features_dict['floor_ratio']:.2f}")

        if 'year' in features_dict:
            features_dict['building_age'] = 2025 - int(features_dict['year'])
            print(f"   building age calculated as: {features_dict['building_age']}")
        
        safety_features = [
            'rolety antywłamaniowe_bool', 'drzwi / okna antywłamaniowe_bool',
            'domofon / wideofon_bool', 'monitoring / ochrona_bool', 'system alarmowy_bool',
            'teren zamknięty_bool'
        ]
        
        safety_count = sum(features_dict.get(feat, 0) for feat in safety_features)
        features_dict['total_amenities_safety'] = safety_count
        
        media_features = [
            'internet_bool', 'telewizja kablowa_bool'
        ]
        
        media_count = sum(features_dict.get(feat, 0) for feat in media_features)
        features_dict['total_amenities_media'] = media_count
        
        room_features = [
            'balkon_bool', 'pom. użytkowe_bool', 'garaż/miejsce parkingowe_bool', 
            'piwnica_bool', 'ogródek_bool', 'taras_bool'
        ]
        
        room_count = sum(features_dict.get(feat, 0) for feat in room_features)
        features_dict['total_amenities_add_rooms'] = room_count
        
        comfort_features = [
            'meble_bool', 'pralka_bool', 'zmywarka_bool', 'lodówka_bool',
            'kuchenka_bool', 'piekarnik_bool', 'telewizor_bool', 'klimatyzacja_bool', 'winda_bool'
        ]
        
        comfort_count = sum(features_dict.get(feat, 0) for feat in comfort_features)
        features_dict['total_amenities_comfort'] = comfort_count
        
        print(f"   total_amenities_safety: {safety_count}")
        print(f"   total_amenities_media: {media_count}")  
        print(f"   total_amenities_add_rooms: {room_count}")
        print(f"   total_amenities_comfort: {comfort_count}")
        
        return features_dict
    
    def analyze_prediction(self, apartment_features=None, address=None, model_type='xgb'):
        try:
            import shap
            
            prediction_result = self.predict_price(apartment_features, address, model_type, show_details=False)
            features_dict = prediction_result['features_used']
            
            feature_array = []
            for feature in self.feature_names:
                if feature in features_dict:
                    feature_array.append(features_dict[feature])
                else:
                    feature_array.append(0)
            
            feature_array = np.array(feature_array).reshape(1, -1)
            feature_array = np.nan_to_num(feature_array, nan=0.0, posinf=0.0, neginf=0.0)
            
            model = self.xgb_model if model_type == 'xgb' else self.lgb_model
            explainer = shap.TreeExplainer(model)
            shap_values = explainer.shap_values(feature_array)
            
            feature_contributions = []
            base_value = explainer.expected_value
            
            for i, feature_name in enumerate(self.feature_names):
                contribution = shap_values[0][i]
                if abs(contribution) > 1000:  
                    feature_contributions.append({
                        'feature': feature_name,
                        'value': features_dict.get(feature_name, 0),
                        'contribution': contribution,
                        'abs_contribution': abs(contribution)
                    })
            
            feature_contributions.sort(key=lambda x: x['abs_contribution'], reverse=True)
            
            print(f"\nPrediction Analysis ({model_type.upper()}):")
            print("="*50)
            print(f"Base prediction: {base_value:,.2f} zł")
            print(f"Final prediction: {prediction_result[f'{model_type}_prediction']:,.2f} zł")
            
            print(f"\nTop feature contributions:")
            for contrib in feature_contributions[:10]:
                sign = "+" if contrib['contribution'] > 0 else ""
                print(f"  {contrib['feature']:25s} ({contrib['value']}) → {sign}{contrib['contribution']:,.0f} zł")
            
            return {
                'prediction': prediction_result,
                'base_value': base_value,
                'feature_contributions': feature_contributions,
                'shap_values': shap_values
            }
            
        except ImportError:
            print("SHAP not available. Install with: pip install shap")
            return self.predict_price(apartment_features, address, model_type)
        except Exception as e:
            print(f"Error in SHAP analysis: {e}")
            return self.predict_price(apartment_features, address, model_type)

