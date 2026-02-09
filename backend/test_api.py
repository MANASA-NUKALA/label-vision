"""Quick start guide - run this to test the backend"""
import requests
import json

BASE_URL = "http://localhost:8000"

def test_health():
    """Test health endpoint"""
    print("Testing health endpoint...")
    response = requests.get(f"{BASE_URL}/health")
    print(f"Status: {response.status_code}")
    print(f"Response: {response.json()}\n")
    return response.status_code == 200

def test_signup():
    """Test user signup"""
    print("Testing signup...")
    payload = {
        "email": "test@example.com",
        "username": "testuser",
        "password": "testpass123",
        "full_name": "Test User"
    }
    response = requests.post(f"{BASE_URL}/api/auth/signup", json=payload)
    print(f"Status: {response.status_code}")
    if response.status_code == 200:
        print(f"User created: {response.json()['user']['email']}\n")
        return response.json()['access_token']
    else:
        print(f"Error: {response.json()}\n")
        return None

def test_login(email, password):
    """Test user login"""
    print("Testing login...")
    payload = {
        "email": email,
        "password": password
    }
    response = requests.post(f"{BASE_URL}/api/auth/login", json=payload)
    print(f"Status: {response.status_code}")
    if response.status_code == 200:
        print(f"Login successful!\n")
        return response.json()['access_token']
    else:
        print(f"Error: {response.json()}\n")
        return None

if __name__ == "__main__":
    print("=" * 50)
    print("Label Vision API - Quick Test")
    print("=" * 50 + "\n")
    
    # Test health
    if not test_health():
        print("❌ Health check failed. Make sure the server is running!")
        exit(1)
    
    # Test signup
    token = test_signup()
    
    if token:
        print(f"✅ Access token received: {token[:20]}...\n")
    
    # Test login
    test_login("test@example.com", "testpass123")
    
    print("=" * 50)
    print("✅ Basic tests completed!")
    print("=" * 50)
