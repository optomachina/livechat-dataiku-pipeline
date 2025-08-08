#!/usr/bin/env python3
"""
Check Conversations - LiveChat API Test
This script checks what's happening with the conversation endpoint
"""

import os
import requests
import json
from datetime import datetime, timedelta
from dotenv import load_dotenv

# Load environment variables from .env file
load_dotenv()

def check_conversations():
    print("🔍 Checking LiveChat Conversations")
    print("=" * 50)
    
    # Setup
    token = os.getenv('LIVECHAT_ACCESS_TOKEN')
    account_id = os.getenv('LIVECHAT_ACCOUNT_ID')
    base64_token = os.getenv('LIVECHAT_BASE64_TOKEN')
    
    if not all([token, account_id]):
        print("❌ Missing environment variables")
        return
    
    # Headers
    headers = {
        'Authorization': f'Basic {base64_token}',
        'Content-Type': 'application/json'
    }
    
    # Test different payloads
    test_payloads = [
        {"limit": 10},
        {"limit": 25},
        {"limit": 50},
        {"limit": 10, "filters": {}},
        {"limit": 10, "sort_order": "desc"},
        {"limit": 10, "sort_order": "asc"}
    ]
    
    for i, payload in enumerate(test_payloads):
        print(f"\n🔍 Test {i+1}: {payload}")
        
        response = requests.post(
            "https://api.livechatinc.com/v3.5/agent/action/list_chats",
            headers=headers,
            json=payload
        )
        
        print(f"   Status: {response.status_code}")
        
        if response.status_code == 200:
            data = response.json()
            conversations = data.get('chats', [])
            next_page = data.get('next_page_id')
            total = data.get('found_chats', 'Unknown')
            
            print(f"   Conversations: {len(conversations)}")
            print(f"   Next page: {next_page is not None}")
            print(f"   Total found: {total}")
            
            if conversations:
                print(f"   ✅ Success! Found conversations")
                print(f"   Sample conversation ID: {conversations[0].get('id')}")
                break
            else:
                print(f"   ❌ No conversations in response")
                if 'error' in data:
                    print(f"   Error: {data['error']}")
        else:
            print(f"   ❌ Error: {response.text[:100]}...")
    
    # If we found conversations, show the structure
    if response.status_code == 200:
        data = response.json()
        conversations = data.get('chats', [])
        
        if conversations:
            print(f"\n📋 Full response structure:")
            print(json.dumps(data, indent=2))
        else:
            print(f"\n❌ Still no conversations found")
            print(f"Response keys: {list(data.keys())}")

if __name__ == "__main__":
    check_conversations()
