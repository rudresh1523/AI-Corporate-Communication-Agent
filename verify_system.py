#!/usr/bin/env python
"""
Comprehensive Verification Script for AI Corporate Communication Agent
Tests all major systems and provides a detailed report
"""
import requests
import json
import sys
import time
from datetime import datetime

BASE_URL = "http://localhost:8000"
TESTS = []

class TestResult:
    def __init__(self, name, status, message="", duration=0):
        self.name = name
        self.status = status
        self.message = message
        self.duration = duration
    
    def __str__(self):
        status_icon = "[PASS]" if self.status else "[FAIL]"
        return f"{status_icon} {self.name} ({self.duration:.2f}s) {self.message}"

def test_system():
    """Run comprehensive system tests"""
    global TESTS
    
    print("=" * 70)
    print("AI Corporate Communication Agent - Comprehensive Verification")
    print("=" * 70)
    print(f"Testing at: {BASE_URL}")
    print(f"Timestamp: {datetime.now().isoformat()}")
    print("=" * 70)
    print()
    
    # Test 1: Health Check
    print("Running tests...\n")
    start = time.time()
    try:
        response = requests.get(f"{BASE_URL}/api/health", timeout=5)
        duration = time.time() - start
        test = TestResult(
            "Health Check Endpoint",
            response.status_code == 200,
            f"Status: {response.status_code}",
            duration
        )
        TESTS.append(test)
        print(test)
    except Exception as e:
        test = TestResult("Health Check Endpoint", False, str(e))
        TESTS.append(test)
        print(test)
        return False
    
    # Test 2: Send Message
    start = time.time()
    try:
        payload = {
            "tenant_id": "default-tenant",
            "user_id": "test-user-verify",
            "message": "Test message"
        }
        response = requests.post(f"{BASE_URL}/api/chat/send", json=payload, timeout=10)
        duration = time.time() - start
        success = response.status_code == 200 and "chat_id" in response.json()
        test = TestResult(
            "Send Message & Get AI Response",
            success,
            f"Status: {response.status_code}, Intent: {response.json().get('intent', 'N/A')}",
            duration
        )
        TESTS.append(test)
        print(test)
    except Exception as e:
        test = TestResult("Send Message & Get AI Response", False, str(e))
        TESTS.append(test)
        print(test)
    
    # Test 3: Chat History
    start = time.time()
    try:
        response = requests.get(
            f"{BASE_URL}/api/chat/history/test-user-verify?tenant_id=default-tenant",
            timeout=5
        )
        duration = time.time() - start
        success = response.status_code == 200 and "chats" in response.json()
        test = TestResult(
            "Retrieve Chat History",
            success,
            f"Status: {response.status_code}, Chats: {len(response.json().get('chats', []))}",
            duration
        )
        TESTS.append(test)
        print(test)
    except Exception as e:
        test = TestResult("Retrieve Chat History", False, str(e))
        TESTS.append(test)
        print(test)
    
    # Test 4: Smart Replies
    start = time.time()
    try:
        payload = {
            "chat_id": "test-chat-id",
            "message": "Can you help me?"
        }
        response = requests.post(f"{BASE_URL}/api/chat/suggest-replies", json=payload, timeout=10)
        duration = time.time() - start
        success = response.status_code == 200 and "replies" in response.json()
        test = TestResult(
            "Generate Smart Replies",
            success,
            f"Status: {response.status_code}",
            duration
        )
        TESTS.append(test)
        print(test)
    except Exception as e:
        test = TestResult("Generate Smart Replies", False, str(e))
        TESTS.append(test)
        print(test)
    
    # Test 5: Email Draft Generation
    start = time.time()
    try:
        payload = {
            "tenant_id": "default-tenant",
            "from_user_id": "test-user-verify",
            "recipient": "test@example.com",
            "purpose": "Test email",
            "key_points": ["Point 1", "Point 2"],
            "email_type": "general"
        }
        response = requests.post(f"{BASE_URL}/api/email/draft", json=payload, timeout=10)
        duration = time.time() - start
        success = response.status_code == 200 and "email_id" in response.json()
        test = TestResult(
            "Generate Email Draft",
            success,
            f"Status: {response.status_code}",
            duration
        )
        TESTS.append(test)
        print(test)
    except Exception as e:
        test = TestResult("Generate Email Draft", False, str(e))
        TESTS.append(test)
        print(test)
    
    # Test 6: Get Drafts
    start = time.time()
    try:
        response = requests.get(
            f"{BASE_URL}/api/email/drafts?tenant_id=default-tenant",
            timeout=5
        )
        duration = time.time() - start
        success = response.status_code == 200 and "drafts" in response.json()
        test = TestResult(
            "Retrieve Email Drafts",
            success,
            f"Status: {response.status_code}, Drafts: {len(response.json().get('drafts', []))}",
            duration
        )
        TESTS.append(test)
        print(test)
    except Exception as e:
        test = TestResult("Retrieve Email Drafts", False, str(e))
        TESTS.append(test)
        print(test)
    
    # Test 7: Dashboard Statistics
    start = time.time()
    try:
        response = requests.get(
            f"{BASE_URL}/api/admin/dashboard?tenant_id=default-tenant",
            timeout=5
        )
        duration = time.time() - start
        success = response.status_code == 200
        data = response.json()
        stats = f"Chats: {data.get('total_chats')}, Escalations: {data.get('pending_escalations')}, Emails: {data.get('sent_emails')}"
        test = TestResult(
            "Dashboard Statistics",
            success,
            f"Status: {response.status_code}, {stats}",
            duration
        )
        TESTS.append(test)
        print(test)
    except Exception as e:
        test = TestResult("Dashboard Statistics", False, str(e))
        TESTS.append(test)
        print(test)
    
    # Test 8: Get Escalations
    start = time.time()
    try:
        response = requests.get(
            f"{BASE_URL}/api/admin/escalations?tenant_id=default-tenant&resolved=false",
            timeout=5
        )
        duration = time.time() - start
        success = response.status_code == 200 and "escalations" in response.json()
        test = TestResult(
            "Retrieve Escalations",
            success,
            f"Status: {response.status_code}, Count: {len(response.json().get('escalations', []))}",
            duration
        )
        TESTS.append(test)
        print(test)
    except Exception as e:
        test = TestResult("Retrieve Escalations", False, str(e))
        TESTS.append(test)
        print(test)
    
    # Test 9: Get Workflows
    start = time.time()
    try:
        response = requests.get(
            f"{BASE_URL}/api/workflow/workflows?tenant_id=default-tenant",
            timeout=5
        )
        duration = time.time() - start
        success = response.status_code == 200 and "workflows" in response.json()
        test = TestResult(
            "Retrieve Workflows",
            success,
            f"Status: {response.status_code}, Count: {len(response.json().get('workflows', []))}",
            duration
        )
        TESTS.append(test)
        print(test)
    except Exception as e:
        test = TestResult("Retrieve Workflows", False, str(e))
        TESTS.append(test)
        print(test)
    
    # Test 10: Get Users
    start = time.time()
    try:
        response = requests.get(
            f"{BASE_URL}/api/admin/users?tenant_id=default-tenant",
            timeout=5
        )
        duration = time.time() - start
        success = response.status_code == 200 and "users" in response.json()
        test = TestResult(
            "Retrieve Users",
            success,
            f"Status: {response.status_code}, Count: {len(response.json().get('users', []))}",
            duration
        )
        TESTS.append(test)
        print(test)
    except Exception as e:
        test = TestResult("Retrieve Users", False, str(e))
        TESTS.append(test)
        print(test)
    
    return True

def print_summary():
    """Print test summary"""
    print()
    print("=" * 70)
    print("TEST SUMMARY")
    print("=" * 70)
    
    total = len(TESTS)
    passed = sum(1 for t in TESTS if t.status)
    failed = total - passed
    
    print(f"\nTotal Tests: {total}")
    print(f"Passed: {passed}")
    print(f"Failed: {failed}")
    print(f"Success Rate: {(passed/total*100):.1f}%")
    
    total_time = sum(t.duration for t in TESTS)
    print(f"Total Time: {total_time:.2f}s")
    
    print("\n" + "=" * 70)
    print("DETAILED RESULTS")
    print("=" * 70)
    for test in TESTS:
        print(str(test))
    
    print("\n" + "=" * 70)
    if passed == total:
        print("STATUS: [ALL SYSTEMS GO] ✓")
    else:
        print(f"STATUS: [PARTIAL FAILURE] {failed} test(s) failed")
    print("=" * 70)
    
    return passed == total

def print_system_info():
    """Print system information"""
    print("\n" + "=" * 70)
    print("SYSTEM INFORMATION")
    print("=" * 70)
    print(f"API Endpoint: {BASE_URL}")
    print(f"Frontend URL: http://localhost:5173")
    print(f"Swagger UI: {BASE_URL}/docs")
    print(f"Database: ./database/app.db")
    print("\nDocumentation:")
    print("  - README.md: Full feature documentation")
    print("  - SETUP.md: Detailed setup guide")
    print("  - BUILD_COMPLETE.md: Build summary")
    print("=" * 70)

if __name__ == "__main__":
    try:
        test_system()
        success = print_summary()
        print_system_info()
        sys.exit(0 if success else 1)
    except KeyboardInterrupt:
        print("\n\nTests interrupted by user")
        sys.exit(1)
    except Exception as e:
        print(f"\nFatal error: {e}")
        sys.exit(1)
