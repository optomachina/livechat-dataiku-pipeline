#!/usr/bin/env python3
"""
Test One Hour - LiveChat to Dataiku Pipeline
This script fetches 1 hour of conversations and uploads to Dataiku Sandbox
"""

import os
import sys
import requests
from datetime import datetime, timedelta
import json
from dotenv import load_dotenv

# Load environment variables from .env file
load_dotenv()

# Add current directory to path to import the main module
sys.path.append(os.path.dirname(os.path.abspath(__file__)))

from livechat_to_dataiku import LiveChatDataPipeline

def test_one_hour():
    print("⏰ Testing LiveChat Pipeline - 1 Hour of Data")
    print("=" * 60)
    
    try:
        # Initialize pipeline
        pipeline = LiveChatDataPipeline()
        print("✅ Pipeline initialized successfully")
        
        # Override the method to get 1 hour of data
        def get_one_hour_conversations():
            end_date = datetime.now()
            start_date = end_date - timedelta(hours=1)
            
            print(f"📅 Fetching conversations from {start_date.strftime('%Y-%m-%d %H:%M')} to {end_date.strftime('%Y-%m-%d %H:%M')}")
            
            conversations = []
            page_id = None
            page_count = 0
            max_pages = 10  # Limit pages for 1 hour test
            
            while page_count < max_pages:
                page_count += 1
                print(f"📄 Fetching page {page_count}...", end=" ")
                
                if page_id:
                    payload = {"page_id": page_id}
                else:
                    payload = {
                        "filters": {
                            "created_at": {
                                "from": start_date.isoformat(),
                                "to": end_date.isoformat()
                            }
                        },
                        "limit": 25
                    }
                    
                response = requests.post(
                    f"{pipeline.livechat_base_url}/agent/action/list_chats",
                    headers=pipeline.get_livechat_headers(),
                    json=payload
                )
                
                if response.status_code != 200:
                    print(f"❌ Error: {response.status_code} - {response.text}")
                    break
                    
                data = response.json()
                page_conversations = data.get('chats_summary', [])
                conversations.extend(page_conversations)
                
                print(f"✅ Found {len(page_conversations)} conversations (Total: {len(conversations)})")
                
                next_page_id = data.get('next_page_id')
                if not next_page_id:
                    print(f"🏁 No more pages. Total conversations fetched: {len(conversations)}")
                    break
                page_id = next_page_id
            
            print(f"🔍 Filtering for US agents...")
            us_conversations = pipeline.filter_us_agents(conversations)
            print(f"🇺🇸 Found {len(us_conversations)} conversations from US agents")
            
            return us_conversations
        
        # Replace the method temporarily
        pipeline.get_last_month_conversations = get_one_hour_conversations
        
        # Get conversations
        conversations = pipeline.get_last_month_conversations()
        
        if not conversations:
            print("❌ No conversations found in the last hour")
            return
        
        print(f"\n📊 Processing {len(conversations)} conversations...")
        
        # Process to dataframe
        df = pipeline.process_conversations_to_dataframe(conversations)
        
        print(f"✅ Successfully processed {len(df)} records")
        print(f"📋 DataFrame columns: {list(df.columns)}")
        print(f"📊 DataFrame shape: {df.shape}")
        
        # Show US agents found
        us_agents = df['agent_email'].dropna().unique()
        print(f"\n🇺🇸 US Agents found:")
        for agent in us_agents:
            print(f"   - {agent}")
        
        # Show sample data
        print(f"\n📋 Sample data:")
        print(df.head(3).to_string())
        
        # Create Dataiku project and upload
        print(f"\n🚀 Creating Dataiku project in Sandbox...")
        project_key = "LIVECHAT_EXPORT"
        dataset_name = "one_hour_conversations"
        
        pipeline.create_dataiku_project(project_key, "LiveChat Export")
        
        print(f"📤 Uploading to Dataiku...")
        pipeline.upload_to_dataiku(df, project_key, dataset_name)
        
        print(f"\n✅ One hour test completed successfully!")
        print(f"📊 Data uploaded to: Home -> Sandbox -> LiveChat Export -> one_hour_conversations")
        
    except Exception as e:
        print(f"❌ Test failed: {e}")
        import traceback
        traceback.print_exc()

if __name__ == "__main__":
    test_one_hour()
