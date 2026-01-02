import numpy as np
import psycopg2
import geopandas as gpd
from shapely.geometry import Point
import pandas as pd

class POIFeatureEngineer:
    
    def __init__(self, conn_params):
        self.conn_params = conn_params
        self.poi_cache = {}
        
        self.poi_config = {
            'transport': {
                'stops': {
                    'table': 'stops',
                    'radii': [500],  
                    'weights': {'bus': 1.0, 'tram': 2.0},  
                    'features': [
                        'count_in_500m',
                        'bus_stops_500m', 'tram_stops_500m',
                    ]
                },
                'railway_station': {
                    'table': 'railway_stations',
                    'radii': [2000],
                    'features': ['count_in_2000m']
                }
            },
            'education': {
                'school': {
                    'table': 'schools',
                    'radii': [500],
                    'features': ['count_in_500m', 'dist_to_nearest']
                },
                'kindergarten': {
                    'table': 'kindergartens_nurseries',
                    'radii': [500],
                    'features': ['count_in_500m', 'dist_to_nearest']
                },
                'university': {
                    'table': 'universities_points',
                    'radii': [2000],
                    'features': ['count_in_2000m', 'dist_to_nearest', 'in_university_district']
                }
            },
            'health': {
                'first_aid': {
                    'table': 'first_aid_points',
                    'radii': [500],
                    'features': ['count_in_500m', 'dist_to_nearest']
                }
            },
            'amenities': {
                'shop': {
                    'table': 'shops',
                    'radii': [500],
                    'features': ['count_in_500m']
                }
            },
            'recreation': {
                'green_area': {
                    'table': 'green_areas',
                    'radii': [1000],
                    'features': ['count_in_1000m', 
                                'green_coverage_ratio']
                }
            }
        }
    
    def load_poi_data(self, poi_types=None):
        if poi_types is None:
            poi_types = self._get_all_poi_types()
        
        gdfs = {}
        
        try:
            conn = psycopg2.connect(**self.conn_params)
            
            for category, pois in self.poi_config.items():
                for poi_type, config in pois.items():
                    if poi_type not in poi_types:
                        continue
                    
                    table_name = config['table']
                    
                    try:
                        cur = conn.cursor()
                        cur.execute("""
                            SELECT column_name
                            FROM information_schema.columns
                            WHERE table_name=%s;
                        """, (table_name,))
                        existing_cols = [row[0] for row in cur.fetchall()]
                        cur.close()
                        
                        cols_to_select = ['geom']
                        optional_cols = ['name', 'amenity', 'tram', 'bus']
                        
                        for col in optional_cols:
                            if col in existing_cols:
                                cols_to_select.append(col)
                        
                        sql = f"SELECT {', '.join(cols_to_select)} FROM {table_name};"
                        gdf = gpd.read_postgis(sql, conn, geom_col='geom', crs="EPSG:4326")
                        
                        for col in optional_cols:
                            if col not in gdf.columns:
                                gdf[col] = None
                        
                        if not gdf.empty:
                            gdfs[poi_type] = gdf
                            print(f"Loaded {len(gdf)} {poi_type}(s) from {table_name}")
                        else:
                            print(f"Table {table_name} is empty")
                            
                    except Exception as e:
                        print(f"Error loading {table_name}: {e}")
            
            conn.close()
            
        except Exception as e:
            print(f"Database connection error: {e}")
        
        self.poi_cache = gdfs
        return gdfs
    
    def _get_all_poi_types(self):
        poi_types = []
        for category, pois in self.poi_config.items():
            poi_types.extend(pois.keys())
        return poi_types
    
    def calculate_poi_features(self, lat, lon, gdfs=None):
        if gdfs is None:
            gdfs = self.poi_cache
        
        if not gdfs:
            print("No POI data loaded. Call load_poi_data() first.")
            return {}
        
        point = Point(lon, lat)
        point_gdf = gpd.GeoDataFrame(geometry=[point], crs="EPSG:4326")
        point_m = point_gdf.to_crs(epsg=3857).iloc[0].geometry
        
        features = {}
        
        for category, pois in self.poi_config.items():
            for poi_type, config in pois.items():
                if poi_type not in gdfs or gdfs[poi_type].empty:
                    continue
                
                gdf = gdfs[poi_type]
                gdf_m = gdf.to_crs(epsg=3857)
                
                distances = gdf_m.geometry.distance(point_m)
                
                for radius in config['radii']:
                    count = (distances <= radius).sum()
                    features[f'{poi_type}_count_{radius}m'] = count
                
                if len(distances) > 0:
                    min_dist = distances.min()
                    features[f'{poi_type}_dist_nearest'] = min_dist
                else:
                    features[f'{poi_type}_dist_nearest'] = 9999
                
                if poi_type == 'stops':
                    features.update(self._calculate_transport_features(
                        gdf, gdf_m, distances, point_m
                    ))
                
                elif poi_type == 'green_area':
                    features.update(self._calculate_green_area_features(
                        gdf, gdf_m, point_m
                    ))
                
                elif poi_type == 'university':
                    features.update(self._calculate_university_features(
                        gdf_m, distances
                    ))
        
        return features
    
    def _calculate_transport_features(self, gdf, gdf_m, distances, point_m):
        features = {}
        
        nearby_500 = gdf_m[distances <= 500]
        
        if 'bus' in gdf.columns:
            bus_stops = nearby_500[nearby_500['bus'] == 'yes']
            features['bus_stops_500m'] = len(bus_stops)
        else:
            features['bus_stops_500m'] = 0
        
        if 'tram' in gdf.columns:
            tram_stops = nearby_500[nearby_500['tram'] == 'yes']
            features['tram_stops_500m'] = len(tram_stops)
        else:
            features['tram_stops_500m'] = 0
        
        transport_score = (
            features['bus_stops_500m'] * 1.0 + 
            features['tram_stops_500m'] * 2.0
        )
        features['transport_accessibility_score'] = transport_score
        
        if transport_score >= 8:
            features['transport_category'] = 'excellent'
        elif transport_score >= 5:
            features['transport_category'] = 'good'
        elif transport_score >= 2:
            features['transport_category'] = 'moderate'
        else:
            features['transport_category'] = 'poor'
        
        return features
    
    def _calculate_green_area_features(self, gdf, gdf_m, point_m):
        features = {}
        
        nearby_500 = gdf_m[gdf_m.geometry.distance(point_m) <= 500]
        
        if len(nearby_500) > 0:
            total_area = nearby_500.geometry.area.sum()  
            features['green_area_total_500m'] = total_area
            
            circle_area = np.pi * 500**2
            features['green_coverage_ratio'] = min(total_area / circle_area, 1.0)
        else:
            features['green_area_total_500m'] = 0
            features['green_coverage_ratio'] = 0
        
        return features
    
    def _calculate_university_features(self, gdf_m, distances):
        features = {}
        
        features['in_university_district'] = 1 if (distances <= 1000).any() else 0
        
        return features
    
    def _calculate_composite_scores(self, features):
        
        composite = {}
        
        accessibility_components = []
        
        transport_score = features.get('transport_accessibility_score', 0)
        accessibility_components.append(min(transport_score * 5, 30))
        
        schools_500 = features.get('school_count_500m', 0)
        kindergartens_500 = features.get('kindergarten_count_500m', 0)
        education_score = min((schools_500 * 5 + kindergartens_500 * 3), 20)
        accessibility_components.append(education_score)
        
        shops_500 = features.get('shop_count_500m', 0)
        shopping_score = min(shops_500 * 2, 15)
        accessibility_components.append(shopping_score)
        
        health_500 = features.get('first_aid_count_500m', 0)
        health_score = min(health_500 * 7.5, 15)
        accessibility_components.append(health_score)
        
        playgrounds_500 = features.get('playground_count_500m', 0)
        green_ratio = features.get('green_coverage_ratio', 0)
        recreation_score = min(playgrounds_500 * 5 + green_ratio * 10, 20)
        accessibility_components.append(recreation_score)
        
        composite['location_quality_score'] = sum(accessibility_components)
        
        family_score = (
            features.get('kindergarten_count_500m', 0) * 3 +
            features.get('school_count_1000m', 0) * 2 +
            features.get('playground_count_500m', 0) * 2 +
            features.get('green_coverage_ratio', 0) * 10
        )
        composite['family_friendliness_score'] = min(family_score, 30)
        
        student_score = (
            features.get('in_university_district', 0) * 15 +
            features.get('transport_accessibility_score', 0) * 2 +
            features.get('shop_count_500m', 0) * 1
        )
        composite['student_appeal_score'] = min(student_score, 30)
        
        urban_score = (
            features.get('transport_accessibility_score', 0) * 3 +
            features.get('shop_count_500m', 0) * 1.5 +
            features.get('railway_station_count_1000m', 0) * 5
        )
        composite['urban_lifestyle_score'] = min(urban_score, 40)
        
        total_score = composite['location_quality_score']
        if total_score >= 75:
            composite['location_tier'] = 'premium'
        elif total_score >= 50:
            composite['location_tier'] = 'good'
        elif total_score >= 30:
            composite['location_tier'] = 'average'
        else:
            composite['location_tier'] = 'below_average'
        
        return composite
    
    def enrich_dataset(self, df, lat_col='lat', lon_col='lon'):
        if self.poi_cache is None or not self.poi_cache:
            print("Loading POI data...")
            self.load_poi_data()
        
        print(f"Enriching {len(df)} records with POI features...")
        
        all_features = []
        
        for idx, row in df.iterrows():
            if idx % 100 == 0:
                print(f"Processing {idx}/{len(df)}...")
            
            lat = row[lat_col]
            lon = row[lon_col]
            
            if pd.isna(lat) or pd.isna(lon):
                all_features.append({})
                continue
            
            poi_features = self.calculate_poi_features(lat, lon)
            all_features.append(poi_features)
        
        poi_df = pd.DataFrame(all_features)
        
        result = pd.concat([df.reset_index(drop=True), poi_df], axis=1)
        
        print(f"Added {len(poi_df.columns)} POI features")
        
        return result