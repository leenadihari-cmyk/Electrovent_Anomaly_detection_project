from flask import Blueprint, jsonify, request
from database.motor_db_service import (
    get_all_motors, get_motor_by_id, get_motor_readings,
    get_motor_anomalies, get_all_alerts, update_alert_status,
    get_dashboard_stats
)

motors_bp = Blueprint("motors", __name__)

def _get_latest_reading(motor_id):
    """Get the latest reading for a motor"""
    readings = get_motor_readings(motor_id, hours=24)
    if readings and len(readings) > 0:
        latest = readings[-1]
        return {
            'temperature': latest[1],
            'vibration': latest[2],
            'torque': latest[3],
            'timestamp': latest[0]
        }
    return {'temperature': 0, 'vibration': 0, 'torque': 0, 'timestamp': ''}

@motors_bp.route("/motors", methods=["GET"])
def list_motors():
    """Get all motors"""
    motors = get_all_motors()
    motor_list = []
    for motor in motors:
        latest = _get_latest_reading(motor[0])
        motor_list.append({
            'id': motor[0],
            'name': motor[1],
            'location': motor[2],
            'type': motor[3],
            'status': motor[4],
            'temperature': latest['temperature'],
            'vibration': latest['vibration'],
            'torque': latest['torque'],
            'lastUpdated': latest['timestamp']
        })
    return jsonify(motor_list)

@motors_bp.route("/motors/<motor_id>", methods=["GET"])
def get_motor(motor_id):
    """Get a specific motor"""
    motor = get_motor_by_id(motor_id)
    if not motor:
        return jsonify({'error': 'Motor not found'}), 404
    
    latest = _get_latest_reading(motor_id)
    return jsonify({
        'id': motor[0],
        'name': motor[1],
        'location': motor[2],
        'type': motor[3],
        'status': motor[4],
        'temperature': latest['temperature'],
        'vibration': latest['vibration'],
        'torque': latest['torque'],
        'lastUpdated': latest['timestamp']
    })

@motors_bp.route("/motors/<motor_id>/readings", methods=["GET"])
def get_readings(motor_id):
    """Get motor readings"""
    hours = request.args.get('range', 24, type=int)
    readings = get_motor_readings(motor_id, hours)
    
    reading_list = []
    for reading in readings:
        reading_list.append({
            'timestamp': reading[0],
            'temperature': reading[1],
            'vibration': reading[2],
            'torque': reading[3]
        })
    
    return jsonify(reading_list)

@motors_bp.route("/motors/<motor_id>/anomalies", methods=["GET"])
def get_anomalies(motor_id):
    """Get motor anomalies"""
    anomalies = get_motor_anomalies(motor_id)
    
    anomaly_list = []
    for anomaly in anomalies:
        anomaly_list.append({
            'id': anomaly[0],
            'motorId': anomaly[1],
            'type': anomaly[2],
            'severity': anomaly[3],
            'description': anomaly[4],
            'detectedAt': anomaly[5]
        })
    
    return jsonify(anomaly_list)

@motors_bp.route("/dashboard/stats", methods=["GET"])
def dashboard_stats():
    """Get dashboard statistics"""
    stats = get_dashboard_stats()
    return jsonify(stats)

@motors_bp.route("/alerts", methods=["GET"])
def list_alerts():
    """Get all alerts"""
    alerts = get_all_alerts()
    
    alert_list = []
    for alert in alerts:
        alert_list.append({
            'id': alert[0],
            'motorId': alert[1],
            'motorName': alert[2],
            'severity': alert[3],
            'alertType': alert[4],
            'timestamp': alert[5],
            'ticketStatus': alert[6]
        })
    
    return jsonify(alert_list)

@motors_bp.route("/alerts/<alert_id>", methods=["PATCH"])
def update_alert(alert_id):
    """Update alert status"""
    data = request.get_json()
    status = data.get('ticketStatus')
    
    if not status:
        return jsonify({'error': 'ticketStatus is required'}), 400
    
    update_alert_status(alert_id, status)
    return jsonify({'success': True, 'id': alert_id, 'ticketStatus': status})

@motors_bp.route("/motors/<motor_id>/predict", methods=["GET"])
def predict_motor_anomaly(motor_id):
    """Get ML prediction for a specific motor (on-demand)"""
    from services.ml_service import check_motor_anomaly, init_ml_model
    
    try:
        # Ensure model is loaded
        init_ml_model()
        
        # Get motor info
        motor = get_motor_by_id(motor_id)
        if not motor:
            return jsonify({'error': 'Motor not found'}), 404
        
        motor_name = motor[1]
        
        # Run ML prediction
        prediction = check_motor_anomaly(motor_id, motor_name)
        
        if prediction:
            return jsonify(prediction)
        else:
            return jsonify({'error': 'Could not generate prediction'}), 500
    
    except Exception as e:
        return jsonify({'error': str(e)}), 500
