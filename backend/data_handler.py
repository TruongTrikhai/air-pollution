import os
import json
import pandas as pd
import numpy as np
from datetime import datetime, timedelta
import logging
from config import Config
from aqi_calculator import AQICalculator
from utils import Formatter

logger = logging.getLogger(__name__)
class DataHandler:
    def __init__(self, csv_path=None, stations_json_path=None):
        self.csv_path = csv_path or Config.CSV_FILE_PATH
        self.stations_json_path = stations_json_path or Config.STATIONS_JSON_PATH
        self.df = None
        self.stations = None
        self.load_stations()
        self.load_data()
    
    def load_stations(self):
        try:
            if not os.path.exists(self.stations_json_path):
                print(f"⚠️ stations.json not found, will extract from CSV")
                self.stations = None
                return False
            
            with open(self.stations_json_path, 'r', encoding='utf-8') as f:
                data = json.load(f)
            
            if isinstance(data, dict) and 'stations' in data:
                self.stations = data['stations']
            elif isinstance(data, list):
                self.stations = data
            else:
                self.stations = None
                return False
            
            return True
        except Exception as e:
            print(f"❌ Error loading stations.json: {e}")
            self.stations = None
            return False
    
    def load_data(self):
        try:
            if not os.path.exists(self.csv_path):
                print(f"❌ CSV not found: {self.csv_path}")
                return False
            
            self.df = pd.read_csv(self.csv_path, header=None, on_bad_lines='skip')
            
            self.df.columns = [
                'timestamp', 'temp', 'humidity', 'precipitation', 'rain', 
                'wind_speed', 'wind_dir', 'pressure', 'boundary_layer', 'pm10', 
                'pm25', 'co', 'no2', 'so2', 'o3', 'location_id', 
                'lat', 'lon'
            ]
            
            self.df['timestamp'] = pd.to_datetime(self.df['timestamp'], format='mixed', errors='coerce')
            invalid_timestamps = self.df['timestamp'].isna().sum()
            if invalid_timestamps > 0:
                self.df = self.df.dropna(subset=['timestamp'])
            
            self.df['location_id'] = pd.to_numeric(self.df['location_id'], errors='coerce').astype('Int64')
            self.df = self.df.dropna(subset=['location_id'])
            
            numeric_cols = ['pm25', 'pm10', 'o3', 'no2', 'so2', 'co', 
                           'temp', 'humidity', 'pressure', 'wind_speed']
            for col in numeric_cols:
                if col in self.df.columns:
                    self.df[col] = pd.to_numeric(self.df[col], errors='coerce')
                    self.df.loc[self.df[col] < 0, col] = 0
            
            self.df = self.df.sort_values('timestamp')
            
            return True
        except Exception as e:
            print(f"❌ Error loading CSV: {e}")
            import traceback
            traceback.print_exc()
            return False
    
    def get_stations(self):
        if self.stations:
            filtered_stations = []
            for station in self.stations:
                filtered_stations.append({
                    'id': station['id'],
                    'name': station['name'],
                    'lat': station['lat'],
                    'lon': station['lon']
                })
            return filtered_stations
        
        if self.df is None:
            return []
        
        stations = self.df.groupby('location_id').agg({
            'lat': 'first',
            'lon': 'first'
        }).reset_index()
        
        stations_list = []
        for _, row in stations.iterrows():
            loc_id = int(row['location_id'])
            stations_list.append({
                'id': loc_id,
                'name': Config.STATION_NAMES.get(loc_id, f"Trạm {loc_id}"),
                'lat': float(row['lat']),
                'lon': float(row['lon'])
            })
        
        return sorted(stations_list, key=lambda x: x['id'])
    
    def get_latest_data(self, location_id=None):
        if self.df is None:
            return None
        
        try:
            if location_id and location_id != 'all':
                location_id_int = int(location_id)
                station_data = self.df[self.df['location_id'] == location_id_int]
                
                if station_data.empty:
                    return None
                
                latest = station_data.sort_values('timestamp', ascending=False).iloc[0]
            else:
                latest_time = self.df['timestamp'].max()
                latest_data = self.df[self.df['timestamp'] == latest_time]
                latest = latest_data.mean(numeric_only=True)
                latest['timestamp'] = latest_time
                latest['location_id'] = 'all'
            
            return self._format_current_data(latest)
        except Exception as e:
            print(f"❌ Error in get_latest_data: {e}")
            return None
    
    def get_historical_data(self, location_id=None, hours=24):
        if self.df is None:
            return []
        
        try:
            if location_id and location_id != 'all':
                location_id_int = int(location_id)
                station_data = self.df[self.df['location_id'] == location_id_int]
            else:
                station_data = self.df.copy()
            
            if station_data.empty:
                return []
            
            latest_time = station_data['timestamp'].max()
            start_time = latest_time - timedelta(hours=hours)
            history = station_data[station_data['timestamp'] >= start_time].copy()
            
            if location_id == 'all' or not location_id:
                history = history.groupby('timestamp').mean(numeric_only=True).reset_index()
            
            history = history.sort_values('timestamp')
            
            result = []
            for _, row in history.iterrows():
                pollutants = {
                    'pm25': row['pm25'],
                    'pm10': row['pm10'],
                    'o3': row['o3'],
                    'no2': row['no2'],
                    'so2': row['so2'],
                    'co': row['co']
                }
                
                aqi = AQICalculator.calculate_aqi(pollutants)
                
                formatted = Formatter.format_historical_data(row)
                formatted['aqi'] = aqi
                result.append(formatted)
            
            return result
        except Exception as e:
            print(f"❌ Error in get_historical_data: {e}")
            return []
    
    def _format_current_data(self, row):
        pollutants = {
            'pm25': row['pm25'] if pd.notna(row['pm25']) else 0,
            'pm10': row['pm10'] if pd.notna(row['pm10']) else 0,
            'o3': row['o3'] if pd.notna(row['o3']) else 0,
            'no2': row['no2'] if pd.notna(row['no2']) else 0,
            'so2': row['so2'] if pd.notna(row['so2']) else 0,
            'co': row['co'] if pd.notna(row['co']) else 0
        }
        
        aqi = AQICalculator.calculate_aqi(pollutants)
        level_info = AQICalculator.get_aqi_level(aqi)
        health_desc = AQICalculator.get_health_description(aqi)
        
        return Formatter.format_current_data(row, aqi, level_info, health_desc)
    
    def get_data_summary(self):
        if self.df is None:
            return {}
        
        try:
            avg_pollutants = {
                'pm25': self.df['pm25'].mean(),
                'pm10': self.df['pm10'].mean(),
                'o3': self.df['o3'].mean(),
                'no2': self.df['no2'].mean(),
                'so2': self.df['so2'].mean(),
                'co': self.df['co'].mean()
            }
            
            avg_aqi = AQICalculator.calculate_aqi(avg_pollutants)
            
            return {
                'total_records': len(self.df),
                'stations_count': self.df['location_id'].nunique(),
                'date_range': {
                    'start': Formatter.format_timestamp(self.df['timestamp'].min()),
                    'end': Formatter.format_timestamp(self.df['timestamp'].max())
                },
                'avg_aqi': avg_aqi,
                'avg_pm25': Formatter.format_pollutant_value(self.df['pm25'].mean()),
                'max_pm25': Formatter.format_pollutant_value(self.df['pm25'].max()),
                'min_pm25': Formatter.format_pollutant_value(self.df['pm25'].min())
            }
        except Exception as e:
            print(f"❌ Error in get_data_summary: {e}")
            return {}
    
    def get_latest_timestamp(self, location_id=None):
        """
        Lấy timestamp mới nhất từ CSV data
        
        Args:
            location_id: ID của station (optional)
            
        Returns:
            datetime object của timestamp mới nhất
        """
        if self.df is None:
            logger.warning("⚠️ No data loaded, using current time")
            return datetime.now()
        
        try:
            if location_id and location_id != 'all':
                # Lấy data của station cụ thể
                location_id_int = int(location_id)
                station_data = self.df[self.df['location_id'] == location_id_int]
                
                if not station_data.empty:
                    latest = station_data['timestamp'].max()
                    logger.debug(f"Latest timestamp for location {location_id}: {latest}")
                else:
                    # Fallback về toàn bộ data
                    logger.debug(f"No data for location {location_id}, using all data")
                    latest = self.df['timestamp'].max()
            else:
                # Lấy timestamp mới nhất toàn bộ data
                latest = self.df['timestamp'].max()
                logger.debug(f"Latest timestamp (all): {latest}")
            
            # Convert sang datetime nếu cần
            if isinstance(latest, str):
                latest = datetime.fromisoformat(latest)
            elif pd.isna(latest):
                logger.warning("⚠️ Latest timestamp is NaT, using current time")
                return datetime.now()
            
            return latest
            
        except Exception as e:
            logger.error(f"Error getting latest timestamp: {e}")
            # Fallback về thời gian hiện tại
            return datetime.now()