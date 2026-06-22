#!/usr/bin/env python
"""
Simple test script for AI Corporate Communication Agent API
"""
import requests
import json
import sys

BASE_URL = "http://localhost:8000"

def test_health():
    """Test health check endpoint"""
    try:
        response = requests.get(f"{BASE_URL}/api/health", timeout=5)
        print("[OK] Health Check Endpoint:")
        print(json.dumps(response.json(), indent=2))
        return response.status_code == 200
    except Exception as e:
        print(f"[ERROR] Health check failed: {e}")
        return False

def test_send_message():
    """Test sending a message"""
    try:
        payload = {
            "tenant_id": "default-tenant",
            "user_id": "user-123",
            "message": "I need help with a refund"
        }
        response = requests.post(f"{BASE_URL}/api/chat/send", json=payload, timeout=10)
        print("\n[OK] Send Message Endpoint:")
        print(json.dumps(response.json(), indent=2))
        return response.status_code == 200
    except Exception as e:
        print(f"[ERROR] Send message failed: {e}")
        return False

def test_email_draft():
    """Test creating email draft"""
    try:
        payload = {
            "tenant_id": "default-tenant",
            "from_user_id": "user-123",
            "recipient": "customer@example.com",
            "purpose": "Send meeting reminder",
            "key_points": ["Meeting at 3 PM", "Conference Room B", "Bring documents"]
        }
        response = requests.post(f"{BASE_URL}/api/email/draft", json=payload, timeout=10)
        print("\n[OK] Email Draft Endpoint:")
        print(json.dumps(response.json(), indent=2))
        return response.status_code == 200
    except Exception as e:
        print(f"[ERROR] Email draft failed: {e}")
        return False

def test_dashboard():
    """Test dashboard stats"""
    try:
        response = requests.get(f"{BASE_URL}/api/admin/dashboard?tenant_id=default-tenant", timeout=5)
        print("\n[OK] Dashboard Stats Endpoint:")
        print(json.dumps(response.json(), indent=2))
        return response.status_code == 200
    except Exception as e:
        print(f"[ERROR] Dashboard stats failed: {e}")
        return False

if __name__ == "__main__":
    print("=" * 60)
    print("AI Corporate Communication Agent - API Test Suite")
    print("=" * 60)
    
    tests = [
        ("Health Check", test_health),
        ("Send Message", test_send_message),
        ("Email Draft", test_email_draft),
        ("Dashboard Stats", test_dashboard),
    ]
    
    results = []
    for test_name, test_func in tests:
        print(f"\nTesting {test_name}...")
        try:
            result = test_func()
            results.append((test_name, result))
        except Exception as e:
            print(f"[ERROR] {test_name} test error: {e}")
            results.append((test_name, False))
    
    print("\n" + "=" * 60)
    print("TEST RESULTS:")
    print("=" * 60)
    for test_name, result in results:
        status = "[PASS]" if result else "[FAIL]"
        print(f"{status} {test_name}")
    
    total = len(results)
    passed = sum(1 for _, r in results if r)
    print(f"\nPassed: {passed}/{total}")
    
    sys.exit(0 if passed == total else 1)
