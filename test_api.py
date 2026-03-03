#!/usr/bin/env python3
"""
Test script to verify frontend-backend API connection
"""

import requests
import json
import sys

BASE_URL = "http://localhost:5000"

def test_health_check():
    """Test if backend is running"""
    try:
        response = requests.get(f"{BASE_URL}/api/health")
        print("✅ Health Check:", response.json())
        return True
    except Exception as e:
        print("❌ Health Check Failed:", str(e))
        return False

def test_inquiry_submission():
    """Test inquiry form submission"""
    try:
        payload = {
            "name": "Test Student",
            "email": "test@example.com",
            "phone": "9876543210",
            "course": "BE - Computer Science Engineering",
            "message": "I'm interested in this course."
        }
        
        response = requests.post(
            f"{BASE_URL}/api/inquiry",
            json=payload,
            headers={"Content-Type": "application/json"}
        )
        
        result = response.json()
        print("✅ Inquiry Submission Response:")
        print(json.dumps(result, indent=2))
        
        if result.get('success'):
            print(f"✅ Inquiry saved with ID: {result.get('inquiry_id')}")
            return True
        else:
            print(f"❌ Error: {result.get('error')}")
            return False
            
    except Exception as e:
        print("❌ Inquiry Submission Failed:", str(e))
        return False

def test_get_announcements():
    """Test announcements retrieval"""
    try:
        response = requests.get(f"{BASE_URL}/api/announcements")
        result = response.json()
        print("✅ Announcements Retrieved:")
        print(json.dumps(result, indent=2)[:200] + "...")
        return result.get('success', False)
    except Exception as e:
        print("❌ Announcements Retrieval Failed:", str(e))
        return False

def test_get_stats():
    """Test statistics retrieval"""
    try:
        response = requests.get(f"{BASE_URL}/api/stats")
        result = response.json()
        print("✅ Statistics Retrieved:")
        print(json.dumps(result, indent=2))
        return result.get('success', False)
    except Exception as e:
        print("❌ Statistics Retrieval Failed:", str(e))
        return False

if __name__ == '__main__':
    print("=" * 60)
    print("Testing College Website Backend API")
    print("=" * 60)
    
    tests = [
        ("Health Check", test_health_check),
        ("Get Statistics", test_get_stats),
        ("Get Announcements", test_get_announcements),
        ("Submit Inquiry Form", test_inquiry_submission),
    ]
    
    passed = 0
    for test_name, test_func in tests:
        print(f"\n[Test] {test_name}")
        print("-" * 60)
        if test_func():
            passed += 1
        print()
    
    print("=" * 60)
    print(f"Tests Passed: {passed}/{len(tests)}")
    print("=" * 60)
    
    if passed == len(tests):
        print("✅ All tests passed! Frontend-Backend connection is working!")
        sys.exit(0)
    else:
        print("❌ Some tests failed. Check the errors above.")
        sys.exit(1)
