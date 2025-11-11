# 📘 README.md - HOÀN CHỈNH

**File: `README.md`** (trong folder gốc project)

```markdown
# 🌍 Air Quality Monitoring & Forecasting System - Hanoi

Hệ thống giám sát và dự báo chất lượng không khí cho 31 trạm đo tại Hà Nội, sử dụng Machine Learning để dự đoán 8 giờ tới.

[![Python](https://img.shields.io/badge/Python-3.8+-blue.svg)](https://www.python.org/)
[![Flask](https://img.shields.io/badge/Flask-2.3+-green.svg)](https://flask.palletsprojects.com/)
[![License](https://img.shields.io/badge/License-MIT-yellow.svg)](LICENSE)

---

## 📑 Mục lục

- [Giới thiệu](#-giới-thiệu)
- [Tính năng](#-tính-năng)
- [Kiến trúc hệ thống](#-kiến-trúc-hệ-thống)
- [Yêu cầu hệ thống](#-yêu-cầu-hệ-thống)
- [Cài đặt](#-cài-đặt)
- [Cấu hình](#-cấu-hình)
- [Chạy ứng dụng](#-chạy-ứng-dụng)
- [API Documentation](#-api-documentation)
- [Testing](#-testing)
- [Cấu trúc project](#-cấu-trúc-project)
- [Troubleshooting](#-troubleshooting)
- [Development](#-development)
- [Deployment](#-deployment)
- [Contributors](#-contributors)

---

## 🎯 Giới thiệu

Hệ thống giám sát và dự báo chất lượng không khí cho Hà Nội, tích hợp:

- **31 trạm đo** khắp Hà Nội
- **16,308+ bản ghi** dữ liệu lịch sử
- **Machine Learning Model** để dự báo 8 giờ tới
- **Real-time visualization** với maps và charts
- **AQI calculation** theo chuẩn US EPA

## ✨ Tính năng

### 🌡️ Giám sát Real-time

- Hiển thị AQI và các chất ô nhiễm (PM2.5, PM10, O3, NO2, SO2, CO)
- 31 trạm đo khắp Hà Nội
- Cập nhật dữ liệu theo thời gian thực
- Mã màu theo mức độ ô nhiễm (AQI scale)

### 📊 Dự báo (Forecasting)

- **Machine Learning Model** dự đoán 8 giờ tới
- Độ chính xác cao với dữ liệu 24h gần nhất
- Hiển thị trend (tăng/giảm)
- Cảnh báo khi AQI > 150 (Unhealthy)

### 🗺️ Visualization

- **Interactive Map** với marker cho mỗi trạm
- **Line charts** cho historical data
- **Bar charts** cho forecast comparison
- **Summary statistics** (avg, min, max, trend)

### 📈 Analytics

- Phân tích xu hướng theo giờ/ngày
- So sánh giữa các trạm
- Export data (JSON/CSV)
- Historical data review

---

## 🏗️ Kiến trúc hệ thống

```
┌─────────────────────────────────────────────────────────────┐
│                    AIR QUALITY SYSTEM                       │
└─────────────────────────────────────────────────────────────┘

┌─────────────┐
│   CSV File  │  16,308 records, 31 stations
│   (Data)    │  Historical air quality data
└──────┬──────┘
       │
       │ Read 24h latest
       ▼
┌─────────────────────────────────────────────────────────────┐
│  MODEL API (Port 8000)                                      │
│  ┌───────────────────────────────────────────────────────┐  │
│  │  • FastAPI Application                                │  │
│  │  • Load trained ML model (artifacts)                  │  │
│  │  • Process 24h historical data                        │  │
│  │  • Generate 8h forecast                               │  │
│  │  • Return predictions for all pollutants              │  │
│  └───────────────────────────────────────────────────────┘  │
└──────┬──────────────────────────────────────────────────────┘
       │
       │ POST /predict
       │ {location_id, forecast_hours}
       │
       ▼ Response: predictions dict
┌─────────────────────────────────────────────────────────────┐
│  BACKEND API (Port 5000)                                    │
│  ┌───────────────────────────────────────────────────────┐  │
│  │  • Flask Application                                  │  │
│  │  • Model API Client                                   │  │
│  │  • AQI Calculator                                     │  │
│  │  • Data Formatter                                     │  │
│  │  • REST API Endpoints                                 │  │
│  └───────────────────────────────────────────────────────┘  │
└──────┬──────────────────────────────────────────────────────┘
       │
       │ GET /api/forecast
       │ GET /api/current
       │
       ▼ JSON Response
┌─────────────────────────────────────────────────────────────┐
│  FRONTEND (Web Browser)                                     │
│  ┌───────────────────────────────────────────────────────┐  │
│  │  • Interactive Map (Leaflet/Google Maps)              │  │
│  │  • Charts (Chart.js/D3.js)                            │  │
│  │  • Responsive Design                                  │  │
│  └───────────────────────────────────────────────────────┘  │
└─────────────────────────────────────────────────────────────┘
```

### 🔄 Data Flow

```
1. CSV (16,308 records)
   ↓
2. Model API reads latest 24h
   ↓
3. ML Model processes data
   ↓
4. Generates 8h predictions
   ↓
5. Backend receives predictions
   ↓
6. Calculate AQI for each hour
   ↓
7. Format and add metadata
   ↓
8. Send to Frontend
   ↓
9. Visualize on map & charts
```

---

## 💻 Yêu cầu hệ thống

### Phần cứng tối thiểu

- **CPU:** 2 cores trở lên
- **RAM:** 4GB trở lên (8GB recommended)
- **Disk:** 2GB free space
- **Network:** Internet connection (for initial setup)

### Phần mềm

- **OS:** Windows 10/11, macOS 10.14+, hoặc Linux (Ubuntu 18.04+)
- **Python:** 3.8 hoặc mới hơn
- **pip:** Latest version
- **Git:** (optional, để clone project)

### Trình duyệt được hỗ trợ

- Google Chrome 90+
- Mozilla Firefox 88+
- Microsoft Edge 90+
- Safari 14+

---

## 📥 Cài đặt

### Bước 1: Clone hoặc Download Project

#### Option A: Clone với Git

```bash
git clone https://github.com/vinhlop52st-prog/Air.git
cd air-quality-hanoi
```

#### Option B: Download ZIP

1. Download project từ GitHub
2. Giải nén vào folder `C:\Users\Admin\Desktop\DO AN\project`

### Bước 2: Tạo Virtual Environment

#### Windows (PowerShell)

```powershell
# Di chuyển vào folder project
cd "C:\Users\Admin\Desktop\DO AN\project"

# Tạo virtual environment
python -m venv .venv

# Activate
.\.venv\Scripts\Activate

# Verify
python --version
```

#### macOS/Linux

```bash
# Tạo virtual environment
python3 -m venv .venv

# Activate
source .venv/bin/activate

# Verify
python --version
```

### Bước 3: Cài đặt Dependencies

#### Backend dependencies

```bash
# Đảm bảo đang ở folder gốc và venv đã activate
pip install --upgrade pip

# Install từ requirements.txt
pip install -r requirements.txt
```

**File `requirements.txt`:**

```txt
# Web Framework
Flask==2.3.0
flask-cors==4.0.0

# Data Processing
numpy==1.24.0
pandas==2.0.0

# HTTP Client
requests==2.31.0

# Environment Variables
python-dotenv==1.0.0

# Caching (optional)
flask-caching==2.0.0

# JSON handling
jsonschema==4.17.3
```

#### Model API dependencies

```bash
# Di chuyển vào folder api
cd C:\Users\Admin\Desktop\api

# Install dependencies
pip install -r requirements.txt
```

**File `C:\Users\Admin\Desktop\api\requirements.txt`:**

```txt
fastapi==0.104.0
uvicorn[standard]==0.24.0
pydantic==2.4.0
scikit-learn==1.2.2
torch>=2.0.0
pandas==2.0.0
numpy==1.24.0
```

### Bước 4: Chuẩn bị Data

Đảm bảo có file CSV:

```
project/
└── data/
    └── hanoi_realtime_data_updated.csv
```

**Format CSV:**

```csv
timestamp,location_id,pm25,pm10,o3,no2,so2,co
2025-11-06 00:00:00,2539,25.5,45.2,30.1,20.3,5.2,500.0
2025-11-06 01:00:00,2539,26.3,46.1,29.8,21.1,5.3,510.5
...
```

### Bước 5: Tạo file `.env`

**File: `project/.env`**

```bash
# ============================================================
# Flask Configuration
# ============================================================
FLASK_ENV=development
FLASK_DEBUG=True
SECRET_KEY=your-secret-key-change-in-production

# ============================================================
# Model API Configuration
# ============================================================
# URL của Model API
MODEL_API_URL=http://localhost:8000

# Timeout khi gọi API (seconds)
MODEL_API_TIMEOUT=60

# Số lần retry nếu failed
MODEL_API_MAX_RETRIES=3

# Delay giữa các lần retry (seconds)
MODEL_API_RETRY_DELAY=2

# ============================================================
# Data Paths
# ============================================================
CSV_FILE_PATH=./data/hanoi_realtime_data_updated.csv
STATIONS_JSON_PATH=./data/stations.json

# ============================================================
# Forecast Settings
# ============================================================
FORECAST_HOURS=8
HISTORY_HOURS=24
ALERT_THRESHOLD=150

# ============================================================
# Logging
# ============================================================
LOG_LEVEL=INFO
LOG_API_REQUESTS=true
```

---

## ⚙️ Cấu hình

### Backend Configuration

**File: `backend/config.py`**

```python
import os
from dotenv import load_dotenv

load_dotenv()

class Config:
    # Model API
    MODEL_API_URL = os.getenv('MODEL_API_URL', 'http://localhost:8000')
    MODEL_API_TIMEOUT = int(os.getenv('MODEL_API_TIMEOUT', '60'))
    
    # Forecast
    FORECAST_HOURS = int(os.getenv('FORECAST_HOURS', '8'))
    ALERT_THRESHOLD = int(os.getenv('ALERT_THRESHOLD', '150'))
    
    # Data paths
    CSV_FILE_PATH = os.getenv('CSV_FILE_PATH', './data/hanoi_realtime_data_updated.csv')
```

### Model API Configuration

**File: `C:\Users\Admin\Desktop\api\config.py`** (nếu có)

Điều chỉnh port, model paths, etc.

### Stations Configuration

**File: `backend/config.py`** - phần `STATION_NAMES`

```python
STATION_NAMES = {
    2539: "US Diplomatic Post: Hanoi",
    7441: "Hanoi",
    1285357: "SPARTAN - Vietnam Acad. Sci.",
    # ... 28 stations khác
}
```

---

## 🚀 Chạy ứng dụng

### Chạy toàn bộ hệ thống (Development)

Cần **3 terminals** chạy song song:

#### Terminal 1: Model API

```powershell
# Activate venv (nếu chưa)
cd C:\Users\Admin\Desktop\api
.\.venv\Scripts\Activate  # Windows
# source .venv/bin/activate  # macOS/Linux

# Chạy Model API
python main.py
```

**Đợi thấy:**

```
🎉 Server sẵn sàng nhận request!
INFO:     Uvicorn running on http://0.0.0.0:8000
INFO:     Application startup complete.
```

#### Terminal 2: Backend API

```powershell
# Activate venv
cd "C:\Users\Admin\Desktop\DO AN\project"
.\.venv\Scripts\Activate

# Chạy Backend
python backend/app.py
```

**Đợi thấy:**

```
============================================================
🚀 AIR QUALITY MONITORING - HANOI
============================================================
✅ Loaded 11,067 records from 31 stations
✅ Model API is ready

🌍 Server: http://127.0.0.1:5000
📡 API: http://127.0.0.1:5000/api
============================================================
```

#### Terminal 3: Frontend (tự động với Flask)

Frontend được serve bởi Flask Backend, không cần terminal riêng.

### Mở trình duyệt

```
http://localhost:5000
```

hoặc

```
http://127.0.0.1:5000
```

---

## 📡 API Documentation

### Base URLs

- **Backend API:** `http://localhost:5000/api`
- **Model API:** `http://localhost:8000`

### Backend Endpoints

#### 1. Get Current Air Quality

```http
GET /api/current?location_id={location_id}
```

**Parameters:**
- `location_id` (optional): ID của trạm (VD: 2539)

**Response:**

```json
{
  "success": true,
  "data": {
    "location_id": "2539",
    "station_name": "US Diplomatic Post: Hanoi",
    "timestamp": "2025-11-06T22:00:00",
    "aqi": 95,
    "pm25": 30.5,
    "pm10": 45.2,
    "o3": 35.3,
    "no2": 19.5,
    "so2": 21.2,
    "co": 727.2,
    "category": "Moderate",
    "color": "#ffff00"
  }
}
```

#### 2. Get Forecast

```http
GET /api/forecast?location_id={location_id}&hours={hours}
```

**Parameters:**
- `location_id` (optional): ID của trạm
- `hours` (optional, default=8): Số giờ dự báo (1-24)

**Response:**

```json
{
  "predictions": [
    {
      "timestamp": "2025-11-06T23:00:00",
      "aqi": 89,
      "pm25": 31.0,
      "pm10": 29.8,
      "o3": 35.3,
      "no2": 19.5,
      "so2": 21.2,
      "co": 727.2,
      "category": "Moderate",
      "hour": "23:00",
      "time_display": "23:00",
      "date_display": "06/11/2025"
    },
    // ... 7 more hours
  ],
  "summary": {
    "avg_aqi": 107.8,
    "max_aqi": 120,
    "min_aqi": 89,
    "avg_pm25": 38.4,
    "trend": "increasing",
    "alert_hours": 0,
    "total_hours": 8
  }
}
```

#### 3. Get All Stations

```http
GET /api/stations
```

**Response:**

```json
{
  "success": true,
  "total": 31,
  "stations": [
    {
      "id": "2539",
      "name": "US Diplomatic Post: Hanoi",
      "lat": 21.0278,
      "lon": 105.8342
    },
    // ... 30 more stations
  ]
}
```

#### 4. Health Check

```http
GET /api/health
```

**Response:**

```json
{
  "status": "healthy",
  "timestamp": "2025-11-06T22:30:00",
  "model_api": "connected",
  "data_loaded": true
}
```

### Model API Endpoints

#### 1. Predict

```http
POST /predict
Content-Type: application/json

{
  "location_id": "2539",
  "forecast_hours": 8
}
```

**Response:**

```json
{
  "status": "success",
  "message": "Dự đoán hoàn tất...",
  "predictions": {
    "2539": {
      "T+1": {
        "pm2_5_cams": 30.98,
        "pm10_cams": 29.79,
        "ozone_cams": 35.33,
        "nitrogen_dioxide_cams": 19.49,
        "sulphur_dioxide_cams": 21.20,
        "carbon_monoxide_cams": 727.24
      },
      // ... T+2 to T+8
    }
  }
}
```

---

## 🧪 Testing

### Quick Test - Full Flow

```bash
# Chạy từ folder gốc project
python backend/test_full_flow.py
```

**Kết quả mong đợi:**

```
======================================================================
                    🧪 FULL FLOW TEST
======================================================================

[1/5] 📂 Checking CSV file...
   ✅ CSV file exists
   ✅ Data rows: 11,067

[2/5] 🤖 Checking Model API...
   ✅ Model API is running

[3/5] 🖥️  Checking Backend API...
   ✅ Backend API is running

[4/5] 🔄 Testing FULL FLOW...
   ✅ Request successful
   ✅ Data looks valid

[5/5] 🌐 Checking Frontend...
   ✅ Frontend is accessible

======================================================================
📊 TEST SUMMARY
======================================================================
✅ PASSED  CSV File
✅ PASSED  Model API
✅ PASSED  Backend API
✅ PASSED  Full Flow (Forecast)
✅ PASSED  Frontend
----------------------------------------------------------------------
Total: 5/5 tests passed
======================================================================

🎉 ALL TESTS PASSED!
```

### Test Individual Components

#### Test Model API

```bash
curl -X POST http://localhost:8000/predict \
  -H "Content-Type: application/json" \
  -d '{"location_id":"2539","forecast_hours":8}'
```

#### Test Backend API

```bash
curl http://localhost:5000/api/forecast?location_id=2539
```

#### Test với Python

```python
import requests

# Test forecast
response = requests.get('http://localhost:5000/api/forecast?location_id=2539')
data = response.json()

print(f"Got {len(data['predictions'])} predictions")
print(f"Average AQI: {data['summary']['avg_aqi']}")
```

### Validate Data Quality

```bash
python validate_predictions.py
```

---

## 📁 Cấu trúc project

```
air-quality-hanoi/
│
├── 📄 README.md                          # This file
├── 📄 requirements.txt                   # Python dependencies
├── 📄 .env                               # Environment variables
├── 📄 .gitignore                         # Git ignore rules
│
├── 📁 backend/                           # Backend application
│   ├── 📄 app.py                         # Main Flask app
│   ├── 📄 config.py                      # Configuration
│   ├── 📄 data_handler.py                # Data loading & processing
│   ├── 📄 forecast_model.py              # Forecast model (integrates Model API)
│   ├── 📄 model_api_client.py            # Client to call Model API
│   ├── 📄 aqi_calculator.py              # AQI calculation
│   ├── 📄 utils.py                       # Utility functions
│   ├── 📄 test_full_flow.py              # Full flow test script
│   │
│   ├── 📁 routes/                        # API routes
│   │   ├── 📄 __init__.py
│   │   ├── 📄 forecast.py
│   │   ├── 📄 current.py
│   │   └── 📄 stations.py
│   │
│   └── 📁 services/                      # Business logic
│       ├── 📄 __init__.py
│       └── 📄 model_service.py
│
├── 📁 frontend/                          # Frontend files
│   ├── 📁 templates/                     # HTML templates
│   │   ├── 📄 index.html
│   │   ├── 📄 forecast.html
│   │   └── 📄 map.html
│   │
│   ├── 📁 static/                        # Static assets
│   │   ├── 📁 css/
│   │   │   ├── 📄 style.css
│   │   │   └── 📄 map.css
│   │   │
│   │   ├── 📁 js/
│   │   │   ├── 📄 app.js
│   │   │   ├── 📄 map.js
│   │   │   ├── 📄 chart.js
│   │   │   └── 📄 api.js
│   │   │
│   │   └── 📁 images/
│   │       └── 📄 logo.png
│
├── 📁 data/                              # Data files
│   ├── 📄 hanoi_realtime_data_updated.csv  # Historical data (11,067 records)
│   ├── 📄 stations.json                  # Station information
│   └── 📄 aqi_breakpoints.json           # AQI calculation table
│
├── 📁 tests/                             # Test files
│   ├── 📄 __init__.py
│   ├── 📄 test_api.py
│   ├── 📄 test_forecast.py
│   └── 📄 test_integration.py
│
├── 📁 docs/                              # Documentation
│   ├── 📄 API_REFERENCE.md
│   ├── 📄 ARCHITECTURE.md
│   ├── 📄 DEPLOYMENT.md
│   └── 📄 TROUBLESHOOTING.md
│
└── 📁 scripts/                           # Utility scripts
    ├── 📄 validate_predictions.py
    ├── 📄 generate_sample_data.py
    └── 📄 cleanup.py
```

### Model API Structure

```
api/                                      # Model API (separate project)
├── 📄 main.py                            # FastAPI main app
├── 📄 config.py                          # API configuration
├── 📄 requirements.txt                   # API dependencies
│
├── 📁 models/                            # ML models
│   └── 📁 artifacts/                     # Trained model files
│       ├── 📄 model.pkl
│       ├── 📄 scaler.pkl
│       └── 📄 encoder.pkl
│
├── 📁 services/                          # Business logic
│   ├── 📄 predictor.py
│   └── 📄 preprocessor.py
│
└── 📁 data/                              # Data for model
    └── 📄 data1.csv
```

---

## 🔧 Troubleshooting

### Vấn đề 1: Model API không khởi động

**Triệu chứng:**

```
ConnectionRefusedError: [WinError 10061] No connection could be made...
```

**Giải pháp:**

```bash
# Kiểm tra Model API có chạy không
curl http://localhost:8000/

# Nếu không, start lại Model API
cd C:\Users\Admin\Desktop\api
python main.py

# Kiểm tra port 8000 có bị chiếm không (Windows)
netstat -ano | findstr :8000

# Kill process nếu cần (thay PID)
taskkill /PID <process_id> /F
```

### Vấn đề 2: Backend không kết nối được Model API

**Triệu chứng:**

```
⚠️ Model API is not available
```

**Giải pháp:**

1. Kiểm tra `.env` file:

```bash
MODEL_API_URL=http://localhost:8000  # Đúng port?
```

2. Kiểm tra firewall:

```powershell
# Windows: Allow Python through firewall
# Settings → Firewall → Allow an app
```

3. Test kết nối:

```bash
curl http://localhost:8000/predict -X POST -H "Content-Type: application/json" -d "{\"location_id\":\"2539\"}"
```

### Vấn đề 3: CSV file not found

**Triệu chứng:**

```
❌ CSV file NOT found: ./data/hanoi_realtime_data_updated.csv
```

**Giải pháp:**

1. Kiểm tra file tồn tại:

```powershell
dir data\hanoi_realtime_data_updated.csv
```

2. Kiểm tra path trong `.env`:

```bash
CSV_FILE_PATH=./data/hanoi_realtime_data_updated.csv
```

3. Sử dụng absolute path nếu cần:

```bash
CSV_FILE_PATH=C:/Users/Admin/Desktop/DO AN/project/data/hanoi_realtime_data_updated.csv
```

### Vấn đề 4: All predictions = 0

**Triệu chứng:**

```json
{
  "aqi": 0,
  "pm25": 0.0,
  "pm10": 0.0
}
```

**Nguyên nhân:** Field names không khớp giữa Model API response và Backend parser.

**Giải pháp:**

Kiểm tra `forecast_model.py` - hàm `_format_predictions`:

```python
# Phải có tất cả các variants
forecast_values['pm25'] = float(
    pred.get('pm25') or 
    pred.get('PM2.5') or 
    pred.get('PM25') or 
    pred.get('pm2_5') or
    pred.get('pm2_5_cams') or  # ← Quan trọng!
    0
)
```

### Vấn đề 5: Port already in use

**Triệu chứng:**

```
OSError: [WinError 10048] Only one usage of each socket address...
```

**Giải pháp:**

```powershell
# Tìm process đang dùng port 5000
netstat -ano | findstr :5000

# Kill process
taskkill /PID <process_id> /F

# Hoặc đổi port trong app.py
app.run(debug=True, port=5001)  # Đổi sang 5001
```

### Vấn đề 6: Module not found

**Triệu chứng:**

```
ModuleNotFoundError: No module named 'requests'
```

**Giải pháp:**

```bash
# Activate venv
.\.venv\Scripts\Activate  # Windows
source .venv/bin/activate  # macOS/Linux

# Install lại dependencies
pip install -r requirements.txt

# Verify
pip list
```

### Vấn đề 7: Frontend không load

**Triệu chứng:** Trang trắng hoặc 404

**Giải pháp:**

1. Kiểm tra Backend đang chạy:

```bash
curl http://localhost:5000/
```

2. Kiểm tra browser console (F12) xem lỗi gì

3. Clear browser cache (Ctrl+Shift+Delete)

4. Thử trình duyệt khác

### Vấn đề 8: Slow predictions

**Triệu chứng:** API mất >10 seconds

**Giải pháp:**

1. Kiểm tra timeout:

```python
# config.py
MODEL_API_TIMEOUT = 60  # Tăng nếu cần
```

2. Check server resources:

```powershell
# Windows
taskmgr

# Check CPU, RAM usage
```

3. Optimize Model API (nếu có thể):
   - Reduce model size
   - Use caching
   - Load model once at startup

---

## 👨‍💻 Development

### Setup Development Environment

```bash
# Clone repo
git clone https://github.com/yourusername/air-quality-hanoi.git
cd air-quality-hanoi

# Create venv
python -m venv .venv
.\.venv\Scripts\Activate

# Install dev dependencies
pip install -r requirements-dev.txt
```

**File `requirements-dev.txt`:**

```txt
# Production dependencies
-r requirements.txt

# Development tools
pytest==7.4.0
pytest-cov==4.1.0
black==23.7.0
flake8==6.1.0
mypy==1.5.0
ipython==8.14.0
jupyter==1.0.0
```

### Code Style

```bash
# Format code
black backend/

# Lint
flake8 backend/

# Type check
mypy backend/
```

### Git Workflow

```bash
# Create feature branch
git checkout -b feature/new-feature

# Make changes
# ... edit files ...

# Commit
git add .
git commit -m "Add new feature: description"

# Push
git push origin feature/new-feature

# Create Pull Request on GitHub
```

### Adding New Features

#### 1. Add new API endpoint

**File: `backend/routes/new_endpoint.py`**

```python
from flask import Blueprint, jsonify, request

new_bp = Blueprint('new', __name__)

@new_bp.route('/api/new-endpoint', methods=['GET'])
def new_endpoint():
    # Your logic here
    return jsonify({'success': True, 'data': {}})
```

**Register in `app.py`:**

```python
from routes.new_endpoint import new_bp
app.register_blueprint(new_bp)
```

#### 2. Add new frontend page

1. Create HTML template in `frontend/templates/`
2. Create JS file in `frontend/static/js/`
3. Add route in Flask app
4. Link in navigation

### Testing New Features

```bash
# Run all tests
pytest tests/

# Run specific test
pytest tests/test_api.py

# With coverage
pytest --cov=backend tests/
```

---

## 🚢 Deployment

### Production Checklist

```
□ Change SECRET_KEY in .env
□ Set FLASK_ENV=production
□ Set DEBUG=False
□ Use production WSGI server (gunicorn/uwsgi)
□ Setup reverse proxy (nginx)
□ Enable HTTPS (SSL certificate)
□ Setup logging
□ Configure monitoring
□ Setup auto-restart (systemd/supervisor)
□ Backup data regularly
□ Setup database (if needed)
□ Configure firewall
□ Load testing
```

### Deploy on Ubuntu Server

#### 1. Install dependencies

```bash
# Update system
sudo apt update && sudo apt upgrade -y

# Install Python
sudo apt install python3.9 python3.9-venv python3-pip -y

# Install nginx
sudo apt install nginx -y
```

#### 2. Clone project

```bash
cd /var/www
sudo git clone https://github.com/yourusername/air-quality-hanoi.git
cd air-quality-hanoi
```

#### 3. Setup venv and install

```bash
python3.9 -m venv venv
source venv/bin/activate
pip install -r requirements.txt
```

#### 4. Configure gunicorn

**File: `gunicorn_config.py`**

```python
bind = "127.0.0.1:5000"
workers = 4
threads = 2
timeout = 120
accesslog = "/var/log/air-quality/access.log"
errorlog = "/var/log/air-quality/error.log"
```

**Run:**

```bash
gunicorn -c gunicorn_config.py backend.app:app
```

#### 5. Configure nginx

**File: `/etc/nginx/sites-available/air-quality`**

```nginx
server {
    listen 80;
    server_name your-domain.com;

    location / {
        proxy_pass http://127.0.0.1:5000;
        proxy_set_header Host $host;
        proxy_set_header X-Real-IP $remote_addr;
        proxy_set_header X-Forwarded-For $proxy_add_x_forwarded_for;
    }

    location /static {
        alias /var/www/air-quality-hanoi/frontend/static;
    }
}
```

```bash
# Enable site
sudo ln -s /etc/nginx/sites-available/air-quality /etc/nginx/sites-enabled/
sudo nginx -t
sudo systemctl restart nginx
```

#### 6. Setup systemd service

**File: `/etc/systemd/system/air-quality.service`**

```ini
[Unit]
Description=Air Quality Monitoring System
After=network.target

[Service]
User=www-data
Group=www-data
WorkingDirectory=/var/www/air-quality-hanoi
Environment="PATH=/var/www/air-quality-hanoi/venv/bin"
ExecStart=/var/www/air-quality-hanoi/venv/bin/gunicorn -c gunicorn_config.py backend.app:app

[Install]
WantedBy=multi-user.target
```

```bash
# Start service
sudo systemctl daemon-reload
sudo systemctl start air-quality
sudo systemctl enable air-quality
sudo systemctl status air-quality
```

### Deploy with Docker

**File: `Dockerfile`**

```dockerfile
FROM python:3.9-slim

WORKDIR /app

COPY requirements.txt .
RUN pip install --no-cache-dir -r requirements.txt

COPY . .

EXPOSE 5000

CMD ["gunicorn", "-c", "gunicorn_config.py", "backend.app:app"]
```

**File: `docker-compose.yml`**

```yaml
version: '3.8'

services:
  backend:
    build: .
    ports:
      - "5000:5000"
    environment:
      - FLASK_ENV=production
      - MODEL_API_URL=http://model-api:8000
    volumes:
      - ./data:/app/data
    depends_on:
      - model-api

  model-api:
    build: ../api
    ports:
      - "8000:8000"
    volumes:
      - ../api/models:/app/models

  nginx:
    image: nginx:alpine
    ports:
      - "80:80"
      - "443:443"
    volumes:
      - ./nginx.conf:/etc/nginx/nginx.conf
      - ./frontend/static:/usr/share/nginx/html/static
    depends_on:
      - backend
```

**Run:**

```bash
docker-compose up -d
```

---

## 📚 Additional Resources

### Documentation

- [Flask Documentation](https://flask.palletsprojects.com/)
- [FastAPI Documentation](https://fastapi.tiangolo.com/)
- [Pandas Documentation](https://pandas.pydata.org/docs/)
- [US EPA AQI Guide](https://www.airnow.gov/aqi/aqi-basics/)

### Related Projects

- [OpenAQ](https://openaq.org/) - Open Air Quality Data
- [World Air Quality Index](https://waqi.info/)
- [PurpleAir](https://www.purpleair.com/)

### Papers & Research

- Air Quality Forecasting using Machine Learning
- LSTM for Time Series Prediction
- AQI Calculation Methods

---

## 🤝 Contributors

### Development Team

- **[Tên bạn]** - Full Stack Developer
  - Email: your.email@example.com
  - GitHub: [@yourusername](https://github.com/yourusername)

### Advisors

- **[Tên giảng viên]** - Project Advisor
  - Email: advisor@university.edu

### Acknowledgments

- Dữ liệu từ: [Nguồn dữ liệu]
- Model API: [Tên team phát triển model]
- UI/UX Design: [Nếu có]

---

## 📄 License

This project is licensed under the MIT License - see the [LICENSE](LICENSE) file for details.

```
MIT License

Copyright (c) 2024 [Your Name]

Permission is hereby granted, free of charge, to any person obtaining a copy
of this software and associated documentation files (the "Software"), to deal
in the Software without restriction...
```

---

## 📞 Support

### Getting Help

- **Issues:** [GitHub Issues](https://github.com/yourusername/air-quality-hanoi/issues)
- **Email:** your.email@example.com
- **Documentation:** [Wiki](https://github.com/yourusername/air-quality-hanoi/wiki)

### FAQ

**Q: Tôi cần bao nhiêu RAM để chạy hệ thống?**

A: Tối thiểu 4GB, khuyến nghị 8GB để chạy mượt cả Model API và Backend.

**Q: Có thể dự báo nhiều hơn 8 giờ không?**

A: Có, thay đổi `hours` parameter trong API call. Tuy nhiên độ chính xác giảm theo thời gian.

**Q: Dữ liệu có được cập nhật real-time không?**

A: Hiện tại dùng CSV static. Để real-time, cần tích hợp với API nguồn dữ liệu thực tế.

**Q: Có thể thêm trạm đo mới không?**

A: Có, thêm vào `STATION_NAMES` trong `config.py` và update data CSV.

---

## 🔄 Changelog

### Version 1.0.0 (2025-11-06)

- ✅ Initial release
- ✅ Integrated Model API
- ✅ 31 stations support
- ✅ 8-hour forecasting
- ✅ AQI calculation
- ✅ Interactive map
- ✅ Charts visualization

### Version 0.9.0 (2025-11-05)

- ✅ Beta release
- ✅ Mock model implementation
- ✅ Basic frontend

---

## 🎯 Roadmap

### Q1 2025

- [ ] Add mobile app (React Native)
- [ ] Real-time data integration
- [ ] Email/SMS alerts
- [ ] Historical data analysis
- [ ] Multi-language support (EN/VI)

### Q2 2025

- [ ] Extend to other cities
- [ ] Air quality heatmap
- [ ] Weather integration
- [ ] Health recommendations
- [ ] API rate limiting

### Future

- [ ] Machine Learning model improvements
- [ ] Satellite data integration
- [ ] Public API for developers
- [ ] Mobile notifications
- [ ] AR visualization

---

## ⭐ Star History

If you find this project helpful, please give it a star! ⭐

[![Star History](https://api.star-history.com/svg?repos=yourusername/air-quality-hanoi&type=Date)](https://star-history.com/#yourusername/air-quality-hanoi&Date)

---

## 💖 Support This Project

If you'd like to support development:

- ⭐ Star this repository
- 🐛 Report bugs
- 💡 Suggest new features
- 📖 Improve documentation
- 🔀 Submit pull requests

---

<div align="center">

**Built with ❤️ for cleaner air in Hanoi**

🌍 [Website](http://localhost:5000) • 📚 [Documentation](docs/) • 🐛 [Report Bug](issues/) • 💡 [Request Feature](issues/)

</div>

---

**Last Updated:** 2025-11-06  
**Status:** ✅ Production Ready  
**Maintained:** Yes
```

---

## 🎯 HOÀN TẤT!

README này bao gồm:

✅ **Overview đầy đủ** - Giới thiệu, tính năng  
✅ **Architecture** - Diagram, data flow  
✅ **Installation** - Chi tiết từng bước  
✅ **Configuration** - Tất cả settings  
✅ **API Documentation** - Tất cả endpoints  
✅ **Testing Guide** - Cách test  
✅ **Troubleshooting** - 8 vấn đề thường gặp  
✅ **Development Guide** - Cho contributors  
✅ **Deployment** - Ubuntu, Docker  
✅ **Support & FAQ** - Hỗ trợ  