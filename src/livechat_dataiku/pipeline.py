#!/usr/bin/env python3
"""
LiveChat to Dataiku Data Pipeline

Updated to use configuration management system with environment-specific settings.
"""
import os
import requests
import json
import dataikuapi
from datetime import datetime, timedelta
import pandas as pd
import base64
import logging
from typing import Dict, Any, Optional

from .config.settings import get_config

# Set up logging
logger = logging.getLogger(__name__)

class LiveChatDataPipeline:
    """
    Main pipeline class for extracting LiveChat data and loading into Dataiku
    """
    
    def __init__(self):
        """Initialize pipeline with configuration management"""
        # Get environment-specific configuration
        self.config = get_config()
        self.config.validate_required_vars()
        
        # Set up logging level
        logging.basicConfig(level=getattr(logging, self.config.LOG_LEVEL))
        
        # Initialize API clients
        self.dataiku_client = dataikuapi.DSSClient(
            self.config.DATAIKU_URL, 
            self.config.DATAIKU_API_KEY
        )
        self.livechat_base_url = "https://api.livechatinc.com/v3.5"
        
        logger.info(f"Pipeline initialized with {os.getenv('ENVIRONMENT', 'default')} configuration")
        
    def get_livechat_headers(self):
        """Get headers for Basic Authentication with LiveChat API"""
        # Use the pre-encoded base64 token for Basic Auth
        if self.config.LIVECHAT_BASE64_TOKEN:
            return {
                'Authorization': f'Basic {self.config.LIVECHAT_BASE64_TOKEN}',
                'Content-Type': 'application/json'
            }
        
        # Fallback: encode account_id:token manually
        credentials = f"{self.config.LIVECHAT_ACCOUNT_ID}:{self.config.LIVECHAT_ACCESS_TOKEN}"
        encoded_credentials = base64.b64encode(credentials.encode()).decode()
        return {
            'Authorization': f'Basic {encoded_credentials}',
            'Content-Type': 'application/json'
        }
    
    def get_last_month_conversations(self):
        end_date = datetime.now()
        start_date = end_date - timedelta(days=30)
        
        print(f"📅 Fetching conversations from {start_date.strftime('%Y-%m-%d')} to {end_date.strftime('%Y-%m-%d')}")
        
        conversations = []
        page_id = None
        page_count = 0
        
        while True:
            page_count += 1
            print(f"📄 Fetching page {page_count}...", end=" ")
            
            if page_id:
                # For pagination, only include page_id
                payload = {"page_id": page_id}
            else:
                # For first request, include filters and limit
                payload = {
                    "filters": {
                        "created_at": {
                            "from": start_date.isoformat(),
                            "to": end_date.isoformat()
                        }
                    },
                    "limit": min(25, self.config.DEFAULT_BATCH_SIZE)
                }
                
            response = requests.post(
                f"{self.livechat_base_url}/agent/action/list_chats",
                headers=self.get_livechat_headers(),
                json=payload
            )
            
            if response.status_code != 200:
                print(f"❌ Error: {response.status_code} - {response.text}")
                break
                
            data = response.json()
            # Use chats_summary instead of chats
            page_conversations = data.get('chats_summary', [])
            conversations.extend(page_conversations)
            
            print(f"✅ Found {len(page_conversations)} conversations (Total: {len(conversations)})")
            
            next_page_id = data.get('next_page_id')
            if not next_page_id:
                print(f"🏁 No more pages. Total conversations fetched: {len(conversations)}")
                break
            page_id = next_page_id
            
        print(f"🔍 Filtering for US agents...")
        us_conversations = self.filter_us_agents(conversations)
        print(f"🇺🇸 Found {len(us_conversations)} conversations from US agents")
        
        return us_conversations
    
    def filter_us_agents(self, conversations):
        us_conversations = []
        for chat in conversations:
            users = chat.get('users', [])
            for user in users:
                if user.get('type') == 'agent':
                    agent_email = user.get('email', '')
                    # Check if agent email ends with .com (US agents)
                    if agent_email.endswith('@edmundoptics.com'):
                        us_conversations.append(chat)
                        break
        return us_conversations
    
    def get_chat_details(self, chat_id):
        """
        Note: This method is disabled because the get_chat endpoint requires additional permissions.
        The list_chats endpoint provides sufficient data for most use cases.
        """
        print(f"⚠️  Skipping chat details for {chat_id} - endpoint requires additional permissions")
        return None
    
    def process_conversations_to_dataframe(self, conversations):
        """
        Process conversations using the chats_summary data structure.
        Extract available information from the summary data.
        """
        processed_data = []
        
        for chat in conversations:
            chat_id = chat.get('id')
            
            # Extract basic chat information
            chat_data = {
                'chat_id': chat_id,
                'thread_id': chat.get('last_thread_summary', {}).get('id'),
                'thread_created_at': chat.get('last_thread_summary', {}).get('created_at'),
                'thread_active': chat.get('last_thread_summary', {}).get('active'),
                'is_followed': chat.get('is_followed'),
                'tags': ', '.join(chat.get('last_thread_summary', {}).get('tags', [])),
            }
            
            # Extract agent information
            users = chat.get('users', [])
            agents = [user for user in users if user.get('type') == 'agent']
            
            if agents:
                agent = agents[0]  # Take the first agent
                chat_data.update({
                    'agent_id': agent.get('id'),
                    'agent_name': agent.get('name'),
                    'agent_email': agent.get('email'),
                    'agent_type': agent.get('type'),
                    'agent_present': agent.get('present'),
                })
            else:
                chat_data.update({
                    'agent_id': None,
                    'agent_name': None,
                    'agent_email': None,
                    'agent_type': None,
                    'agent_present': None,
                })
            
            # Extract customer information
            customers = [user for user in users if user.get('type') == 'customer']
            if customers:
                customer = customers[0]
                chat_data.update({
                    'customer_id': customer.get('id'),
                    'customer_name': customer.get('name'),
                    'customer_email': customer.get('email'),
                    'customer_country': customer.get('last_visit', {}).get('geolocation', {}).get('country'),
                    'customer_city': customer.get('last_visit', {}).get('geolocation', {}).get('city'),
                })
            else:
                chat_data.update({
                    'customer_id': None,
                    'customer_name': None,
                    'customer_email': None,
                    'customer_country': None,
                    'customer_city': None,
                })
            
            # Extract last message information
            last_message = chat.get('last_event_per_type', {}).get('message', {})
            if last_message:
                event = last_message.get('event', {})
                chat_data.update({
                    'last_message_text': event.get('text', ''),
                    'last_message_author_id': event.get('author_id'),
                    'last_message_timestamp': event.get('created_at'),
                })
            else:
                chat_data.update({
                    'last_message_text': None,
                    'last_message_author_id': None,
                    'last_message_timestamp': None,
                })
            
            processed_data.append(chat_data)
                    
        return pd.DataFrame(processed_data)
    
    def create_dataiku_project(self, project_key, project_name):
        try:
            project = self.dataiku_client.get_project(project_key)
            print(f"Project {project_key} already exists")
            return project
        except:
            print(f"Creating new project: {project_key} in Sandbox folder")
            project = self.dataiku_client.create_project(
                project_key, 
                project_name, 
                owner="admin",
                folder_id="Sandbox"  # Create in Sandbox folder
            )
            return project
    
    def upload_to_dataiku(self, df, project_key, dataset_name):
        # First, ensure the project exists
        try:
            project = self.dataiku_client.get_project(project_key)
            print(f"Project {project_key} already exists")
        except:
            print(f"Creating new project: {project_key} in Sandbox folder")
            project = self.dataiku_client.create_project(
                project_key, 
                f"LiveChat {dataset_name.replace('_', ' ').title()}", 
                owner="admin",
                folder_id="Sandbox"
            )
        
        # Now try to get or create the dataset
        try:
            dataset = project.get_dataset(dataset_name)
            print(f"Dataset {dataset_name} already exists, updating...")
        except:
            print(f"Creating new dataset: {dataset_name}")
            dataset = project.create_dataset(
                dataset_name,
                type="Filesystem",
                params={"connection": "filesystem_managed", "path": f"/{dataset_name}"},
                formatType="csv"
            )
        
        # Try multiple upload methods
        local_filename = f"{dataset_name}.csv"
        df.to_csv(local_filename, index=False)
        
        import os
        file_size = os.path.getsize(local_filename)
        print(f"📊 File size: {file_size} bytes")
        
        # Method 1: Try using the dataset's write method if available
        try:
            print(f"📤 Attempting dataset write...")
            # Check if dataset has a write method
            if hasattr(dataset, 'write'):
                dataset.write(df)
                print(f"✅ Dataset write successful!")
            else:
                # Try using the dataset's write_dataframe method
                dataset.write_dataframe(df)
                print(f"✅ DataFrame write successful!")
            
            # Clean up local file
            os.remove(local_filename)
            
            # Refresh the dataset
            dataset.autodetect_settings()
            print(f"✅ Dataset refreshed successfully")
            print(f"📈 Successfully uploaded {len(df)} records to Dataiku")
            return
            
        except Exception as e:
            print(f"⚠️  Dataset write failed: {e}")
        
        # Method 2: Try the uploaded_add_file method with string data
        try:
            print(f"📤 Attempting string upload...")
            csv_data = df.to_csv(index=False)
            dataset.uploaded_add_file(
                f"{dataset_name}.csv",
                csv_data.encode('utf-8')
            )
            print(f"✅ String upload successful!")
            
            # Clean up local file
            os.remove(local_filename)
            
            # Refresh the dataset
            dataset.autodetect_settings()
            print(f"✅ Dataset refreshed successfully")
            print(f"📈 Successfully uploaded {len(df)} records to Dataiku")
            return
            
        except Exception as e:
            print(f"⚠️  String upload failed: {e}")
        
        # Method 3: Fallback to local file with instructions
        print(f"✅ Data saved locally to: {local_filename}")
        print(f"📋 You can manually upload this file to Dataiku:")
        print(f"   1. Go to Home -> Sandbox -> {project_key}")
        print(f"   2. Click on the dataset '{dataset_name}'")
        print(f"   3. Upload the file: {local_filename}")
        
        print(f"📈 Successfully processed {len(df)} records")
    
    def run_pipeline(self, project_key="LIVECHAT_ANALYSIS", dataset_name="us_agent_conversations"):
        print("Starting LiveChat to Dataiku pipeline...")
        
        print("Fetching conversations from LiveChat...")
        conversations = self.get_last_month_conversations()
        print(f"Found {len(conversations)} conversations from US agents")
        
        if not conversations:
            print("No conversations found")
            return
            
        print("Processing conversations...")
        df = self.process_conversations_to_dataframe(conversations)
        
        print("Creating/accessing Dataiku project...")
        self.create_dataiku_project(project_key, "LiveChat US Agent Analysis")
        
        print("Uploading to Dataiku...")
        self.upload_to_dataiku(df, project_key, dataset_name)
        
        print("Pipeline completed successfully!")

if __name__ == "__main__":
    pipeline = LiveChatDataPipeline()
    pipeline.run_pipeline()