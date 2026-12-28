import sqlite3
from config import DB_PATH

def init_auth_db():
    """Initialize authentication tables"""
    conn = sqlite3.connect(DB_PATH)
    cursor = conn.cursor()
    
    cursor.execute("""
    CREATE TABLE IF NOT EXISTS users (
        id INTEGER PRIMARY KEY AUTOINCREMENT,
        email TEXT UNIQUE NOT NULL,
        password_hash TEXT NOT NULL,
        name TEXT,
        created_at TEXT,
        updated_at TEXT
    )
    """)
    
    conn.commit()
    conn.close()

def create_user(email, password_hash, name):
    """Create new user"""
    from datetime import datetime
    conn = sqlite3.connect(DB_PATH)
    cursor = conn.cursor()
    
    now = datetime.now().isoformat()
    
    try:
        cursor.execute("""
        INSERT INTO users (email, password_hash, name, created_at, updated_at)
        VALUES (?, ?, ?, ?, ?)
        """, (email, password_hash, name, now, now))
        
        conn.commit()
        return True
    except sqlite3.IntegrityError:
        return False
    finally:
        conn.close()

def get_user_by_email(email):
    """Get user by email"""
    conn = sqlite3.connect(DB_PATH)
    cursor = conn.cursor()
    
    cursor.execute("SELECT id, email, password_hash, name FROM users WHERE email = ?", (email,))
    user = cursor.fetchone()
    conn.close()
    
    return user

def user_exists(email):
    """Check if user exists"""
    conn = sqlite3.connect(DB_PATH)
    cursor = conn.cursor()
    
    cursor.execute("SELECT id FROM users WHERE email = ?", (email,))
    result = cursor.fetchone()
    conn.close()
    
    return result is not None
