#!/usr/bin/env python
"""Detailed test to find which chat query is failing"""
import json
import requests
import traceback

BASE_URL = "http://localhost:8000"

tests = [
    ("Greeting", {"tenant_id": "default-tenant", "user_id": "user-1", "message": "Hello!"}),
    ("HR Query", {"tenant_id": "default-tenant", "user_id": "user-2", "message": "Who is HR?"}),
    ("Support Issue", {"tenant_id": "default-tenant", "user_id": "user-3", "message": "I have a bug"}),
    ("Billing Query", {"tenant_id": "default-tenant", "user_id": "user-4", "message": "I need a refund"}),
    ("General Query", {"tenant_id": "default-tenant", "user_id": "user-5", "message": "What's your service?"}),
]

def test_all():
    """Test all scenarios"""
    for test_name, payload in tests:
        try:
            print(f"\n{'='*60}")
            print(f"Test: {test_name}")
            print(f"{'='*60}")
            print(f"Message: {payload['message']}")
            
            response = requests.post(
                f"{BASE_URL}/api/chat/send",
                json=payload,
                headers={"Content-Type": "application/json"},
                timeout=10
            )
            
            print(f"Status: {response.status_code}")
            
            if response.status_code == 200:
                data = response.json()
                print(f"✓ SUCCESS")
                print(f"  Intent: {data.get('intent')}")
                print(f"  Priority: {data.get('priority')}")
                print(f"  Response: {data.get('ai_response', 'ERROR')[:70]}...")
                if data.get('ai_response') == 'ERROR' or data.get('ai_response') is None:
                    print(f"  ⚠️ EMPTY RESPONSE!")
                    print(f"  Full Response: {json.dumps(data, indent=2)}")
            else:
                print(f"✗ FAILED - Status {response.status_code}")
                print(f"Response: {response.text}")
                
        except Exception as e:
            print(f"✗ ERROR: {e}")
            traceback.print_exc()

if __name__ == "__main__":
    print("Testing Chat API with detailed logging...")
    test_all()
