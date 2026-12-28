from flask import Blueprint, request, jsonify
from database.motor_db_service import get_all_motors, get_motor_readings, get_motor_anomalies

chatbot_bp = Blueprint('chatbot_bp', __name__)


@chatbot_bp.route("/chatbot", methods=["GET"])
def chatbot_home():
    return jsonify({"message": "Industrial Motor Monitoring System Ready"})


def get_motor_status_summary(motor_rows):
    """Get summary of all motors"""
    summary = "MOTOR FLEET SUMMARY\n\n"
    
    for row in motor_rows:
        motor_id = row[0]
        name = row[1]
        location = row[2]
        motor_type = row[3]
        status = row[4]
        
        readings = get_motor_readings(motor_id, hours=1)
        if readings:
            latest = readings[-1]
            temp = latest[1]
            vib = latest[2]
            torque = latest[3]
        else:
            temp = vib = torque = 0
        
        summary += f"Motor: {name}\n"
        summary += f"Location: {location}\n"
        summary += f"Type: {motor_type}\n"
        summary += f"Temperature: {temp:.1f} C\n"
        summary += f"Vibration: {vib:.2f} mm/s\n"
        summary += f"Torque: {torque:.1f} Nm\n"
        summary += f"Status: {status.upper()}\n"
        summary += "\n\n"
    
    return summary


def get_maintenance_suggestions(motor_rows):
    """Generate maintenance suggestions based on current motor states"""
    suggestions = "MAINTENANCE RECOMMENDATIONS\n\n"
    
    maintenance_items = []
    
    for row in motor_rows:
        motor_id = row[0]
        name = row[1]
        status = row[4]
        
        readings = get_motor_readings(motor_id, hours=24)
        if not readings:
            continue
            
        latest = readings[-1]
        temp = latest[1]
        vib = latest[2]
        torque = latest[3]
        
        anomalies = get_motor_anomalies(motor_id)
        
        if status == "critical":
            maintenance_items.append({
                'priority': 1,
                'message': f"{name}: CRITICAL - Immediate inspection required"
            })
            
        if temp > 80:
            maintenance_items.append({
                'priority': 2,
                'message': f"{name}: High temperature {temp:.1f}C - Check cooling system"
            })
            
        if vib > 7:
            maintenance_items.append({
                'priority': 2,
                'message': f"{name}: High vibration {vib:.2f}mm/s - Check bearings and alignment"
            })
            
        if torque > 400:
            maintenance_items.append({
                'priority': 3,
                'message': f"{name}: High torque {torque:.1f}Nm - Check load and efficiency"
            })
            
        if anomalies:
            maintenance_items.append({
                'priority': 2,
                'message': f"{name}: {len(anomalies)} anomaly detected - Review alerts"
            })
            
        if status == "normal" and temp < 50 and vib < 3:
            maintenance_items.append({
                'priority': 4,
                'message': f"{name}: Operating normally - Continue regular maintenance"
            })
    
    maintenance_items.sort(key=lambda x: x['priority'])
    
    if not maintenance_items:
        suggestions += "All motors operating normally.\n"
    else:
        suggestions += "PRIORITY ACTIONS:\n\n"
        for item in maintenance_items[:5]:
            suggestions += f"{item['message']}\n"
        
        suggestions += "\nRECOMMENDED ACTIONS:\n\n"
        suggestions += "1. Increase inspection frequency for warning motors\n"
        suggestions += "2. Schedule bearing replacement if vibration exceeds 8mm/s\n"
        suggestions += "3. Check coolant levels if temperature exceeds 85C\n"
        suggestions += "4. Verify load distribution and motor alignment\n"
        suggestions += "5. Plan preventive maintenance during off-peak hours\n"
    
    return suggestions


def get_detailed_motor_report(motor_rows, motor_name=None):
    """Get detailed report for specific motor or all motors"""
    report = "DETAILED MOTOR ANALYSIS\n\n"
    
    found = False
    
    for row in motor_rows:
        motor_id = row[0]
        name = row[1]
        
        if motor_name and motor_name.lower() not in name.lower():
            continue
        
        found = True
        location = row[2]
        motor_type = row[3]
        status = row[4]
        
        readings = get_motor_readings(motor_id, hours=24)
        anomalies = get_motor_anomalies(motor_id)
        
        report += f"Motor: {name}\n"
        report += f"Location: {location}\n"
        report += f"Type: {motor_type}\n"
        report += f"Status: {status.upper()}\n\n"
        
        if readings:
            temps = [r[1] for r in readings]
            vibs = [r[2] for r in readings]
            torques = [r[3] for r in readings]
            
            report += "TEMPERATURE (24 hours):\n"
            report += f"  Minimum: {min(temps):.1f}C\n"
            report += f"  Average: {sum(temps)/len(temps):.1f}C\n"
            report += f"  Maximum: {max(temps):.1f}C\n\n"
            
            report += "VIBRATION (24 hours):\n"
            report += f"  Minimum: {min(vibs):.2f} mm/s\n"
            report += f"  Average: {sum(vibs)/len(vibs):.2f} mm/s\n"
            report += f"  Maximum: {max(vibs):.2f} mm/s\n\n"
            
            report += "TORQUE (24 hours):\n"
            report += f"  Minimum: {min(torques):.1f} Nm\n"
            report += f"  Average: {sum(torques)/len(torques):.1f} Nm\n"
            report += f"  Maximum: {max(torques):.1f} Nm\n\n"
        
        if anomalies:
            report += f"DETECTED ANOMALIES: {len(anomalies)}\n"
            for anom in anomalies:
                anom_type = anom[2]
                severity = anom[3]
                report += f"  {anom_type} ({severity})\n"
            report += "\n"
        else:
            report += "No anomalies detected.\n\n"
        
        report += "\n\n"
    
    if motor_name and not found:
        report = f"No motor found matching: {motor_name}\n"
    
    return report


def format_help_message():
    """Format help message for readability"""
    help_text = "COMMANDS\n"
    help_text += "1. health - System health score\n"
    help_text += "2. reports - All motors details\n"
    help_text += "3. reports Motor A-101 - One motor details\n"
    help_text += "4. maintenance - What to fix\n"
    help_text += "5. all motors - List all motors\n"
    help_text += "6. problems - What is wrong\n"
    help_text += "7. help - Show this"
    
    return help_text


@chatbot_bp.route("/chatbot/message", methods=["POST"])
def chatbot():
    data = request.json
    user_message = data.get("message", "").lower().strip()
    
    motor_rows = get_all_motors()
    motor_data = []
    for row in motor_rows:
        motor_data.append({
            "id": row[0],
            "name": row[1],
            "location": row[2],
            "type": row[3],
            "status": row[4],
        })

    if not motor_data:
        return jsonify({"message": "Motor data unavailable."})

    critical = []
    warning = []
    normal = []

    for m in motor_data:
        status = m.get("status", "normal")
        
        if status == "critical":
            critical.append(m)
        elif status == "warning":
            warning.append(m)
        else:
            normal.append(m)

    health_score = 100 - (len(critical) * 20) - (len(warning) * 10)
    health_score = max(0, health_score)

    reply = ""

    # Number shortcuts
    if user_message == "1":
        user_message = "health"
    elif user_message == "2":
        user_message = "reports"
    elif user_message == "3":
        user_message = "reports"
    elif user_message == "4":
        user_message = "maintenance"
    elif user_message == "5":
        user_message = "all motors"
    elif user_message == "6":
        user_message = "problems"
    elif user_message == "7":
        user_message = "help"

    if any(word in user_message for word in ["hi", "hello", "hey", "start", "begin"]):
        reply = "Industrial Motor Monitoring System\n\n"
        reply += "Type 'help' for available commands"

    elif "health" in user_message:
        reply = "SYSTEM HEALTH REPORT\n\n"
        reply += f"Overall Health Score: {health_score}/100\n\n"
        reply += f"Critical Motors: {len(critical)}\n"
        reply += f"Warning Motors: {len(warning)}\n"
        reply += f"Normal Motors: {len(normal)}\n\n"
        reply += "Type 'reports' for detailed analysis\n"
        reply += "Type 'maintenance' for recommendations"

    elif "report" in user_message and "motor a-101" in user_message:
        motor_name = "Motor A-101"
        reply = get_detailed_motor_report(motor_rows, motor_name)

    elif "report" in user_message:
        # Check if asking for specific motor
        motor_name = None
        for motor in motor_rows:
            if motor[1].lower() in user_message:
                motor_name = motor[1]
                break
        
        reply = get_detailed_motor_report(motor_rows, motor_name)

    elif "maintenance" in user_message or "suggest" in user_message:
        reply = get_maintenance_suggestions(motor_rows)

    elif "all motors" in user_message or "fleet" in user_message or "summary" in user_message:
        reply = get_motor_status_summary(motor_rows)

    elif "problem" in user_message or "root cause" in user_message or "analysis" in user_message or "what is wrong" in user_message or "what's wrong" in user_message:
        reply = "ROOT CAUSE ANALYSIS\n\n"
        
        # Get real ML-detected anomalies
        from database.motor_db_service import get_all_alerts
        real_anomalies = get_all_alerts()
        
        if real_anomalies:
            reply += "DETECTED ISSUES (ML-based):\n\n"
            for anomaly in real_anomalies[:5]:  # Show top 5 issues
                alert_id = anomaly[0]
                motor_name = anomaly[2]
                severity = anomaly[3]
                alert_type = anomaly[4]
                timestamp = anomaly[5]
                
                reply += f"Motor: {motor_name}\n"
                reply += f"Issue: {alert_type}\n"
                reply += f"Severity: {severity}\n"
                reply += f"Detected: {timestamp}\n\n"
            
            reply += "RECOMMENDED ACTIONS:\n\n"
            reply += "1. Review detailed motor reports\n"
            reply += "2. Schedule maintenance for warning motors\n"
            reply += "3. Immediate inspection for critical alerts\n"
            reply += "4. Check bearing and alignment for vibration issues\n"
            reply += "5. Verify cooling system for temperature issues\n"
        elif critical:
            # Fallback to critical motors if no anomalies
            for m in critical:
                readings = get_motor_readings(m['id'], hours=24)
                if readings:
                    latest = readings[-1]
                    temp = latest[1]
                    vib = latest[2]
                    torque = latest[3]
                    
                    reply += f"Motor: {m.get('name', 'Unknown')}\n"
                    reply += f"Status: CRITICAL\n\n"
                    
                    if temp > 85:
                        reply += "Issue: High Temperature\n"
                        reply += "  Causes: Cooling system failure, high ambient temperature\n"
                        reply += "  Action: Inspect cooling fan, check coolant levels\n\n"
                    
                    if vib > 8:
                        reply += "Issue: High Vibration\n"
                        reply += "  Causes: Bearing wear, misalignment, imbalance\n"
                        reply += "  Action: Check bearing condition, perform alignment check\n\n"
                    
                    if torque > 400:
                        reply += "Issue: High Torque\n"
                        reply += "  Causes: Overload, mechanical resistance\n"
                        reply += "  Action: Reduce load, check mechanical components\n\n"
                    
                    reply += "\n\n"
        else:
            reply += "All motors operating normally.\n"
            reply += "No critical issues detected.\n\n"
            reply += "Type 'maintenance' for preventive recommendations"

    elif "help" in user_message:
        reply = format_help_message()

    else:
        reply = "Type 'help' to see available commands"

    return jsonify({"message": reply})
