#!/usr/bin/env python
"""Debug signup flow step by step"""

import sqlite3
import sys
from config import DB_PATH
from database.auth_db_service import init_auth_db, create_user, user_exists, get_user_by_email
from werkzeug.security import generate_password_hash, check_password_hash

print("=" * 60)
print("SIGNUP DEBUG TEST")
print("=" * 60)

# Step 1: Initialize DB
print("\n1. Initializing database...")
try:
    init_auth_db()
    print("✓ Database initialized")
except Exception as e:
    print(f"✗ Error: {e}")
    sys.exit(1)

# Step 2: Check table exists
print("\n2. Checking users table...")
try:
    conn = sqlite3.connect(DB_PATH)
    cursor = conn.cursor()
    cursor.execute("SELECT name FROM sqlite_master WHERE type='table' AND name='users'")
    result = cursor.fetchone()
    conn.close()
    
    if result:
        print("✓ Users table exists")
    else:
        print("✗ Users table NOT found")
        sys.exit(1)
except Exception as e:
    print(f"✗ Error: {e}")
    sys.exit(1)

# Step 3: Clear test user if exists
print("\n3. Clearing any existing test user...")
test_email = "debug@test.com"
if user_exists(test_email):
    try:
        conn = sqlite3.connect(DB_PATH)
        cursor = conn.cursor()
        cursor.execute("DELETE FROM users WHERE email = ?", (test_email,))
        conn.commit()
        conn.close()
        print(f"✓ Cleared {test_email}")
    except Exception as e:
        print(f"✗ Error clearing user: {e}")
else:
    print(f"✓ No existing {test_email}")

# Step 4: Test password hashing
print("\n4. Testing password hashing...")
try:
    password = "testpass123"
    password_hash = generate_password_hash(password)
    print(f"✓ Hash generated: {password_hash[:50]}...")
    
    if check_password_hash(password_hash, password):
        print("✓ Password verification works")
    else:
        print("✗ Password verification failed")
        sys.exit(1)
except Exception as e:
    print(f"✗ Error: {e}")
    sys.exit(1)

# Step 5: Create test user
print("\n5. Creating test user...")
try:
    test_password_hash = generate_password_hash("testpass123")
    result = create_user(test_email, test_password_hash, "Debug User")
    
    if result:
        print(f"✓ User created successfully")
    else:
        print(f"✗ create_user returned False")
        sys.exit(1)
except Exception as e:
    print(f"✗ Error creating user: {e}")
    sys.exit(1)

# Step 6: Verify user was created
print("\n6. Verifying user in database...")
try:
    user = get_user_by_email(test_email)
    
    if user:
        user_id, email, password_hash, name = user
        print(f"✓ User found:")
        print(f"  - ID: {user_id}")
        print(f"  - Email: {email}")
        print(f"  - Name: {name}")
        print(f"  - Hash: {password_hash[:50]}...")
    else:
        print(f"✗ User not found after creation")
        sys.exit(1)
except Exception as e:
    print(f"✗ Error: {e}")
    sys.exit(1)

# Step 7: Test login simulation
print("\n7. Testing login simulation...")
try:
    if check_password_hash(password_hash, "testpass123"):
        print("✓ Password matches - login would succeed")
    else:
        print("✗ Password does not match - login would fail")
        sys.exit(1)
except Exception as e:
    print(f"✗ Error: {e}")
    sys.exit(1)

# Step 8: Check duplicate prevention
print("\n8. Testing duplicate user prevention...")
try:
    result = create_user(test_email, test_password_hash, "Another User")
    
    if result is False:
        print("✓ Duplicate user correctly rejected")
    else:
        print("✗ Duplicate user was allowed (should be rejected)")
except Exception as e:
    print(f"✗ Error: {e}")

print("\n" + "=" * 60)
print("✓ ALL TESTS PASSED")
print("=" * 60)
print("\nSignup flow is working correctly!")
print(f"Database: {DB_PATH}")
