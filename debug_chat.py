#!/usr/bin/env python
"""Debug script to test chat API and capture errors"""
import json
import requests
import traceback

BASE_URL = "http://localhost:8000"

def test_chat():
    """Test chat endpoint and capture error"""
    try:
        payload = {
            "tenant_id": "default-tenant",
            "user_id": "user-001",
            "message": "Hello!"
        }
        print("Sending request to /api/chat/send...")
        print(f"Payload: {json.dumps(payload, indent=2)}")
        print()
        
        response = requests.post(
            f"{BASE_URL}/api/chat/send",
            json=payload,
            headers={"Content-Type": "application/json"},
            timeout=10
        )
        
        print(f"Status Code: {response.status_code}")
        print(f"Response Headers: {dict(response.headers)}")
        print()
        
        try:
            data = response.json()
            print(f"Response JSON:")
            print(json.dumps(data, indent=2))
        except:
            print(f"Response Text:")
            print(response.text)
            
    except Exception as e:
        print(f"ERROR: {e}")
        traceback.print_exc()

if __name__ == "__main__":
    test_chat()
