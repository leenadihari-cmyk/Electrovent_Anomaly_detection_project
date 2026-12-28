from flask import Blueprint, jsonify
from database.motor_db_service import get_all_alerts, get_all_motors

dashboard_bp = Blueprint("dashboard", __name__)

@dashboard_bp.route("/dashboard/stats", methods=["GET"])
def dashboard_stats():
    """Get dashboard statistics from motor alerts"""
    alerts = get_all_alerts()
    motors = get_all_motors()
    
    total_alerts = len(alerts)
    high_count = sum(1 for a in alerts if a[3] == "HIGH" or a[3] == "critical")
    resolved_count = sum(1 for a in alerts if a[6] == "resolved")
    
    critical_motors = sum(1 for m in motors if m[4] == "critical")
    warning_motors = sum(1 for m in motors if m[4] == "warning")
    healthy_motors = sum(1 for m in motors if m[4] == "normal")

    return jsonify({
        "total": len(motors),
        "healthy": healthy_motors,
        "warning": warning_motors,
        "critical": critical_motors,
        "totalAlerts": total_alerts,
        "highSeverity": high_count,
        "resolved": resolved_count
    })