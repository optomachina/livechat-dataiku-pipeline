#!/usr/bin/env python3
"""
Check Chats Summary - LiveChat API Test
This script checks the chats_summary field in the API response
"""

import os
import requests
import json
from datetime import datetime, timedelta
from dotenv import load_dotenv

# Load environment variables from .env file
load_dotenv()

def check_chats_summary():
    print("🔍 Checking LiveChat Chats Summary")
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
    
    # Make request
    payload = {"limit": 10}
    
    response = requests.post(
        "https://api.livechatinc.com/v3.5/agent/action/list_chats",
        headers=headers,
        json=payload
    )
    
    if response.status_code == 200:
        data = response.json()
        
        print(f"📊 Response structure:")
        print(f"   Keys: {list(data.keys())}")
        print(f"   Total found: {data.get('found_chats')}")
        print(f"   Next page: {data.get('next_page_id') is not None}")
        
        # Check chats_summary
        chats_summary = data.get('chats_summary', [])
        print(f"   Chats summary count: {len(chats_summary)}")
        
        if chats_summary:
            print(f"\n📋 First chat summary:")
            print(json.dumps(chats_summary[0], indent=2))
            
            # Extract agents from chats_summary
            agents = {}
            for chat in chats_summary:
                users = chat.get('users', [])
                for user in users:
                    if user.get('type') == 'agent':
                        agent_id = user.get('id')
                        if agent_id not in agents:
                            agents[agent_id] = {
                                'id': agent_id,
                                'name': user.get('name'),
                                'email': user.get('email'),
                                'country': user.get('present', {}).get('country', 'Unknown') if isinstance(user.get('present'), dict) else 'Unknown',
                                'avatar': user.get('avatar', ''),
                                'visibility': user.get('visibility', ''),
                                'present': user.get('present', False)
                            }
            
            print(f"\n👥 Agents found in chats_summary:")
            print(f"   Total unique agents: {len(agents)}")
            
            # Group by country
            agents_by_country = {}
            for agent in agents.values():
                country = agent['country']
                if country not in agents_by_country:
                    agents_by_country[country] = []
                agents_by_country[country].append(agent)
            
            print(f"\n📊 Agents by country:")
            for country, country_agents in sorted(agents_by_country.items()):
                print(f"   {country}: {len(country_agents)} agents")
                for agent in country_agents:
                    print(f"     - {agent['name']} ({agent['email']})")
            
            # Check for US agents specifically
            us_agents = agents_by_country.get('US', [])
            if us_agents:
                print(f"\n🇺🇸 US Agents found:")
                for agent in us_agents:
                    print(f"   - {agent['name']} ({agent['email']})")
            else:
                print(f"\n❌ No US agents found")
                print(f"   Available countries: {list(agents_by_country.keys())}")
        else:
            print(f"\n❌ No chats_summary data found")
            print(f"Full response:")
            print(json.dumps(data, indent=2))
    else:
        print(f"❌ Error: {response.status_code} - {response.text}")

if __name__ == "__main__":
    check_chats_summary()
