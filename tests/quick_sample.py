#!/usr/bin/env python3
"""
Quick sample downloader for LiveChat conversations
Downloads 3 days of data for immediate analysis
"""

import os
import sys
import requests
from datetime import datetime, timedelta
import pandas as pd
from dotenv import load_dotenv

# Load environment variables
load_dotenv()

# Add the current directory to Python path to import the main pipeline
sys.path.append(os.path.dirname(os.path.abspath(__file__)))

from livechat_to_dataiku import LiveChatDataPipeline

def main():
    print("🚀 Quick Sample Downloader")
    print("=" * 50)
    
    # Initialize the pipeline
    try:
        pipeline = LiveChatDataPipeline()
        print("✅ Pipeline initialized successfully")
    except Exception as e:
        print(f"❌ Failed to initialize pipeline: {e}")
        return
    
    # Override the method to get just 3 days of data
    def get_three_days_conversations():
        """Get conversations from the last 3 days"""
        end_date = datetime.now()
        start_date = end_date - timedelta(days=3)
        
        print(f"📅 Fetching conversations from {start_date.strftime('%Y-%m-%d')} to {end_date.strftime('%Y-%m-%d')}")
        
        all_conversations = []
        page_id = None
        page_count = 0
        
        while True:
            page_count += 1
            
            # Prepare the request payload
            if page_id is None:
                # First request - include filters
                payload = {
                    "filters": {
                        "date_from": start_date.isoformat(),
                        "date_to": end_date.isoformat()
                    },
                    "limit": 25
                }
            else:
                # Subsequent requests - only include page_id
                payload = {"page_id": page_id}
            
            try:
                # Make the API request
                response = requests.post(
                    f"{pipeline.livechat_base_url}/agent/action/list_chats",
                    headers=pipeline.get_livechat_headers(),
                    json=payload
                )
                
                if response.status_code != 200:
                    print(f"❌ Error: {response.status_code} - {response.text}")
                    break
                
                data = response.json()
                conversations = data.get('chats_summary', [])
                
                if not conversations:
                    print(f"📄 Page {page_count}... ✅ No more conversations found")
                    break
                
                print(f"📄 Page {page_count}... ✅ Found {len(conversations)} conversations")
                all_conversations.extend(conversations)
                
                # Check for next page
                page_id = data.get('next_page_id')
                if not page_id:
                    print("📄 No more pages available")
                    break
                    
            except Exception as e:
                print(f"❌ Error fetching page {page_count}: {e}")
                break
        
        print(f"📊 Total conversations found: {len(all_conversations)}")
        
        # Filter for US agents
        us_conversations = pipeline.filter_us_agents(all_conversations)
        print(f"🇺🇸 US agent conversations: {len(us_conversations)}")
        
        return us_conversations
    
    # Replace the method temporarily
    pipeline.get_last_month_conversations = get_three_days_conversations
    
    # Get the conversations
    conversations = pipeline.get_last_month_conversations()
    
    if not conversations:
        print("❌ No conversations found")
        return
    
    # Process to DataFrame
    print("🔄 Processing conversations to DataFrame...")
    df = pipeline.process_conversations_to_dataframe(conversations)
    
    # Save to CSV
    filename = "three_days_sample.csv"
    df.to_csv(filename, index=False)
    
    print(f"✅ Sample data saved to: {filename}")
    print(f"📊 Records: {len(df)}")
    print(f"📁 File size: {os.path.getsize(filename) / 1024:.1f} KB")
    
    # Show sample data
    print("\n📋 Sample data preview:")
    print(df.head(3).to_string())
    
    print(f"\n🎯 Ready to work with! You can:")
    print(f"   1. Open {filename} in Excel/Google Sheets")
    print(f"   2. Upload to Dataiku manually")
    print(f"   3. Analyze with Python pandas")
    print(f"   4. The year-long download continues in the background")

if __name__ == "__main__":
    main()
