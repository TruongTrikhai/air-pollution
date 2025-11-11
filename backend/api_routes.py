from flask import Blueprint, jsonify, request
from config import Config
from datetime import datetime
import traceback

api = Blueprint('api', __name__, url_prefix='/api')

data_handler = None
forecast_model = None

def init_api(dh, fm):
    global data_handler, forecast_model
    data_handler = dh
    forecast_model = fm

def error_response(message, status_code=500, error_code=None):
    return jsonify({
        'status': 'error',
        'message': message,
        'timestamp': datetime.now().isoformat(),
        'error_code': error_code or f'ERR_{status_code}'
    }), status_code

def success_response(data, message=None):
    response = {
        'status': 'success',
        'data': data,
        'timestamp': datetime.now().isoformat()
    }
    if message:
        response['message'] = message
    return jsonify(response), 200

@api.route('/stations', methods=['GET'])
def get_stations():
    try:
        if data_handler is None:
            return error_response('Data handler not initialized', 503, 'DATA_HANDLER_NOT_INIT')
        
        stations = data_handler.get_stations()
        if not stations:
            return error_response('No stations found', 404, 'NO_STATIONS')
        
        return jsonify(stations), 200
    except Exception as e:
        print(f"❌ Error in /stations: {e}")
        traceback.print_exc()
        return error_response(f'Failed to get stations: {str(e)}', 500, 'STATIONS_ERROR')

@api.route('/current', methods=['GET'])
def get_current():
    try:
        if data_handler is None or data_handler.df is None:
            return error_response('Data not loaded', 503, 'DATA_NOT_LOADED')
        
        location_id = request.args.get('location_id', 'all')
        
        if location_id != 'all':
            try:
                location_id = int(location_id)
            except ValueError:
                return error_response('Invalid location_id format', 400, 'INVALID_LOCATION_ID')
        
        current_data = data_handler.get_latest_data(location_id)
        if not current_data:
            return error_response(f'No data for location {location_id}', 404, 'NO_DATA')
        
        return jsonify(current_data), 200
    except Exception as e:
        print(f"❌ Error in /current: {e}")
        traceback.print_exc()
        return error_response(f'Failed to get current data: {str(e)}', 500, 'CURRENT_ERROR')

@api.route('/history', methods=['GET'])
def get_history():
    try:
        if data_handler is None or data_handler.df is None:
            return error_response('Data not loaded', 503, 'DATA_NOT_LOADED')
        
        location_id = request.args.get('location_id', 'all')
        hours = request.args.get('hours', 24, type=int)
        
        if hours < 1 or hours > 168:
            return error_response('Hours must be between 1 and 168', 400, 'INVALID_HOURS')
        
        if location_id != 'all':
            try:
                location_id = int(location_id)
            except ValueError:
                return error_response('Invalid location_id', 400, 'INVALID_LOCATION_ID')
        
        historical_data = data_handler.get_historical_data(location_id, hours)
        if not historical_data:
            return error_response(f'No historical data', 404, 'NO_DATA')
        
        return jsonify(historical_data), 200
    except Exception as e:
        print(f"❌ Error in /history: {e}")
        traceback.print_exc()
        return error_response(f'Failed to get historical data: {str(e)}', 500, 'HISTORY_ERROR')

@api.route('/forecast', methods=['GET'])
def get_forecast():
    try:
        if forecast_model is None:
            return error_response('Forecast model not initialized', 503, 'MODEL_NOT_INIT')
        
        location_id = request.args.get('location_id', 'all')
        hours = request.args.get('hours', 8, type=int)
        
        if hours < 1 or hours > 24:
            return error_response('Hours must be between 1 and 24', 400, 'INVALID_HOURS')
        
        if location_id != 'all':
            try:
                location_id = int(location_id)
            except ValueError:
                return error_response('Invalid location_id', 400, 'INVALID_LOCATION_ID')
        
        forecast_data = forecast_model.predict(location_id, hours)
        if not forecast_data:
            return error_response('Could not generate forecast', 500, 'FORECAST_FAILED')
        
        summary = forecast_model.get_forecast_summary(forecast_data)
        
        return jsonify({
            'predictions': forecast_data,
            'summary': summary
        }), 200
    except Exception as e:
        print(f"❌ Error in /forecast: {e}")
        traceback.print_exc()
        return error_response(f'Failed to generate forecast: {str(e)}', 500, 'FORECAST_ERROR')

@api.route('/alert', methods=['GET'])
def get_alert():
    try:
        if data_handler is None:
            return error_response('Data handler not initialized', 503, 'DATA_NOT_LOADED')
        
        location_id = request.args.get('location_id', 'all')
        if location_id != 'all':
            try:
                location_id = int(location_id)
            except ValueError:
                return error_response('Invalid location_id', 400, 'INVALID_LOCATION_ID')
        
        current_data = data_handler.get_latest_data(location_id)
        if not current_data:
            return error_response(f'No data for location {location_id}', 404, 'NO_DATA')
        
        aqi = current_data['aqi']
        has_alert = aqi > Config.ALERT_THRESHOLD
        
        alert_response = {
            'has_alert': has_alert,
            'aqi': aqi,
            'level': current_data['level'],
            'color': current_data['color']
        }
        
        if has_alert:
            alert_response['message'] = f"⚠️ CẢNH BÁO: Chất lượng không khí {current_data['level']} - AQI: {aqi}"
        else:
            alert_response['message'] = "Chất lượng không khí trong giới hạn an toàn"
        
        return jsonify(alert_response), 200
    except Exception as e:
        print(f"❌ Error in /alert: {e}")
        traceback.print_exc()
        return error_response(f'Failed to check alert: {str(e)}', 500, 'ALERT_ERROR')

@api.route('/summary', methods=['GET'])
def get_summary():
    try:
        if data_handler is None:
            return error_response('Data handler not initialized', 503, 'DATA_NOT_LOADED')
        
        summary = data_handler.get_data_summary()
        return jsonify(summary), 200
    except Exception as e:
        print(f"❌ Error in /summary: {e}")
        traceback.print_exc()
        return error_response(f'Failed to get summary: {str(e)}', 500, 'SUMMARY_ERROR')

@api.route('/health', methods=['GET'])
def health_check():
    try:
        status = {
            'status': 'healthy',
            'timestamp': datetime.now().isoformat(),
            'data_loaded': data_handler.df is not None if data_handler else False,
            'total_records': len(data_handler.df) if data_handler and data_handler.df is not None else 0,
            'forecast_model': forecast_model is not None
        }
        return jsonify(status), 200
    except Exception as e:
        print(f"❌ Error in /health: {e}")
        traceback.print_exc()
        return jsonify({
            'status': 'unhealthy',
            'error': str(e),
            'timestamp': datetime.now().isoformat()
        }), 500

@api.errorhandler(404)
def not_found(error):
    return error_response('Resource not found', 404, 'NOT_FOUND')

@api.errorhandler(500)
def internal_error(error):
    return error_response('Internal server error', 500, 'INTERNAL_ERROR')