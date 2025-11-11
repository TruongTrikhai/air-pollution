"""
ForecastModel
"""
import numpy as np
from datetime import datetime, timedelta
from typing import List, Dict, Optional
import logging

from config import Config
from aqi_calculator import AQICalculator
from utils import Formatter
from model_api_client import ModelAPIClient

logger = logging.getLogger(__name__)

class ForecastModel:
    """
    ForecastModel gọi Model API thật để lấy predictions
    """
    
    def __init__(self, data_handler):
        self.data_handler = data_handler
        
        # Khởi tạo Model API Client
        self.model_client = ModelAPIClient(
            api_url=Config.MODEL_API_URL,
            timeout=Config.MODEL_API_TIMEOUT
        )
        
        # Check kết nối
        logger.info("="*60)
        logger.info("🚀 ForecastModel - Using REAL MODEL API")
        logger.info("="*60)
        
        if self.model_client.health_check():
            logger.info("✅ Model API is ready")
        else:
            logger.warning("⚠️ Model API is not available")
            logger.warning("   Predictions may fail until API is online")
    
    def predict(self, location_id: Optional[int] = None, hours: int = 8) -> List[Dict]:
        """
        Lấy predictions từ Model API
        
        Args:
            location_id: ID của location (int hoặc None)
            hours: Số giờ forecast (default: 8)
            
        Returns:
            List of prediction dicts
        """
        try:
            logger.info(f"\n{'='*60}")
            logger.info(f"📊 FORECAST REQUEST")
            logger.info(f"   Location ID: {location_id}")
            logger.info(f"   Hours: {hours}")
            logger.info(f"{'='*60}")
            
            # Convert location_id to string (API expects string)
            location_id_str = str(location_id) if location_id is not None else None
            
            # Gọi Model API
            result = self.model_client.predict(
                location_id=location_id_str,
                forecast_hours=hours
            )
            
            # Kiểm tra kết quả
            if not result['success']:
                logger.error(f"❌ Model API failed: {result['message']}")
                return []
            
            # Lấy predictions
            predictions_dict = result['predictions']
            
            # Extract cho location cụ thể
            if location_id_str and location_id_str in predictions_dict:
                raw_predictions = predictions_dict[location_id_str]
                
                # DEBUG: In ra type và sample
                logger.info(f"✅ Got predictions for location {location_id_str}")
                logger.info(f"   Type: {type(raw_predictions)}")
                logger.info(f"   Sample: {raw_predictions[:2] if isinstance(raw_predictions, list) else raw_predictions}")
                
            elif predictions_dict:
                # Lấy location đầu tiên
                first_location = list(predictions_dict.keys())[0]
                raw_predictions = predictions_dict[first_location]
                
                # DEBUG: In ra type và sample
                logger.info(f"✅ Got predictions for location {first_location}")
                logger.info(f"   Type: {type(raw_predictions)}")
                logger.info(f"   Sample: {raw_predictions[:2] if isinstance(raw_predictions, list) else raw_predictions}")
                
            else:
                logger.warning("⚠️ No predictions in API response")
                return []
            
            # Format predictions về chuẩn của app
            formatted_predictions = self._format_predictions(raw_predictions, hours, location_id)
            
            logger.info(f"✅ Formatted {len(formatted_predictions)} predictions")
            logger.info(f"{'='*60}\n")
            
            return formatted_predictions
            
        except Exception as e:
            logger.error(f"❌ Forecast error: {e}", exc_info=True)
            return []
    
    def _format_predictions(self, raw_predictions, hours: int, location_id: Optional[int] = None) -> List[Dict]:
        """
        Format predictions từ Model API về format chuẩn của app
        
        Args:
            raw_predictions: Predictions từ API (có thể là list hoặc dict)
            hours: Số giờ cần lấy
            
        Returns:
            List formatted predictions
        """
        formatted = []
        
        # Kiểm tra raw_predictions
        if raw_predictions is None:
            logger.error("❌ raw_predictions is None")
            return []
        
        # Xử lý nếu là dict thay vì list
        predictions_list = []
        
        if isinstance(raw_predictions, list):
            predictions_list = raw_predictions
            logger.info(f"   Processing list with {len(predictions_list)} items")
        
        elif isinstance(raw_predictions, dict):
            logger.info(f"   Converting dict to list...")
            
            # Kiểm tra nếu keys là "T+1", "T+2", etc.
            if any(key.startswith('T+') for key in raw_predictions.keys()):
                # Sort by T+1, T+2, T+3...
                sorted_keys = sorted(raw_predictions.keys(), key=lambda x: int(x.replace('T+', '')))
                predictions_list = [raw_predictions[key] for key in sorted_keys]
                logger.info(f"   Extracted from T+N format")
            
            # Thử extract từ các key thường gặp
            elif 'predictions' in raw_predictions:
                predictions_list = raw_predictions['predictions']
            elif 'data' in raw_predictions:
                predictions_list = raw_predictions['data']
            elif 'forecast' in raw_predictions:
                predictions_list = raw_predictions['forecast']
            else:
                # Convert dict values thành list
                predictions_list = list(raw_predictions.values())
            
            logger.info(f"   Converted to list with {len(predictions_list)} items")
        
        else:
            logger.error(f"❌ Unexpected type: {type(raw_predictions)}")
            return []
        
        # Giới hạn số lượng predictions
        predictions_list = predictions_list[:hours]
        
        # Get base time từ CSV thay vì datetime.now()
        try:
            # Lấy timestamp mới nhất từ CSV
            latest_csv_time = self.data_handler.get_latest_timestamp(location_id)
            logger.info(f"   📅 Base time from CSV: {latest_csv_time}")
            base_time = latest_csv_time
        except Exception as e:
            logger.warning(f"   ⚠️ Cannot get CSV timestamp, using current time: {e}")
            base_time = datetime.now()
        
        # Format từng prediction
        for i, pred in enumerate(predictions_list):
            try:
                # Kiểm tra pred có phải dict không
                if not isinstance(pred, dict):
                    logger.warning(f"⚠️ Prediction {i} is not dict, skipping")
                    continue
                
                # Parse timestamp
                timestamp = pred.get('timestamp')
                if timestamp is None:
                    # Dùng base_time từ CSV + i+1 giờ
                    timestamp = base_time + timedelta(hours=i+1)
                    if i == 0: #Log chỉ prediction đầu tiên
                        logger.debug(f"   Generated timestamps from CSV base: {base_time} + {i+1}h = {timestamp}")
                elif isinstance(timestamp, str):
                    try:
                        timestamp = datetime.fromisoformat(timestamp.replace('Z', '+00:00'))
                    except:
                        timestamp = base_time + timedelta(hours=i+1)
                        if i == 0:
                            logger.debug(f"   Failed to parse timestamp, using CSV base + offset")
                # Extract pollutant values - HỖ TRỢ NHIỀU FORMAT
                forecast_values = {}
                
                # PM2.5 - thử tất cả tên field có thể
                forecast_values['pm25'] = float(
                    pred.get('pm25') or 
                    pred.get('PM2.5') or 
                    pred.get('PM25') or 
                    pred.get('pm2_5') or
                    pred.get('pm2_5_cams') or
                    0
                )
                
                # PM10
                forecast_values['pm10'] = float(
                    pred.get('pm10') or 
                    pred.get('PM10') or 
                    pred.get('pm10_cams') or
                    0
                )
                
                # O3 (Ozone)
                forecast_values['o3'] = float(
                    pred.get('o3') or 
                    pred.get('O3') or 
                    pred.get('ozone') or
                    pred.get('ozone_cams') or
                    0
                )
                
                # NO2 (Nitrogen Dioxide)
                forecast_values['no2'] = float(
                    pred.get('no2') or 
                    pred.get('NO2') or 
                    pred.get('nitrogen_dioxide') or
                    pred.get('nitrogen_dioxide_cams') or
                    0
                )
                
                # SO2 (Sulphur Dioxide)
                forecast_values['so2'] = float(
                    pred.get('so2') or 
                    pred.get('SO2') or 
                    pred.get('sulphur_dioxide') or
                    pred.get('sulphur_dioxide_cams') or
                    0
                )
                
                # CO (Carbon Monoxide)
                forecast_values['co'] = float(
                    pred.get('co') or 
                    pred.get('CO') or 
                    pred.get('carbon_monoxide') or
                    pred.get('carbon_monoxide_cams') or
                    0
                )
                
                # AQI - nếu API không trả về thì tính
                aqi = pred.get('aqi') or pred.get('AQI')
                if aqi is None:
                    aqi = AQICalculator.calculate_aqi(forecast_values)
                else:
                    aqi = int(float(aqi))
                
                # Format theo chuẩn app
                formatted_point = Formatter.format_forecast_data(
                    timestamp, 
                    aqi, 
                    forecast_values
                )
                
                formatted.append(formatted_point)
                
            except Exception as e:
                logger.error(f"⚠️ Error formatting prediction {i}: {e}")
                logger.debug(f"   Raw prediction: {pred}")
                continue
        
        logger.info(f"   Successfully formatted {len(formatted)}/{len(predictions_list)} predictions")
        
        return formatted
    
    def get_forecast_summary(self, forecast_data: List[Dict]) -> Dict:
        """
        Tạo summary từ forecast data
        
        Args:
            forecast_data: List predictions đã format
            
        Returns:
            Dict chứa summary statistics
        """
        if not forecast_data:
            return {}
        
        try:
            aqi_values = [f['aqi'] for f in forecast_data]
            pm25_values = [f['pm25'] for f in forecast_data]
            
            return {
                'avg_aqi': round(np.mean(aqi_values), 1),
                'max_aqi': int(max(aqi_values)),
                'min_aqi': int(min(aqi_values)),
                'avg_pm25': round(np.mean(pm25_values), 1),
                'trend': 'increasing' if aqi_values[-1] > aqi_values[0] else 'decreasing',
                'alert_hours': sum(1 for aqi in aqi_values if aqi > Config.ALERT_THRESHOLD),
                'total_hours': len(forecast_data)
            }
        except Exception as e:
            logger.error(f"Error creating summary: {e}")
            return {}