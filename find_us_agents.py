#!/usr/bin/env python3
"""
Find US Agents - LiveChat API Test
This script fetches a larger sample to find US agent conversations
"""

import os
import requests
import json
from datetime import datetime, timedelta
from dotenv import load_dotenv

# Load environment variables from .env file
load_dotenv()

def find_us_agents():
    print("🔍 Finding US Agent Conversations")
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
    
    # Fetch multiple pages to find US agents
    all_conversations = []
    page_id = None
    page_count = 0
    max_pages = 20  # Look through 20 pages (500 conversations)
    
    while page_count < max_pages:
        page_count += 1
        print(f"📄 Fetching page {page_count}...", end=" ")
        
        if page_id:
            payload = {"page_id": page_id}
        else:
            payload = {"limit": 25}
        
        response = requests.post(
            "https://api.livechatinc.com/v3.5/agent/action/list_chats",
            headers=headers,
            json=payload
        )
        
        if response.status_code != 200:
            print(f"❌ Error: {response.status_code}")
            break
        
        data = response.json()
        conversations = data.get('chats', [])
        all_conversations.extend(conversations)
        
        print(f"✅ Found {len(conversations)} conversations (Total: {len(all_conversations)})")
        
        # Check for US agents in this batch
        us_agents_found = []
        for chat in conversations:
            users = chat.get('users', [])
            for user in users:
                if user.get('type') == 'agent':
                    country = user.get('present', {}).get('country', '')
                    if country.upper() == 'US':
                        us_agents_found.append({
                            'chat_id': chat.get('id'),
                            'agent_name': user.get('name'),
                            'agent_email': user.get('email'),
                            'country': country,
                            'created_at': chat.get('created_at')
                        })
        
        if us_agents_found:
            print(f"🇺🇸 Found {len(us_agents_found)} US agent conversations on this page!")
            for agent in us_agents_found:
                print(f"   - {agent['agent_name']} ({agent['agent_email']}) - {agent['created_at']}")
        
        next_page_id = data.get('next_page_id')
        if not next_page_id:
            print("🏁 No more pages available")
            break
        page_id = next_page_id
    
    # Summary
    print(f"\n📊 SUMMARY:")
    print(f"   Total conversations checked: {len(all_conversations)}")
    
    # Count all agents by country
    agent_countries = {}
    us_conversations = []
    
    for chat in all_conversations:
        users = chat.get('users', [])
        for user in users:
            if user.get('type') == 'agent':
                country = user.get('present', {}).get('country', 'Unknown')
                agent_countries[country] = agent_countries.get(country, 0) + 1
                
                if country.upper() == 'US':
                    us_conversations.append(chat)
    
    print(f"   Agent countries found:")
    for country, count in sorted(agent_countries.items()):
        print(f"     - {country}: {count}")
    
    print(f"   US agent conversations: {len(us_conversations)}")
    
    # Show sample US conversation if found
    if us_conversations:
        print(f"\n📋 Sample US Agent Conversation:")
        sample = us_conversations[0]
        print(json.dumps(sample, indent=2))
    else:
        print(f"\n❌ No US agent conversations found in {len(all_conversations)} conversations")
        print(f"   This might mean:")
        print(f"   - US agents use a different country code")
        print(f"   - US agents are not present in recent conversations")
        print(f"   - The country field might be stored differently")

if __name__ == "__main__":
    find_us_agents()
