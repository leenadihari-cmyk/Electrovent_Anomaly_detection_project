from flask import Flask
from flask_cors import CORS

from routes.dashboard import dashboard_bp
from routes.auth import auth_bp
from routes.health import health_bp
from routes.api import api_bp
from routes.charts import charts_bp
from routes.chatbot import chatbot_bp
from routes.predict import predict_bp
from routes.motors import motors_bp
from database.motor_db_service import init_motor_db, seed_motors, seed_readings, seed_anomalies, seed_alerts
from services.ml_service import start_ml_background_service

def create_app():
    app = Flask(__name__)
    app.secret_key = "ev_secret_key"

    CORS(app)

    app.register_blueprint(auth_bp, url_prefix="/api")
    app.register_blueprint(dashboard_bp, url_prefix="/api")
    app.register_blueprint(health_bp, url_prefix="/api")
    app.register_blueprint(api_bp, url_prefix="/api")
    app.register_blueprint(charts_bp, url_prefix="/api")
    app.register_blueprint(chatbot_bp, url_prefix="/api")
    app.register_blueprint(predict_bp, url_prefix="/api")
    app.register_blueprint(motors_bp, url_prefix="/api")

    # Initialize motor database
    with app.app_context():
        init_motor_db()
        seed_motors()
        seed_readings()
        seed_anomalies()
        seed_alerts()
        
        # Start ML background monitoring service
        print("\n" + "="*70)
        print("STARTING ML BACKGROUND SERVICE")
        print("="*70)
        start_ml_background_service()

    return app

app = create_app()

if __name__ == "__main__":
    app.run(host="127.0.0.1", port=5000, debug=True)