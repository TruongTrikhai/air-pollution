from flask import Flask, render_template, jsonify
from flask_cors import CORS
import os
import sys
from pathlib import Path
from datetime import datetime
from dotenv import load_dotenv

load_dotenv()

from config import config
from data_handler import DataHandler
from forecast_model import ForecastModel
from api_routes import api, init_api

def create_app(config_name=None):
    if config_name is None:
        config_name = os.getenv('FLASK_ENV', 'development')
    
    app = Flask(__name__, 
                static_folder='../frontend/static',
                template_folder='../frontend/templates')
    
    app.config.from_object(config[config_name])
    
    CORS(app, resources={
        r"/api/*": {
            "origins": "*",
            "methods": ["GET", "POST", "PUT", "DELETE", "OPTIONS"],
            "allow_headers": ["Content-Type", "Authorization"],
            "expose_headers": ["Content-Type"],
            "supports_credentials": False
        }
    })
    
    is_reloader = os.environ.get('WERKZEUG_RUN_MAIN')
    
    if not is_reloader:
        print("\n" + "="*60)
        print("🚀 AIR QUALITY MONITORING - HANOI")
        print("="*60)
    
    csv_path = app.config['CSV_FILE_PATH']
    stations_json_path = app.config['STATIONS_JSON_PATH']
    
    if not os.path.exists(csv_path):
        print(f"❌ ERROR: CSV file not found at {csv_path}")
        sys.exit(1)
    
    data_handler = DataHandler(csv_path, stations_json_path)
    
    if data_handler.df is None or len(data_handler.df) == 0:
        print("❌ CRITICAL: Failed to load data")
        sys.exit(1)
    
    if not is_reloader:
        print(f"✅ Loaded {len(data_handler.df):,} records from {data_handler.df['location_id'].nunique()} stations")
    
    try:
        forecast_model = ForecastModel(data_handler)
    except Exception as e:
        print(f"⚠️ Forecast model warning: {e}")
        forecast_model = None
    
    init_api(data_handler, forecast_model)
    app.register_blueprint(api)
    
    @app.route('/')
    def index():
        try:
            return render_template('index.html')
        except Exception as e:
            return f"""
            <!DOCTYPE html>
            <html>
            <head>
                <title>Error</title>
                <style>
                    body {{
                        font-family: Arial, sans-serif;
                        max-width: 800px;
                        margin: 50px auto;
                        padding: 20px;
                        background: linear-gradient(135deg, #667eea 0%, #764ba2 100%);
                        color: white;
                    }}
                    .error-box {{
                        background: white;
                        color: #333;
                        padding: 30px;
                        border-radius: 10px;
                        box-shadow: 0 10px 30px rgba(0,0,0,0.3);
                    }}
                    h1 {{ color: #ff4444; }}
                </style>
            </head>
            <body>
                <div class="error-box">
                    <h1>⚠️ Template Error</h1>
                    <p>Unable to load dashboard template.</p>
                    <p><strong>Error:</strong> {str(e)}</p>
                </div>
            </body>
            </html>
            """, 500
    
    @app.errorhandler(404)
    def page_not_found(e):
        return jsonify({
            'status': 'error',
            'message': 'Page not found',
            'error_code': 'NOT_FOUND',
            'timestamp': datetime.now().isoformat()
        }), 404
    
    @app.errorhandler(500)
    def internal_server_error(e):
        return jsonify({
            'status': 'error',
            'message': 'Internal server error',
            'error_code': 'INTERNAL_ERROR',
            'timestamp': datetime.now().isoformat()
        }), 500
    
    @app.route('/info')
    def app_info():
        info = {
            'app_name': 'Air Quality Monitoring System - Hanoi',
            'version': '2.0.0',
            'description': 'Ứng dụng dự báo và cảnh báo chất lượng không khí Hà Nội',
            'environment': config_name,
            'data_status': {
                'loaded': data_handler.df is not None,
                'records': len(data_handler.df) if data_handler.df is not None else 0,
                'stations': data_handler.df['location_id'].nunique() if data_handler.df is not None else 0
            },
            'api_endpoints': {
                'stations': '/api/stations',
                'current': '/api/current?location_id=<id>',
                'history': '/api/history?location_id=<id>&hours=<hours>',
                'forecast': '/api/forecast?location_id=<id>&hours=<hours>',
                'alert': '/api/alert?location_id=<id>',
                'summary': '/api/summary',
                'health': '/api/health'
            }
        }
        return jsonify(info), 200
    
    if not is_reloader:
        print("="*60 + "\n")
    
    return app

def main():
    app = create_app()
    
    host = os.getenv('FLASK_HOST', '0.0.0.0')
    port = int(os.getenv('FLASK_PORT', 5000))
    debug = os.getenv('FLASK_DEBUG', 'True').lower() == 'true'
    
    is_reloader = os.environ.get('WERKZEUG_RUN_MAIN')
    
    if not is_reloader:
        print(f"🌍 Server: http://127.0.0.1:{port}")
        print(f"📡 API: http://127.0.0.1:{port}/api")
        print(f"🔧 Debug: {'ON' if debug else 'OFF'}")
        print("="*60)
        print("✨ Press Ctrl+C to stop\n")
    
    try:
        app.run(
            host=host, 
            port=port, 
            debug=debug, 
            threaded=True,
            use_reloader=debug
        )
    except KeyboardInterrupt:
        print("\n" + "="*60)
        print("👋 Shutting down...")
        print("="*60)
        sys.exit(0)

if __name__ == '__main__':
    main()