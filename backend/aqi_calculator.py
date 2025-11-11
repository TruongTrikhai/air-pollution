import pandas as pd
from config import Config

class AQICalculator:
    
    @staticmethod
    def calculate_aqi(pollutants: dict) -> int:
        sub_indices = []
        
        pm25 = pollutants.get('pm25', 0)
        pm10 = pollutants.get('pm10', 0)
        o3 = pollutants.get('o3', 0)
        no2 = pollutants.get('no2', 0)
        so2 = pollutants.get('so2', 0)
        co = pollutants.get('co', 0)
        
        if pm25 > 0:
            sub_indices.append(AQICalculator._calculate_pm25_subindex(pm25))
        
        if pm10 > 0:
            sub_indices.append(AQICalculator._calculate_pm10_subindex(pm10))
        
        if o3 > 0:
            sub_indices.append(AQICalculator._calculate_o3_subindex(o3))
        
        if no2 > 0:
            sub_indices.append(AQICalculator._calculate_no2_subindex(no2))
        
        if so2 > 0:
            sub_indices.append(AQICalculator._calculate_so2_subindex(so2))
        
        if co > 0:
            co_mg = co / 1000.0
            sub_indices.append(AQICalculator._calculate_co_subindex(co_mg))
        
        if not sub_indices:
            return 0
        
        return int(round(max(sub_indices)))
    
    @staticmethod
    def _calculate_pm25_subindex(pm25: float) -> float:
        breakpoints = [
            (0, 15.5, 0, 50),
            (15.5, 35.5, 51, 100),
            (35.5, 55.5, 101, 150),
            (55.5, 150.5, 151, 200),
            (150.5, 250.5, 201, 300),
            (250.5, 500, 301, 500)
        ]
        return AQICalculator._calculate_index(pm25, breakpoints)
    
    @staticmethod
    def _calculate_pm10_subindex(pm10: float) -> float:
        breakpoints = [
            (0, 50, 0, 50),
            (50, 100, 51, 100),
            (100, 150, 101, 150),
            (150, 250, 151, 200),
            (250, 350, 201, 300),
            (350, 500, 301, 500)
        ]
        return AQICalculator._calculate_index(pm10, breakpoints)
    
    @staticmethod
    def _calculate_o3_subindex(o3: float) -> float:
        breakpoints = [
            (0, 100, 0, 50),
            (100, 160, 51, 100),
            (160, 215, 101, 150),
            (215, 265, 151, 200),
            (265, 800, 201, 300),
            (800, 1000, 301, 500)
        ]
        return AQICalculator._calculate_index(o3, breakpoints)
    
    @staticmethod
    def _calculate_no2_subindex(no2: float) -> float:
        breakpoints = [
            (0, 100, 0, 50),
            (100, 200, 51, 100),
            (200, 700, 101, 150),
            (700, 1200, 151, 200),
            (1200, 2340, 201, 300),
            (2340, 3000, 301, 500)
        ]
        return AQICalculator._calculate_index(no2, breakpoints)
    
    @staticmethod
    def _calculate_so2_subindex(so2: float) -> float:
        breakpoints = [
            (0, 125, 0, 50),
            (125, 350, 51, 100),
            (350, 550, 101, 150),
            (550, 1100, 151, 200),
            (1100, 1600, 201, 300),
            (1600, 2000, 301, 500)
        ]
        return AQICalculator._calculate_index(so2, breakpoints)
    
    @staticmethod
    def _calculate_co_subindex(co_mg: float) -> float:
        breakpoints = [
            (0, 5, 0, 50),
            (5, 10, 51, 100),
            (10, 15, 101, 150),
            (15, 30, 151, 200),
            (30, 40, 201, 300),
            (40, 50, 301, 500)
        ]
        return AQICalculator._calculate_index(co_mg, breakpoints)
    
    @staticmethod
    def _calculate_index(concentration: float, breakpoints: list) -> float:
        if concentration < 0:
            return 0
        
        for bp_lo, bp_hi, index_lo, index_hi in breakpoints:
            if bp_lo <= concentration <= bp_hi:
                index = ((index_hi - index_lo) / (bp_hi - bp_lo)) * (concentration - bp_lo) + index_lo
                return index
        
        return 500
    
    @staticmethod
    def get_aqi_level(aqi: int) -> dict:
        for level_key, level_info in Config.AQI_THRESHOLDS.items():
            if level_info['min'] <= aqi <= level_info['max']:
                return level_info
        return Config.AQI_THRESHOLDS['hazardous']
    
    @staticmethod
    def get_health_description(aqi: int) -> str:
        descriptions = {
            50: "Chất lượng không khí tốt, an toàn cho sức khỏe",
            100: "Chất lượng không khí chấp nhận được",
            150: "Nhóm nhạy cảm nên hạn chế hoạt động ngoài trời",
            200: "Mọi người nên hạn chế ra ngoài",
            300: "Cảnh báo sức khỏe nghiêm trọng",
            500: "Tình trạng khẩn cấp, nguy hiểm cao"
        }
        for threshold, desc in descriptions.items():
            if aqi <= threshold:
                return desc
        return descriptions[500]