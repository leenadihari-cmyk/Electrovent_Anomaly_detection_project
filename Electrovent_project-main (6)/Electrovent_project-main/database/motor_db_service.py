from datetime import datetime, timedelta
from database.db import get_db_connection

def init_motor_db():
    """Initialize motor-related tables"""
    conn = get_db_connection()
    cursor = conn.cursor()
    
    # Motors table
    cursor.execute("""
    CREATE TABLE IF NOT EXISTS motors (
        id TEXT PRIMARY KEY,
        name TEXT NOT NULL,
        location TEXT,
        type TEXT,
        status TEXT DEFAULT 'normal',
        created_at TEXT,
        updated_at TEXT
    )
    """)
    
    # Motor readings table
    cursor.execute("""
    CREATE TABLE IF NOT EXISTS motor_readings (
        id INTEGER PRIMARY KEY AUTOINCREMENT,
        motor_id TEXT NOT NULL,
        timestamp TEXT,
        temperature REAL,
        vibration REAL,
        torque REAL,
        FOREIGN KEY (motor_id) REFERENCES motors(id)
    )
    """)
    
    # Anomalies table
    cursor.execute("""
    CREATE TABLE IF NOT EXISTS anomalies (
        id TEXT PRIMARY KEY,
        motor_id TEXT NOT NULL,
        type TEXT,
        severity TEXT,
        description TEXT,
        detected_at TEXT,
        FOREIGN KEY (motor_id) REFERENCES motors(id)
    )
    """)
    
    # Alerts table
    cursor.execute("""
    CREATE TABLE IF NOT EXISTS alerts (
        id TEXT PRIMARY KEY,
        motor_id TEXT NOT NULL,
        motor_name TEXT,
        severity TEXT,
        alert_type TEXT,
        timestamp TEXT,
        ticket_status TEXT DEFAULT 'open',
        FOREIGN KEY (motor_id) REFERENCES motors(id)
    )
    """)
    
    conn.commit()
    conn.close()

def seed_motors():
    """Seed initial motor data"""
    conn = get_db_connection()
    cursor = conn.cursor()
    
    motors = [
        ('1', 'Motor A-101', 'Production Line 1', 'Induction Motor', 'normal'),
        ('2', 'Motor A-102', 'Production Line 1', 'Synchronous Motor', 'warning'),
        ('3', 'Motor B-201', 'Production Line 2', 'Induction Motor', 'critical'),
        ('4', 'Motor B-202', 'Production Line 2', 'DC Motor', 'normal'),
        ('5', 'Motor C-301', 'Assembly Unit', 'Servo Motor', 'normal'),
        ('6', 'Motor C-302', 'Assembly Unit', 'Stepper Motor', 'warning'),
    ]
    
    now = datetime.now().isoformat()
    for motor_id, name, location, motor_type, status in motors:
        cursor.execute(
            "SELECT * FROM motors WHERE id = ?", (motor_id,)
        )
        if not cursor.fetchone():
            cursor.execute("""
                INSERT INTO motors (id, name, location, type, status, created_at, updated_at)
                VALUES (?, ?, ?, ?, ?, ?, ?)
            """, (motor_id, name, location, motor_type, status, now, now))
    
    conn.commit()
    conn.close()

def seed_readings():
    """Seed initial motor readings"""
    conn = get_db_connection()
    cursor = conn.cursor()
    
    cursor.execute("SELECT COUNT(*) FROM motor_readings")
    if cursor.fetchone()[0] == 0:
        now = datetime.now()
        for motor_id in ['1', '2', '3', '4', '5', '6']:
            base_temp = 70 if motor_id == '3' else 55 if motor_id == '2' else 40
            base_vib = 6 if motor_id == '3' else 3.5 if motor_id == '2' else 1.5
            base_torque = 50 if motor_id == '3' else 90 if motor_id == '2' else 120
            
            for i in range(24):
                timestamp = now - timedelta(hours=23-i)
                temp = base_temp + (i % 5) - 2
                vib = base_vib + (i % 3) - 1
                torque = base_torque + (i % 4) - 2
                
                cursor.execute("""
                    INSERT INTO motor_readings (motor_id, timestamp, temperature, vibration, torque)
                    VALUES (?, ?, ?, ?, ?)
                """, (motor_id, timestamp.isoformat(), temp, vib, torque))
        
        conn.commit()
    
    conn.close()

def seed_anomalies():
    """Seed initial anomalies"""
    conn = get_db_connection()
    cursor = conn.cursor()
    
    cursor.execute("SELECT COUNT(*) FROM anomalies")
    if cursor.fetchone()[0] == 0:
        anomalies = [
            ('a1', '2', 'Temperature Spike', 'warning', 'Temperature exceeded normal operating range', datetime.now().isoformat()),
            ('a2', '3', 'High Vibration', 'critical', 'Vibration levels indicate potential bearing failure', datetime.now().isoformat()),
            ('a3', '3', 'Overheating', 'critical', 'Motor temperature critically high', datetime.now().isoformat()),
        ]
        
        for anomaly_id, motor_id, atype, severity, desc, detected_at in anomalies:
            cursor.execute("""
                INSERT INTO anomalies (id, motor_id, type, severity, description, detected_at)
                VALUES (?, ?, ?, ?, ?, ?)
            """, (anomaly_id, motor_id, atype, severity, desc, detected_at))
        
        conn.commit()
    
    conn.close()

def seed_alerts():
    """Seed initial alerts"""
    conn = get_db_connection()
    cursor = conn.cursor()
    
    cursor.execute("SELECT COUNT(*) FROM alerts")
    if cursor.fetchone()[0] == 0:
        alerts = [
            ('al1', '3', 'Motor B-201', 'critical', 'Bearing Failure Risk', datetime.now().isoformat(), 'open'),
            ('al2', '3', 'Motor B-201', 'critical', 'Overheating', datetime.now().isoformat(), 'open'),
            ('al3', '2', 'Motor A-102', 'warning', 'Temperature Warning', (datetime.now() - timedelta(hours=2)).isoformat(), 'open'),
            ('al4', '6', 'Motor C-302', 'warning', 'Vibration Anomaly', (datetime.now() - timedelta(days=1)).isoformat(), 'resolved'),
            ('al5', '1', 'Motor A-101', 'warning', 'Scheduled Maintenance', (datetime.now() - timedelta(days=2)).isoformat(), 'resolved'),
        ]
        
        for alert_id, motor_id, motor_name, severity, alert_type, timestamp, status in alerts:
            cursor.execute("""
                INSERT INTO alerts (id, motor_id, motor_name, severity, alert_type, timestamp, ticket_status)
                VALUES (?, ?, ?, ?, ?, ?, ?)
            """, (alert_id, motor_id, motor_name, severity, alert_type, timestamp, status))
        
        conn.commit()
    
    conn.close()

# Query functions
def get_all_motors():
    """Get all motors"""
    conn = get_db_connection()
    cursor = conn.cursor()
    cursor.execute("SELECT id, name, location, type, status FROM motors")
    motors = cursor.fetchall()
    conn.close()
    return motors

def get_motor_by_id(motor_id):
    """Get a specific motor"""
    conn = get_db_connection()
    cursor = conn.cursor()
    cursor.execute("SELECT id, name, location, type, status FROM motors WHERE id = ?", (motor_id,))
    motor = cursor.fetchone()
    conn.close()
    return motor

def get_motor_readings(motor_id, hours=24):
    """Get motor readings for last N hours"""
    conn = get_db_connection()
    cursor = conn.cursor()
    cutoff = datetime.now() - timedelta(hours=hours)
    cursor.execute("""
        SELECT timestamp, temperature, vibration, torque 
        FROM motor_readings 
        WHERE motor_id = ? AND timestamp > ?
        ORDER BY timestamp ASC
    """, (motor_id, cutoff.isoformat()))
    readings = cursor.fetchall()
    conn.close()
    return readings

def get_motor_anomalies(motor_id):
    """Get anomalies for a motor"""
    conn = get_db_connection()
    cursor = conn.cursor()
    cursor.execute("""
        SELECT id, motor_id, type, severity, description, detected_at 
        FROM anomalies 
        WHERE motor_id = ?
        ORDER BY detected_at DESC
    """, (motor_id,))
    anomalies = cursor.fetchall()
    conn.close()
    return anomalies

def get_all_alerts():
    """Get all alerts"""
    conn = get_db_connection()
    cursor = conn.cursor()
    cursor.execute("""
        SELECT id, motor_id, motor_name, severity, alert_type, timestamp, ticket_status 
        FROM alerts 
        ORDER BY timestamp DESC
    """)
    alerts = cursor.fetchall()
    conn.close()
    return alerts

def update_alert_status(alert_id, status):
    """Update alert status"""
    conn = get_db_connection()
    cursor = conn.cursor()
    cursor.execute(
        "UPDATE alerts SET ticket_status = ? WHERE id = ?", 
        (status, alert_id)
    )
    conn.commit()
    conn.close()

def create_anomaly(motor_id, anomaly_type, severity, description, timestamp):
    """Create a new anomaly record"""
    import uuid
    conn = get_db_connection()
    cursor = conn.cursor()
    
    anomaly_id = str(uuid.uuid4())[:8]
    
    try:
        cursor.execute("""
            INSERT INTO anomalies (id, motor_id, type, severity, description, detected_at)
            VALUES (?, ?, ?, ?, ?, ?)
        """, (anomaly_id, motor_id, anomaly_type, severity, description, timestamp))
        conn.commit()
        return True
    except Exception as e:
        print(f"Error creating anomaly: {e}")
        return False
    finally:
        conn.close()

def create_alert(motor_id, motor_name, severity, alert_type, timestamp):
    """Create a new alert record"""
    import uuid
    conn = get_db_connection()
    cursor = conn.cursor()
    
    alert_id = str(uuid.uuid4())[:8]
    
    try:
        cursor.execute("""
            INSERT INTO alerts (id, motor_id, motor_name, severity, alert_type, timestamp, ticket_status)
            VALUES (?, ?, ?, ?, ?, ?, ?)
        """, (alert_id, motor_id, motor_name, severity, alert_type, timestamp, 'open'))
        conn.commit()
        return True
    except Exception as e:
        print(f"Error creating alert: {e}")
        return False
    finally:
        conn.close()

def get_dashboard_stats():
    """Get dashboard statistics"""
    conn = get_db_connection()
    cursor = conn.cursor()
    
    cursor.execute("SELECT COUNT(*) FROM motors")
    total = cursor.fetchone()[0]
    
    cursor.execute("SELECT COUNT(*) FROM motors WHERE status = 'normal'")
    healthy = cursor.fetchone()[0]
    
    cursor.execute("SELECT COUNT(*) FROM motors WHERE status = 'warning'")
    warning = cursor.fetchone()[0]
    
    cursor.execute("SELECT COUNT(*) FROM motors WHERE status = 'critical'")
    critical = cursor.fetchone()[0]
    
    conn.close()
    
    return {
        'total': total,
        'healthy': healthy,
        'warning': warning,
        'critical': critical
    }
