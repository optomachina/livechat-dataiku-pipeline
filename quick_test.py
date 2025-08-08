#!/usr/bin/env python3
"""
Quick Test - LiveChat API Data Inspection
This script fetches the last hour of conversations and prints the raw data to terminal
"""

import os
import requests
import json
from datetime import datetime, timedelta
from dotenv import load_dotenv

# Load environment variables from .env file
load_dotenv()

def quick_test():
    print("🚀 Quick LiveChat API Test")
    print("=" * 40)
    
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
    
    # Time range (last 24 hours to see if there's any data)
    end_date = datetime.now()
    start_date = end_date - timedelta(days=1)
    
    print(f"📅 Time range: {start_date.strftime('%Y-%m-%d %H:%M')} to {end_date.strftime('%Y-%m-%d %H:%M')}")
    
    # Payload - no time filter to see what data exists
    payload = {
        "limit": 10  # Just get 10 to see structure
    }
    
    print("🔍 Making API request...")
    
    # Make request
    response = requests.post(
        "https://api.livechatinc.com/v3.5/agent/action/list_chats",
        headers=headers,
        json=payload
    )
    
    print(f"📡 Response status: {response.status_code}")
    
    if response.status_code != 200:
        print(f"❌ Error: {response.text}")
        return
    
    # Parse response
    data = response.json()
    conversations = data.get('chats', [])
    
    print(f"✅ Found {len(conversations)} conversations")
    print(f"📄 Next page available: {data.get('next_page_id') is not None}")
    
    # Show the full response structure
    print("\n" + "="*50)
    print("📋 FULL API RESPONSE:")
    print("="*50)
    print(json.dumps(data, indent=2))
    
    if not conversations:
        print("\n❌ No conversations found")
        return
    
    # Show first conversation in detail
    print("\n" + "="*50)
    print("📋 FIRST CONVERSATION DETAILS:")
    print("="*50)
    
    first_chat = conversations[0]
    print(json.dumps(first_chat, indent=2))
    
    # Show summary of all conversations
    print("\n" + "="*50)
    print("📊 SUMMARY OF ALL CONVERSATIONS:")
    print("="*50)
    
    for i, chat in enumerate(conversations):
        print(f"\n--- Conversation {i+1} ---")
        print(f"ID: {chat.get('id')}")
        print(f"Created: {chat.get('created_at')}")
        print(f"Ended: {chat.get('ended_at')}")
        print(f"Rating: {chat.get('rating')}")
        print(f"Users: {len(chat.get('users', []))}")
        
        # Show user types
        for user in chat.get('users', []):
            user_type = user.get('type', 'unknown')
            country = user.get('present', {}).get('country', 'unknown')
            print(f"  - {user_type}: {country}")
    
    print("\n✅ Quick test completed!")

if __name__ == "__main__":
    quick_test()
