#!/usr/bin/env python3
"""
Test script to check 8x8 API permissions and available endpoints
"""
import os
import requests
import json
from dotenv import load_dotenv

load_dotenv()

API_KEY = os.getenv('EIGHTXEIGHT_API_KEY')
API_SECRET = os.getenv('EIGHTXEIGHT_API_SECRET')

if not API_KEY or not API_SECRET:
    print("ERROR: 8x8 API credentials not found in .env file")
    print("Make sure EIGHTXEIGHT_API_KEY and EIGHTXEIGHT_API_SECRET are set")
    exit(1)

print(f"Testing 8x8 API access...")
print(f"API Key: {API_KEY[:20]}...")
print(f"API Secret: {API_SECRET[:20]}...")
print("-" * 50)

# Common 8x8 API endpoints to test
BASE_URLS = [
    "https://api.8x8.com",
    "https://api.contactcenter.8x8.com",
    "https://vcc-api.8x8.com",
    "https://platform.8x8.com/api"
]

ENDPOINTS_TO_TEST = [
    "/v1/users",
    "/v1/accounts", 
    "/v1/calls",
    "/v1/reports",
    "/v1/analytics",
    "/v1/agents",
    "/v1/queues",
    "/v1/campaigns",
    "/v2/calls",
    "/v2/reports",
    "/auth/token",
    "/health"
]

def test_endpoint(base_url, endpoint, auth_method="basic"):
    """Test a single API endpoint with different authentication methods"""
    url = f"{base_url}{endpoint}"
    
    try:
        if auth_method == "basic":
            response = requests.get(url, auth=(API_KEY, API_SECRET), timeout=10)
        elif auth_method == "bearer":
            headers = {"Authorization": f"Bearer {API_KEY}"}
            response = requests.get(url, headers=headers, timeout=10)
        elif auth_method == "api_key":
            headers = {"X-API-Key": API_KEY, "X-API-Secret": API_SECRET}
            response = requests.get(url, headers=headers, timeout=10)
        
        print(f"  {endpoint}: {response.status_code} - {response.reason}")
        
        if response.status_code == 200:
            try:
                data = response.json()
                print(f"    ✅ Success! Response keys: {list(data.keys()) if isinstance(data, dict) else 'Not JSON dict'}")
                return True, data
            except:
                print(f"    ✅ Success! Response length: {len(response.text)} chars")
                return True, response.text
        elif response.status_code == 401:
            print(f"    ❌ Authentication failed")
        elif response.status_code == 403:
            print(f"    ❌ Access forbidden - insufficient permissions")
        elif response.status_code == 404:
            print(f"    ❓ Endpoint not found")
        else:
            print(f"    ❓ Other response: {response.text[:100]}...")
            
    except requests.exceptions.RequestException as e:
        print(f"  {endpoint}: ❌ Connection error - {str(e)}")
    
    return False, None

def main():
    successful_endpoints = []
    
    for base_url in BASE_URLS:
        print(f"\nTesting base URL: {base_url}")
        print("=" * 60)
        
        for endpoint in ENDPOINTS_TO_TEST:
            # Test with basic auth first
            success, data = test_endpoint(base_url, endpoint, "basic")
            if success:
                successful_endpoints.append(f"{base_url}{endpoint}")
                continue
                
            # Try bearer token if basic fails
            success, data = test_endpoint(base_url, endpoint, "bearer")
            if success:
                successful_endpoints.append(f"{base_url}{endpoint}")
                continue
                
            # Try API key headers
            success, data = test_endpoint(base_url, endpoint, "api_key")
            if success:
                successful_endpoints.append(f"{base_url}{endpoint}")
    
    print("\n" + "=" * 60)
    print("SUMMARY")
    print("=" * 60)
    
    if successful_endpoints:
        print(f"✅ Found {len(successful_endpoints)} accessible endpoint(s):")
        for endpoint in successful_endpoints:
            print(f"  - {endpoint}")
    else:
        print("❌ No accessible endpoints found")
        print("This could mean:")
        print("  - API keys are invalid")
        print("  - Wrong base URLs")
        print("  - Different authentication method required")
        print("  - API requires additional setup/activation")
    
    print("\nNext steps:")
    print("1. Check 8x8 documentation for correct API base URL")
    print("2. Verify API key activation status in 8x8 dashboard")
    print("3. Check if additional authentication steps are required")

if __name__ == "__main__":
    main()