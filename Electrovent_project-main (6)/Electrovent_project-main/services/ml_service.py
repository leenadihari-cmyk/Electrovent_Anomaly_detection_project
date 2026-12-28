"""
Background ML service for continuous anomaly detection on live motor data.
Runs as a background thread and checks motors periodically.
"""

import threading
import time
from datetime import datetime
from database.motor_db_service import (
    get_all_motors, get_motor_readings, create_anomaly, 
    create_alert
)
from ml.anomaly_model import load_model
from ml.preprocessing import preprocess
from ml.heuristic_rules import identify_anomaly_type
from services.email_service import send_sms

# Global state
ml_model = None
ml_thread = None
is_running = False
last_check = {}  # Track last anomaly time per motor to avoid duplicates

def init_ml_model():
    """Initialize ML model"""
    global ml_model
    try:
        ml_model = load_model()
        print("✓ ML Model loaded successfully")
        return True
    except Exception as e:
        print(f"✗ Error loading ML model: {e}")
        return False

def check_motor_anomaly(motor_id, motor_name):
    """Check a single motor for anomalies using latest readings"""
    try:
        # Get latest reading
        readings = get_motor_readings(motor_id, hours=1)
        if not readings or len(readings) == 0:
            return None
        
        latest = readings[-1]
        
        # Prepare data for ML model
        data = {
            'temperature': float(latest[1]),
            'vibration': float(latest[2]),
            'torque': float(latest[3]),
            'battery_temp': 25.0  # Default battery temperature
        }
        
        # Run ML prediction
        X = preprocess(data)
        label = ml_model.predict(X)[0]
        score = ml_model.decision_function(X)[0]
        
        # Return prediction result
        if label == -1:  # ANOMALY detected
            severity = "HIGH" if score < -0.1 else "MEDIUM"
            anomaly_type = identify_anomaly_type(data)
            
            return {
                'status': 'ANOMALY',
                'severity': severity,
                'type': anomaly_type,
                'score': float(score),
                'data': data,
                'timestamp': latest[0]
            }
        else:
            return {
                'status': 'NORMAL',
                'score': float(score),
                'data': data,
                'timestamp': latest[0]
            }
    
    except Exception as e:
        print(f"✗ Error checking motor {motor_name} ({motor_id}): {e}")
        return None

def save_anomaly_to_db(motor_id, motor_name, prediction):
    """Save detected anomaly to database"""
    try:
        # Create anomaly record
        create_anomaly(
            motor_id=motor_id,
            anomaly_type=prediction['type'],
            severity=prediction['severity'],
            description=f"ML detected {prediction['type']} (score: {prediction['score']:.3f})",
            timestamp=prediction['timestamp']
        )
        
        # Create alert record
        create_alert(
            motor_id=motor_id,
            motor_name=motor_name,
            severity=prediction['severity'],
            alert_type=prediction['type'],
            timestamp=prediction['timestamp']
        )
        
        print(f"✓ Anomaly saved: {motor_name} - {prediction['type']} ({prediction['severity']})")
        
        # Send email and SMS alerts
        from services.email_service import send_anomaly_alert
        send_anomaly_alert(
            motor_name=motor_name,
            anomaly_type=prediction['type'],
            severity=prediction['severity'],
            timestamp=prediction['timestamp']
        )
        print(f"✓ Alert notifications sent for {motor_name}")
        
        return True
    
    except Exception as e:
        print(f"✗ Error saving anomaly: {e}")
        return False

def run_continuous_monitoring():
    """Background thread function - continuously monitors all motors"""
    global is_running
    
    print("\n" + "="*70)
    print("ML BACKGROUND MONITORING STARTED")
    print("="*70 + "\n")
    
    if not init_ml_model():
        print("✗ Cannot start monitoring without ML model")
        return
    
    is_running = True
    
    while is_running:
        try:
            motors = get_all_motors()
            
            for motor in motors:
                motor_id = motor[0]
                motor_name = motor[1]
                
                # Check for anomaly
                prediction = check_motor_anomaly(motor_id, motor_name)
                
                if prediction and prediction['status'] == 'ANOMALY':
                    # Avoid duplicate alerts within 5 minutes
                    if motor_id not in last_check or \
                       (datetime.now() - last_check[motor_id]).total_seconds() > 300:
                        
                        save_anomaly_to_db(motor_id, motor_name, prediction)
                        last_check[motor_id] = datetime.now()
            
            # Check every 30 seconds
            time.sleep(30)
        
        except Exception as e:
            print(f"✗ Error in monitoring loop: {e}")
            time.sleep(30)

def start_ml_background_service():
    """Start ML monitoring as background thread"""
    global ml_thread, is_running
    
    if ml_thread and ml_thread.is_alive():
        print("⚠ ML service already running")
        return
    
    is_running = True
    ml_thread = threading.Thread(
        target=run_continuous_monitoring,
        daemon=True,
        name="ML-Monitor"
    )
    ml_thread.start()
    print("✓ ML background service started")

def stop_ml_background_service():
    """Stop ML monitoring"""
    global is_running, ml_thread
    
    is_running = False
    if ml_thread:
        ml_thread.join(timeout=5)
    print("✓ ML background service stopped")

# Export functions
__all__ = [
    'start_ml_background_service',
    'stop_ml_background_service',
    'check_motor_anomaly',
    'init_ml_model'
]
