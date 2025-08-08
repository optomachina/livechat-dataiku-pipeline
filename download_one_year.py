#!/usr/bin/env python3
"""
Download One Year - LiveChat to Dataiku Pipeline
This script fetches one year of conversations and saves to local file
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

def download_one_year():
    print("📅 Downloading One Year of LiveChat Conversations")
    print("=" * 60)
    
    try:
        # Initialize pipeline
        pipeline = LiveChatDataPipeline()
        print("✅ Pipeline initialized successfully")
        
        # Override the method to get 1 year of data
        def get_one_year_conversations():
            end_date = datetime.now()
            start_date = end_date - timedelta(days=365)
            
            print(f"📅 Fetching conversations from {start_date.strftime('%Y-%m-%d')} to {end_date.strftime('%Y-%m-%d')}")
            print(f"⏰ This will take a while... estimated 1.2M conversations")
            
            conversations = []
            page_id = None
            page_count = 0
            max_pages = 50000  # High limit for 1 year
            
            while page_count < max_pages:
                page_count += 1
                
                if page_count % 100 == 0:
                    print(f"📄 Processed {page_count} pages... ({len(conversations)} conversations so far)")
                elif page_count % 10 == 0:
                    print(f"📄 Page {page_count}...", end=" ")
                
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
                    print(f"❌ Error on page {page_count}: {response.status_code} - {response.text}")
                    break
                    
                data = response.json()
                page_conversations = data.get('chats_summary', [])
                conversations.extend(page_conversations)
                
                if page_count % 10 == 0:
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
        pipeline.get_last_month_conversations = get_one_year_conversations
        
        # Get conversations
        conversations = pipeline.get_last_month_conversations()
        
        if not conversations:
            print("❌ No conversations found in the last year")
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
        
        # Save to file
        filename = "one_year_conversations.csv"
        df.to_csv(filename, index=False)
        
        # Get file size
        import os
        file_size = os.path.getsize(filename)
        file_size_mb = file_size / (1024 * 1024)
        
        print(f"\n💾 Data saved to: {filename}")
        print(f"📊 File size: {file_size:,} bytes ({file_size_mb:.1f} MB)")
        print(f"📈 Total records: {len(df):,}")
        print(f"📅 Date range: {start_date.strftime('%Y-%m-%d')} to {end_date.strftime('%Y-%m-%d')}")
        
        # Show sample data
        print(f"\n📋 Sample data (first 3 rows):")
        print(df.head(3).to_string())
        
        print(f"\n✅ One year download completed successfully!")
        print(f"📁 File location: {os.path.abspath(filename)}")
        
    except Exception as e:
        print(f"❌ Download failed: {e}")
        import traceback
        traceback.print_exc()

if __name__ == "__main__":
    download_one_year()
