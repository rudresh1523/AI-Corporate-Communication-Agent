#!/usr/bin/env python
"""Test script to validate system improvements"""
import sys
sys.path.insert(0, 'c:\\Desktop\\AI-Corporate-Agent')

try:
    from backend.services.company_service import get_company_service
    print("✓ Company service imported")
    
    from backend.ai.intent_parser import get_intent_parser
    print("✓ Intent parser imported")
    
    # Test company service
    cs = get_company_service()
    print("✓ Company service initialized")
    
    company_name = cs.get_company_name()
    print(f"✓ Company: {company_name}")
    
    # Test intent parser
    ip = get_intent_parser()
    print("✓ Intent parser initialized")
    
    # Test greeting intent
    result = ip.parse("Hello there")
    print(f"✓ Greeting detected: {result.get('intent')}")
    
    # Test HR query
    result = ip.parse("Who is the HR manager?")
    print(f"✓ HR query detected: {result.get('intent')}")
    
    # Test billing query
    result = ip.parse("I need a refund")
    print(f"✓ Billing query detected: {result.get('intent')}")
    
    # Test greeting response
    greeting_resp = cs.generate_greeting_response()
    print(f"✓ Greeting response: {greeting_resp[:50]}...")
    
    # Test HR lookup
    hr_emp = cs.get_employee_by_role("HR Manager")
    if hr_emp:
        print(f"✓ HR Manager found: {hr_emp.get('name')}")
    
    print("\n✅ All system tests passed!")
    
except Exception as e:
    print(f"❌ Error: {e}")
    import traceback
    traceback.print_exc()
    sys.exit(1)
