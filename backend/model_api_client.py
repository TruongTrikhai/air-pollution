"""
Client để gọi Model API
"""
import requests
import time
from typing import Dict, List, Optional
import logging

logger = logging.getLogger(__name__)

class ModelAPIClient:
    """
    Client để gọi Model API và lấy predictions
    """
    
    def __init__(
        self, 
        api_url: str = "http://localhost:8000",
        timeout: int = 60,
        max_retries: int = 3,
        retry_delay: int = 2
    ):
        """
        Initialize Model API Client
        
        Args:
            api_url: URL của Model API
            timeout: Timeout cho mỗi request (seconds)
            max_retries: Số lần retry nếu failed
            retry_delay: Delay giữa các lần retry (seconds)
        """
        self.api_url = api_url.rstrip('/')
        self.timeout = timeout
        self.max_retries = max_retries
        self.retry_delay = retry_delay
        
        logger.info(f"📡 ModelAPIClient initialized")
        logger.info(f"   URL: {self.api_url}")
        logger.info(f"   Timeout: {self.timeout}s")
        logger.info(f"   Max Retries: {self.max_retries}")
    
    def predict(
        self, 
        location_id: Optional[str] = None, 
        forecast_hours: int = 8
    ) -> Dict:
        """
        Gọi Model API để lấy predictions
        
        Args:
            location_id: ID của station (string hoặc None cho tất cả)
            forecast_hours: Số giờ cần forecast
            
        Returns:
            {
                'success': bool,
                'predictions': dict,
                'message': str,
                'status': str
            }
        """
        endpoint = f"{self.api_url}/predict"
        
        # Prepare payload
        payload = {}
        if location_id is not None:
            payload['location_id'] = str(location_id)
        if forecast_hours:
            payload['forecast_hours'] = forecast_hours
        
        logger.info(f"📤 Calling Model API: POST {endpoint}")
        logger.debug(f"   Payload: {payload}")
        
        # Retry logic
        for attempt in range(1, self.max_retries + 1):
            try:
                response = requests.post(
                    endpoint,
                    json=payload,
                    timeout=self.timeout,
                    headers={'Content-Type': 'application/json'}
                )
                
                logger.info(f"   Response Status: {response.status_code}")
                
                # Check status code
                if response.status_code != 200:
                    logger.error(f"   API Error: {response.text}")
                    
                    if attempt < self.max_retries:
                        logger.warning(f"   Retrying in {self.retry_delay}s... (Attempt {attempt}/{self.max_retries})")
                        time.sleep(self.retry_delay)
                        continue
                    
                    return {
                        'success': False,
                        'predictions': {},
                        'message': f"API returned status {response.status_code}",
                        'status': 'error'
                    }
                
                # Parse response
                result = response.json()
                
                status = result.get('status', 'unknown')
                message = result.get('message', 'No message')
                predictions = result.get('predictions', {})
                
                logger.info(f"✅ API Success:")
                logger.info(f"   Status: {status}")
                logger.info(f"   Message: {message}")
                logger.info(f"   Locations: {list(predictions.keys())[:5]}")
                
                return {
                    'success': True,
                    'predictions': predictions,
                    'message': message,
                    'status': status
                }
                
            except requests.exceptions.Timeout:
                logger.error(f"⏱️ API Timeout after {self.timeout}s")
                
                if attempt < self.max_retries:
                    logger.warning(f"   Retrying... (Attempt {attempt}/{self.max_retries})")
                    time.sleep(self.retry_delay)
                    continue
                
                return {
                    'success': False,
                    'predictions': {},
                    'message': f'API timeout after {self.timeout}s',
                    'status': 'timeout'
                }
                
            except requests.exceptions.ConnectionError:
                logger.error(f"🔌 Cannot connect to Model API at {self.api_url}")
                
                if attempt < self.max_retries:
                    logger.warning(f"   Retrying... (Attempt {attempt}/{self.max_retries})")
                    time.sleep(self.retry_delay)
                    continue
                
                return {
                    'success': False,
                    'predictions': {},
                    'message': f'Cannot connect to Model API at {self.api_url}',
                    'status': 'connection_error'
                }
                
            except Exception as e:
                logger.error(f"❌ Unexpected error: {e}", exc_info=True)
                
                if attempt < self.max_retries:
                    logger.warning(f"   Retrying... (Attempt {attempt}/{self.max_retries})")
                    time.sleep(self.retry_delay)
                    continue
                
                return {
                    'success': False,
                    'predictions': {},
                    'message': f'Error: {str(e)}',
                    'status': 'error'
                }
        
        # All retries exhausted
        return {
            'success': False,
            'predictions': {},
            'message': f'Failed after {self.max_retries} attempts',
            'status': 'max_retries_exceeded'
        }
    
    def health_check(self) -> bool:
        """Kiểm tra Model API có hoạt động không"""
        try:
            # Thử GET / trước
            response = requests.get(f"{self.api_url}/", timeout=5)
        
            # Accept both 200 and 404 (404 nghĩa là server đang chạy)
            if response.status_code in [200, 404]:
                logger.info(f"✅ Model API Health Check: Server is running")
                return True
        
            logger.warning(f"⚠️ Model API Health Check: Status {response.status_code}")
            return False
        
        except requests.exceptions.ConnectionError:
            logger.error(f"❌ Model API Health Check: Cannot connect to {self.api_url}")
            return False
        except Exception as e:
            logger.warning(f"⚠️ Model API Health Check: {e}")
            return False
    
    def get_api_info(self) -> Dict:
        """
        Lấy thông tin về Model API
        
        Returns:
            Dict chứa info hoặc empty dict nếu failed
        """
        try:
            response = requests.get(f"{self.api_url}/", timeout=5)
            if response.status_code == 200:
                return response.json()
            return {}
        except:
            return {}