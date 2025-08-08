#!/usr/bin/env python3
"""
List All Agents - LiveChat API Test
This script fetches a list of all agents to understand the agent structure
"""

import os
import requests
import json
from datetime import datetime, timedelta
from dotenv import load_dotenv

# Load environment variables from .env file
load_dotenv()

def list_all_agents():
    print("👥 Listing All LiveChat Agents")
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
    
    # Try different agent endpoints
    endpoints = [
        "/agent/action/list_agents",
        "/agents",
        "/agent/action/get_agents",
        "/agent/list"
    ]
    
    for endpoint in endpoints:
        print(f"\n🔍 Trying endpoint: {endpoint}")
        
        # Try both GET and POST methods
        for method in ['GET', 'POST']:
            try:
                if method == 'GET':
                    response = requests.get(
                        f"https://api.livechatinc.com/v3.5{endpoint}",
                        headers=headers
                    )
                else:
                    response = requests.post(
                        f"https://api.livechatinc.com/v3.5{endpoint}",
                        headers=headers,
                        json={}
                    )
                
                print(f"   {method}: {response.status_code}")
                
                if response.status_code == 200:
                    data = response.json()
                    print(f"   ✅ Success! Response keys: {list(data.keys())}")
                    
                    # Try to extract agents from different possible structures
                    agents = []
                    if 'agents' in data:
                        agents = data['agents']
                    elif 'data' in data and 'agents' in data['data']:
                        agents = data['data']['agents']
                    elif isinstance(data, list):
                        agents = data
                    
                    if agents:
                        print(f"   👥 Found {len(agents)} agents")
                        for i, agent in enumerate(agents[:5]):  # Show first 5
                            print(f"     {i+1}. {agent.get('name', 'Unknown')} ({agent.get('email', 'No email')})")
                        if len(agents) > 5:
                            print(f"     ... and {len(agents) - 5} more")
                        
                        # Show full structure of first agent
                        if agents:
                            print(f"\n📋 Sample agent structure:")
                            print(json.dumps(agents[0], indent=2))
                        return
                    
                elif response.status_code != 404:
                    print(f"   ❌ Error: {response.text[:100]}...")
                    
            except Exception as e:
                print(f"   ❌ Exception: {e}")
    
    # If no agent endpoints work, try to extract agents from conversations
    print(f"\n🔍 Extracting agents from conversations...")
    
    # Get some conversations and extract unique agents
    payload = {"limit": 50}
    
    response = requests.post(
        "https://api.livechatinc.com/v3.5/agent/action/list_chats",
        headers=headers,
        json=payload
    )
    
    if response.status_code == 200:
        data = response.json()
        conversations = data.get('chats', [])
        
        agents = {}
        for chat in conversations:
            users = chat.get('users', [])
            for user in users:
                if user.get('type') == 'agent':
                    agent_id = user.get('id')
                    if agent_id not in agents:
                        agents[agent_id] = {
                            'id': agent_id,
                            'name': user.get('name'),
                            'email': user.get('email'),
                            'country': user.get('present', {}).get('country', 'Unknown'),
                            'avatar': user.get('avatar', ''),
                            'visibility': user.get('visibility', ''),
                            'present': user.get('present', False)
                        }
        
        print(f"✅ Found {len(agents)} unique agents from conversations")
        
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
        
        # Show sample agent structure
        if agents:
            print(f"\n📋 Sample agent structure:")
            sample_agent = list(agents.values())[0]
            print(json.dumps(sample_agent, indent=2))
    
    else:
        print(f"❌ Failed to get conversations: {response.status_code}")

if __name__ == "__main__":
    list_all_agents()
