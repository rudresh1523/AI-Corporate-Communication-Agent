#!/usr/bin/env python
"""API Test Suite for AI Corporate Agent"""
import json
import time
import requests
from typing import Dict

BASE_URL = "http://localhost:8000"
HEADERS = {"Content-Type": "application/json"}

def test_health_check():
    """Test health endpoint"""
    try:
        response = requests.get(f"{BASE_URL}/api/health", timeout=5)
        if response.status_code == 200:
            data = response.json()
            print(f"✓ Health Check: {data.get('status')}")
            return True
        else:
            print(f"✗ Health Check failed: {response.status_code}")
            return False
    except Exception as e:
        print(f"✗ Health Check error: {e}")
        return False

def test_greeting():
    """Test greeting message"""
    try:
        payload = {
            "tenant_id": "default-tenant",
            "user_id": "user-001",
            "message": "Hello!"
        }
        response = requests.post(f"{BASE_URL}/api/chat/send", json=payload, headers=HEADERS, timeout=10)
        if response.status_code == 200:
            data = response.json()
            print(f"✓ Greeting Test:")
            print(f"  - Intent: {data.get('intent')}")
            print(f"  - Response: {data.get('ai_response')[:60]}...")
            return True
        else:
            print(f"✗ Greeting test failed: {response.status_code}")
            return False
    except Exception as e:
        print(f"✗ Greeting test error: {e}")
        return False

def test_hr_query():
    """Test HR query"""
    try:
        payload = {
            "tenant_id": "default-tenant",
            "user_id": "user-002",
            "message": "Who is the HR manager?"
        }
        response = requests.post(f"{BASE_URL}/api/chat/send", json=payload, headers=HEADERS, timeout=10)
        if response.status_code == 200:
            data = response.json()
            print(f"✓ HR Query Test:")
            print(f"  - Intent: {data.get('intent')}")
            print(f"  - Escalation: {data.get('should_escalate')}")
            print(f"  - Response: {data.get('ai_response')[:60]}...")
            return True
        else:
            print(f"✗ HR query test failed: {response.status_code}")
            return False
    except Exception as e:
        print(f"✗ HR query test error: {e}")
        return False

def test_support_issue():
    """Test support issue"""
    try:
        payload = {
            "tenant_id": "default-tenant",
            "user_id": "user-003",
            "message": "I have a critical bug in the system"
        }
        response = requests.post(f"{BASE_URL}/api/chat/send", json=payload, headers=HEADERS, timeout=10)
        if response.status_code == 200:
            data = response.json()
            print(f"✓ Support Issue Test:")
            print(f"  - Intent: {data.get('intent')}")
            print(f"  - Priority: {data.get('priority')}")
            print(f"  - Response: {data.get('ai_response')[:60]}...")
            return True
        else:
            print(f"✗ Support issue test failed: {response.status_code}")
            return False
    except Exception as e:
        print(f"✗ Support issue test error: {e}")
        return False

def test_billing_issue():
    """Test billing/refund query"""
    try:
        payload = {
            "tenant_id": "default-tenant",
            "user_id": "user-004",
            "message": "I need a refund for my subscription"
        }
        response = requests.post(f"{BASE_URL}/api/chat/send", json=payload, headers=HEADERS, timeout=10)
        if response.status_code == 200:
            data = response.json()
            print(f"✓ Billing Query Test:")
            print(f"  - Intent: {data.get('intent')}")
            print(f"  - Priority: {data.get('priority')}")
            print(f"  - Response: {data.get('ai_response')[:60]}...")
            return True
        else:
            print(f"✗ Billing query test failed: {response.status_code}")
            return False
    except Exception as e:
        print(f"✗ Billing query test error: {e}")
        return False

def test_email_draft():
    """Test email draft creation"""
    try:
        payload = {
            "tenant_id": "default-tenant",
            "from_user_id": "emp-002",
            "recipient": "client@acme.com",
            "purpose": "Follow-up on your support ticket",
            "key_points": ["Issue resolved", "Testing complete", "Ready for deployment"],
            "email_type": "followup"
        }
        response = requests.post(f"{BASE_URL}/api/email/draft", json=payload, headers=HEADERS, timeout=10)
        if response.status_code == 200:
            data = response.json()
            print(f"✓ Email Draft Test:")
            print(f"  - Subject: {data.get('subject')}")
            print(f"  - Body: {data.get('body')[:60]}...")
            return True
        else:
            print(f"✗ Email draft test failed: {response.status_code}")
            return False
    except Exception as e:
        print(f"✗ Email draft test error: {e}")
        return False

def main():
    """Run all tests"""
    print("\n" + "="*60)
    print("AI CORPORATE AGENT - API TEST SUITE")
    print("="*60 + "\n")
    
    # Wait for server to be ready
    print("Waiting for server...")
    for i in range(5):
        try:
            requests.get(f"{BASE_URL}/api/health", timeout=2)
            print("Server is ready!\n")
            break
        except:
            if i < 4:
                time.sleep(1)
    
    results = []
    
    print("Running tests...\n")
    results.append(("Health Check", test_health_check()))
    print()
    results.append(("Greeting Message", test_greeting()))
    print()
    results.append(("HR Query", test_hr_query()))
    print()
    results.append(("Support Issue", test_support_issue()))
    print()
    results.append(("Billing Issue", test_billing_issue()))
    print()
    results.append(("Email Draft", test_email_draft()))
    
    print("\n" + "="*60)
    print("TEST SUMMARY")
    print("="*60)
    passed = sum(1 for _, result in results if result)
    total = len(results)
    
    for test_name, result in results:
        status = "✓ PASS" if result else "✗ FAIL"
        print(f"{status}: {test_name}")
    
    print(f"\nTotal: {passed}/{total} tests passed")
    
    if passed == total:
        print("\n✅ All tests passed! System is working correctly.")
        return 0
    else:
        print(f"\n⚠️ {total - passed} test(s) failed.")
        return 1

if __name__ == "__main__":
    try:
        exit(main())
    except KeyboardInterrupt:
        print("\nTests interrupted by user")
        exit(1)
