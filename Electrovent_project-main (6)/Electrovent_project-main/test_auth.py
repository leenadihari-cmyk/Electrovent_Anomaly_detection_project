#!/usr/bin/env python
"""Test authentication endpoints"""

import requests
import json
import time

BASE_URL = "http://127.0.0.1:5000/api"

def test_signup():
    print("\n1. Testing SIGNUP...")
    response = requests.post(
        f"{BASE_URL}/auth/signup",
        json={
            "email": "test@example.com",
            "password": "password123",
            "name": "Test User"
        }
    )
    print(f"Status: {response.status_code}")
    print(f"Response: {response.json()}")
    return response.json()

def test_login():
    print("\n2. Testing LOGIN...")
    response = requests.post(
        f"{BASE_URL}/auth/login",
        json={
            "email": "test@example.com",
            "password": "password123"
        }
    )
    print(f"Status: {response.status_code}")
    data = response.json()
    print(f"Response: {data}")
    
    if "token" in data:
        return data["token"]
    return None

def test_verify(token):
    print("\n3. Testing VERIFY with token...")
    headers = {"Authorization": f"Bearer {token}"}
    response = requests.post(
        f"{BASE_URL}/auth/verify",
        headers=headers
    )
    print(f"Status: {response.status_code}")
    print(f"Response: {response.json()}")

def test_invalid_login():
    print("\n4. Testing INVALID LOGIN...")
    response = requests.post(
        f"{BASE_URL}/auth/login",
        json={
            "email": "test@example.com",
            "password": "wrongpassword"
        }
    )
    print(f"Status: {response.status_code}")
    print(f"Response: {response.json()}")

def test_duplicate_signup():
    print("\n5. Testing DUPLICATE SIGNUP...")
    response = requests.post(
        f"{BASE_URL}/auth/signup",
        json={
            "email": "test@example.com",
            "password": "newpassword",
            "name": "Another User"
        }
    )
    print(f"Status: {response.status_code}")
    print(f"Response: {response.json()}")

if __name__ == "__main__":
    try:
        print("Waiting for server to be ready...")
        time.sleep(2)
        
        # Clean up any previous test data
        try:
            requests.post(f"{BASE_URL}/auth/login", json={
                "email": "test@example.com",
                "password": "password123"
            })
        except:
            pass
        
        test_signup()
        token = test_login()
        
        if token:
            test_verify(token)
        
        test_invalid_login()
        test_duplicate_signup()
        
        print("\n✓ All auth tests completed")
    except Exception as e:
        print(f"Error: {e}")
