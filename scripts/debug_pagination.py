#!/usr/bin/env python3
"""
Debug Pagination - LiveChat API Test
This script debugs the pagination issue to understand why we get 0 conversations
"""

import os
import requests
import json
from datetime import datetime, timedelta
from dotenv import load_dotenv

# Load environment variables from .env file
load_dotenv()

def debug_pagination():
    print("🔍 Debugging LiveChat API Pagination")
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
    
    # First request - get initial data
    print("📄 Making first request...")
    payload = {"limit": 25}
    
    response = requests.post(
        "https://api.livechatinc.com/v3.5/agent/action/list_chats",
        headers=headers,
        json=payload
    )
    
    if response.status_code != 200:
        print(f"❌ Error: {response.status_code} - {response.text}")
        return
    
    data = response.json()
    conversations = data.get('chats', [])
    next_page_id = data.get('next_page_id')
    
    print(f"✅ First request: {len(conversations)} conversations")
    print(f"📄 Next page ID: {next_page_id}")
    print(f"📊 Total found: {data.get('found_chats', 'Unknown')}")
    
    if not next_page_id:
        print("❌ No next page available")
        return
    
    # Second request - test pagination
    print(f"\n📄 Making second request with page_id: {next_page_id[:20]}...")
    payload = {"page_id": next_page_id}
    
    response = requests.post(
        "https://api.livechatinc.com/v3.5/agent/action/list_chats",
        headers=headers,
        json=payload
    )
    
    if response.status_code != 200:
        print(f"❌ Error: {response.status_code} - {response.text}")
        return
    
    data2 = response.json()
    conversations2 = data2.get('chats', [])
    next_page_id2 = data2.get('next_page_id')
    
    print(f"✅ Second request: {len(conversations2)} conversations")
    print(f"📄 Next page ID: {next_page_id2}")
    
    # Show full response structure for debugging
    print(f"\n📋 First request response structure:")
    print(json.dumps(data, indent=2))
    
    print(f"\n📋 Second request response structure:")
    print(json.dumps(data2, indent=2))

if __name__ == "__main__":
    debug_pagination()
