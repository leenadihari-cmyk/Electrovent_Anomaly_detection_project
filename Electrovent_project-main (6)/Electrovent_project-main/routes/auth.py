from flask import Blueprint, request, jsonify
import base64
import json
from datetime import datetime, timedelta
from functools import wraps
from werkzeug.security import generate_password_hash, check_password_hash
from database.auth_db_service import create_user, get_user_by_email, user_exists, init_auth_db

auth_bp = Blueprint("auth", __name__)

# Secret key for tokens
SECRET_KEY = "electrovent_secret_key_change_in_production"
TOKEN_EXPIRY = 24  # hours

# Initialize auth database
init_auth_db()

def generate_token(user_id, email):
    """Generate simple token (base64 encoded JSON)"""
    payload = {
        'user_id': user_id,
        'email': email,
        'exp': (datetime.utcnow() + timedelta(hours=TOKEN_EXPIRY)).isoformat(),
        'iat': datetime.utcnow().isoformat()
    }
    token_json = json.dumps(payload)
    token = base64.b64encode(token_json.encode()).decode()
    return token

def verify_token(token):
    """Verify simple token"""
    try:
        token_json = base64.b64decode(token).decode()
        payload = json.loads(token_json)
        
        # Check expiry
        exp_time = datetime.fromisoformat(payload['exp'])
        if datetime.utcnow() > exp_time:
            return None
        
        return payload
    except Exception:
        return None

def token_required(f):
    """Decorator to require token"""
    @wraps(f)
    def decorated(*args, **kwargs):
        token = request.headers.get('Authorization')
        
        if not token:
            return jsonify({'error': 'Token missing'}), 401
        
        try:
            token = token.split(' ')[1]
        except IndexError:
            return jsonify({'error': 'Invalid token format'}), 401
        
        payload = verify_token(token)
        if not payload:
            return jsonify({'error': 'Invalid token'}), 401
        
        request.user = payload
        return f(*args, **kwargs)
    
    return decorated

@auth_bp.route("/auth/signup", methods=["POST"])
def signup():
    """Register new user"""
    data = request.get_json()
    
    email = data.get('email', '').strip()
    password = data.get('password', '')
    name = data.get('name', '').strip()
    
    # Validation
    if not email or not password or not name:
        return jsonify({'error': 'Email, password, and name required'}), 400
    
    if len(password) < 6:
        return jsonify({'error': 'Password must be at least 6 characters'}), 400
    
    if '@' not in email:
        return jsonify({'error': 'Invalid email'}), 400
    
    if user_exists(email):
        return jsonify({'error': 'Email already registered'}), 400
    
    # Hash password
    password_hash = generate_password_hash(password)
    
    # Create user
    if create_user(email, password_hash, name):
        return jsonify({
            'message': 'User registered successfully',
            'email': email
        }), 201
    else:
        return jsonify({'error': 'Registration failed'}), 500

@auth_bp.route("/auth/login", methods=["POST"])
def login():
    """Login user"""
    data = request.get_json()
    
    email = data.get('email', '').strip()
    password = data.get('password', '')
    
    if not email or not password:
        return jsonify({'error': 'Email and password required'}), 400
    
    # Get user
    user = get_user_by_email(email)
    
    if not user:
        return jsonify({'error': 'Invalid email or password'}), 401
    
    user_id, email_db, password_hash, name = user
    
    # Check password
    if not check_password_hash(password_hash, password):
        return jsonify({'error': 'Invalid email or password'}), 401
    
    # Generate token
    token = generate_token(user_id, email)
    
    return jsonify({
        'message': 'Login successful',
        'token': token,
        'user': {
            'email': email,
            'name': name
        }
    }), 200

@auth_bp.route("/auth/verify", methods=["POST"])
@token_required
def verify():
    """Verify token"""
    return jsonify({
        'message': 'Token valid',
        'user': request.user
    }), 200

@auth_bp.route("/auth/logout", methods=["POST"])
@token_required
def logout():
    """Logout user"""
    return jsonify({'message': 'Logout successful'}), 200

