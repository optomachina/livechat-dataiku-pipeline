#!/usr/bin/env python3
"""
Test Small Sample - LiveChat to Dataiku Pipeline
This script tests the pipeline with just the last hour of conversations
"""

import os
import requests
import json
from datetime import datetime, timedelta
from dotenv import load_dotenv

# Load environment variables from .env file
load_dotenv()

class LiveChatSmallSampleTester:
    def __init__(self):
        self.livechat_token = os.getenv('LIVECHAT_ACCESS_TOKEN')
        self.livechat_org_id = os.getenv('LIVECHAT_ORG_ID')
        self.livechat_account_id = os.getenv('LIVECHAT_ACCOUNT_ID')
        self.livechat_base64_token = os.getenv('LIVECHAT_BASE64_TOKEN')
        
        if not all([self.livechat_token, self.livechat_org_id, self.livechat_account_id]):
            raise ValueError("Missing required environment variables")
            
        self.base_url = "https://api.livechatinc.com/v3.5"
        
    def get_livechat_headers(self):
        """Get headers for Basic Authentication with LiveChat API"""
        if self.livechat_base64_token:
            return {
                'Authorization': f'Basic {self.livechat_base64_token}',
                'Content-Type': 'application/json'
            }
        
        import base64
        credentials = f"{self.livechat_account_id}:{self.livechat_token}"
        encoded_credentials = base64.b64encode(credentials.encode()).decode()
        return {
            'Authorization': f'Basic {encoded_credentials}',
            'Content-Type': 'application/json'
        }
    
    def get_last_hour_conversations(self):
        end_date = datetime.now()
        start_date = end_date - timedelta(hours=1)
        
        print(f"📅 Fetching conversations from {start_date.strftime('%Y-%m-%d %H:%M')} to {end_date.strftime('%Y-%m-%d %H:%M')}")
        
        payload = {
            "filters": {
                "created_at": {
                    "from": start_date.isoformat(),
                    "to": end_date.isoformat()
                }
            },
            "limit": 25
        }
        
        print("🔍 Making API request...")
        response = requests.post(
            f"{self.base_url}/agent/action/list_chats",
            headers=self.get_livechat_headers(),
            json=payload
        )
        
        if response.status_code != 200:
            print(f"❌ Error: {response.status_code} - {response.text}")
            return []
            
        data = response.json()
        conversations = data.get('chats', [])
        
        print(f"✅ Found {len(conversations)} conversations in the last hour")
        
        # Show sample of conversation data
        if conversations:
            print("\n📋 Sample conversation data:")
            sample = conversations[0]
            print(f"   Chat ID: {sample.get('id')}")
            print(f"   Created: {sample.get('created_at')}")
            print(f"   Users: {len(sample.get('users', []))}")
            
            # Show user details
            for user in sample.get('users', []):
                user_type = user.get('type', 'unknown')
                country = user.get('present', {}).get('country', 'unknown')
                print(f"     - {user_type}: {country}")
        
        return conversations
    
    def filter_us_agents(self, conversations):
        us_conversations = []
        for chat in conversations:
            agents = chat.get('users', [])
            for agent in agents:
                if agent.get('type') == 'agent':
                    agent_country = agent.get('present', {}).get('country', '')
                    if agent_country.upper() == 'US':
                        us_conversations.append(chat)
                        break
        return us_conversations
    
    def run_test(self):
        print("🚀 Starting LiveChat Small Sample Test")
        print("=" * 50)
        
        # Get conversations
        conversations = self.get_last_hour_conversations()
        
        if not conversations:
            print("❌ No conversations found in the last hour")
            return
        
        # Filter for US agents
        print(f"\n🔍 Filtering for US agents...")
        us_conversations = self.filter_us_agents(conversations)
        print(f"🇺🇸 Found {len(us_conversations)} conversations from US agents")
        
        # Show detailed sample of US conversation
        if us_conversations:
            print("\n📋 Sample US agent conversation:")
            sample = us_conversations[0]
            print(json.dumps(sample, indent=2))
            
            # Save data locally for inspection
            print("\n💾 Saving data locally...")
            with open('sample_conversations.json', 'w') as f:
                json.dump(us_conversations, f, indent=2)
            print("✅ Data saved to 'sample_conversations.json'")
            
            # Also save as CSV for easier viewing
            import pandas as pd
            df_data = []
            for chat in us_conversations:
                chat_data = {
                    'chat_id': chat.get('id'),
                    'created_at': chat.get('created_at'),
                    'ended_at': chat.get('ended_at'),
                    'rating': chat.get('rating'),
                    'thread_id': chat.get('thread', {}).get('id'),
                    'user_count': len(chat.get('users', [])),
                }
                
                # Add agent info
                users = chat.get('users', [])
                agents = [user for user in users if user.get('type') == 'agent']
                if agents:
                    agent = agents[0]
                    chat_data.update({
                        'agent_id': agent.get('id'),
                        'agent_name': agent.get('name'),
                        'agent_email': agent.get('email'),
                        'agent_country': agent.get('present', {}).get('country'),
                    })
                
                df_data.append(chat_data)
            
            if df_data:
                df = pd.DataFrame(df_data)
                df.to_csv('sample_conversations.csv', index=False)
                print("✅ Data also saved to 'sample_conversations.csv'")
                print(f"📊 DataFrame shape: {df.shape}")
        
        print("\n✅ Test completed successfully!")

if __name__ == "__main__":
    tester = LiveChatSmallSampleTester()
    tester.run_test()
