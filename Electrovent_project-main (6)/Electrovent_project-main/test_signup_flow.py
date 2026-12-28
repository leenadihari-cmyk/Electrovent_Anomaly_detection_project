#!/usr/bin/env python
"""Simulate complete signup flow from API perspective"""

import json
import sys
import os

# Add project to path
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

from app import app
from database.auth_db_service import user_exists, init_auth_db

print("=" * 70)
print("COMPLETE SIGNUP FLOW TEST")
print("=" * 70)

# Initialize database
print("\n1. Initializing database...")
with app.app_context():
    init_auth_db()
    print("✓ Database initialized")

# Create test client
client = app.test_client()
test_email = "flowtest@example.com"
test_password = "flowpass123"
test_name = "Flow Test User"

# Clean up before test
print("\n2. Cleaning up any existing test user...")
from database.auth_db_service import user_exists
if user_exists(test_email):
    import sqlite3
    from config import DB_PATH
    conn = sqlite3.connect(DB_PATH)
    cursor = conn.cursor()
    cursor.execute("DELETE FROM users WHERE email = ?", (test_email,))
    conn.commit()
    conn.close()
    print(f"✓ Cleaned up {test_email}")
else:
    print(f"✓ No existing user to clean up")

# Test 1: Signup
print(f"\n3. Testing SIGNUP...")
print(f"   Email: {test_email}")
print(f"   Password: {test_password}")
print(f"   Name: {test_name}")

response = client.post('/api/auth/signup', 
    data=json.dumps({
        'email': test_email,
        'password': test_password,
        'name': test_name
    }),
    content_type='application/json'
)

print(f"\n   Status Code: {response.status_code}")
print(f"   Response: {response.get_json()}")

if response.status_code == 201:
    print("   ✓ SIGNUP successful")
else:
    print(f"   ✗ SIGNUP failed with {response.status_code}")
    print(f"   Response: {response.get_json()}")

# Test 2: Verify user exists in database
print(f"\n4. Verifying user in database...")
from database.auth_db_service import get_user_by_email
user = get_user_by_email(test_email)

if user:
    user_id, email, password_hash, name = user
    print(f"   ✓ User found:")
    print(f"     - ID: {user_id}")
    print(f"     - Email: {email}")
    print(f"     - Name: {name}")
    print(f"     - Password hash: {password_hash[:40]}...")
else:
    print(f"   ✗ User NOT found in database")
    sys.exit(1)

# Test 3: Try duplicate signup
print(f"\n5. Testing duplicate signup prevention...")
response = client.post('/api/auth/signup',
    data=json.dumps({
        'email': test_email,
        'password': test_password,
        'name': test_name
    }),
    content_type='application/json'
)

print(f"   Status Code: {response.status_code}")
if response.status_code == 400:
    print(f"   Response: {response.get_json()}")
    print("   ✓ Duplicate correctly rejected")
else:
    print(f"   ✗ Duplicate should be rejected but got {response.status_code}")

# Test 4: Login after signup
print(f"\n6. Testing LOGIN after signup...")
response = client.post('/api/auth/login',
    data=json.dumps({
        'email': test_email,
        'password': test_password
    }),
    content_type='application/json'
)

print(f"   Status Code: {response.status_code}")
if response.status_code == 200:
    data = response.get_json()
    token = data.get('token')
    user_data = data.get('user')
    print(f"   ✓ LOGIN successful")
    print(f"     - Token: {token[:50]}...")
    print(f"     - User: {user_data}")
else:
    print(f"   ✗ LOGIN failed with {response.status_code}")
    print(f"   Response: {response.get_json()}")

# Test 5: Verify token
if response.status_code == 200:
    print(f"\n7. Testing token verification...")
    data = response.get_json()
    token = data['token']
    
    response = client.post('/api/auth/verify',
        headers={'Authorization': f'Bearer {token}'}
    )
    
    print(f"   Status Code: {response.status_code}")
    if response.status_code == 200:
        print(f"   ✓ Token verification successful")
        print(f"   Response: {response.get_json()}")
    else:
        print(f"   ✗ Token verification failed")
        print(f"   Response: {response.get_json()}")

print("\n" + "=" * 70)
print("✓ SIGNUP FLOW TEST COMPLETE")
print("=" * 70)
print("\nIf all tests passed, signup is working correctly!")
print(f"Test user: {test_email}")
print("You can use this credentials in the frontend to test.")
