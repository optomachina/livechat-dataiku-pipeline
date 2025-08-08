#!/usr/bin/env python3
import os
import requests
import json
import dataikuapi
from datetime import datetime, timedelta
import pandas as pd
import base64

class LiveChatDataPipeline:
    def __init__(self):
        self.livechat_token = os.getenv('LIVECHAT_ACCESS_TOKEN')
        self.livechat_org_id = os.getenv('LIVECHAT_ORG_ID')
        self.livechat_account_id = os.getenv('LIVECHAT_ACCOUNT_ID')
        self.livechat_base64_token = os.getenv('LIVECHAT_BASE64_TOKEN')
        self.dataiku_url = os.getenv('DKU_DSS_URL')
        self.dataiku_key = os.getenv('DKU_API_KEY')
        
        if not all([self.livechat_token, self.livechat_org_id, self.livechat_account_id, self.dataiku_url, self.dataiku_key]):
            raise ValueError("Missing required environment variables")
            
        self.dataiku_client = dataikuapi.DSSClient(self.dataiku_url, self.dataiku_key)
        self.livechat_base_url = "https://api.livechatinc.com/v3.5"
        
    def get_livechat_headers(self):
        """Get headers for Basic Authentication with LiveChat API"""
        # Use the pre-encoded base64 token for Basic Auth
        if self.livechat_base64_token:
            return {
                'Authorization': f'Basic {self.livechat_base64_token}',
                'Content-Type': 'application/json'
            }
        
        # Fallback: encode account_id:token manually
        import base64
        credentials = f"{self.livechat_account_id}:{self.livechat_token}"
        encoded_credentials = base64.b64encode(credentials.encode()).decode()
        return {
            'Authorization': f'Basic {encoded_credentials}',
            'Content-Type': 'application/json'
        }
    
    def get_last_month_conversations(self):
        end_date = datetime.now()
        start_date = end_date - timedelta(days=30)
        
        conversations = []
        page_id = None
        
        while True:
            payload = {
                "filters": {
                    "created_at": {
                        "from": start_date.isoformat(),
                        "to": end_date.isoformat()
                    }
                },
                "limit": 25
            }
            
            if page_id:
                payload["page_id"] = page_id
                
            response = requests.post(
                f"{self.livechat_base_url}/agent/action/list_chats",
                headers=self.get_livechat_headers(),
                json=payload
            )
            
            if response.status_code != 200:
                print(f"Error fetching conversations: {response.status_code} - {response.text}")
                break
                
            data = response.json()
            conversations.extend(data.get('chats', []))
            
            next_page_id = data.get('next_page_id')
            if not next_page_id:
                break
            page_id = next_page_id
            
        return self.filter_us_agents(conversations)
    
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
    
    def get_chat_details(self, chat_id):
        """
        Note: This method is disabled because the get_chat endpoint requires additional permissions.
        The list_chats endpoint provides sufficient data for most use cases.
        """
        print(f"⚠️  Skipping chat details for {chat_id} - endpoint requires additional permissions")
        return None
    
    def process_conversations_to_dataframe(self, conversations):
        """
        Process conversations using only the data available from list_chats endpoint.
        Since we can't access individual chat details, we'll extract what's available.
        """
        processed_data = []
        
        for chat in conversations:
            chat_id = chat.get('id')
            
            # Extract basic chat information
            chat_data = {
                'chat_id': chat_id,
                'chat_started_at': chat.get('created_at'),
                'chat_ended_at': chat.get('closed_at'),
                'chat_status': chat.get('status'),
                'chat_type': chat.get('type'),
                'customer_id': chat.get('customer', {}).get('id'),
                'customer_name': chat.get('customer', {}).get('name'),
                'customer_email': chat.get('customer', {}).get('email'),
                'customer_country': chat.get('customer', {}).get('country'),
                'thread_id': chat.get('thread', {}).get('id'),
                'thread_events_count': len(chat.get('thread', {}).get('events', [])),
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
                })
            else:
                chat_data.update({
                    'agent_id': None,
                    'agent_name': None,
                    'agent_email': None,
                    'agent_type': None,
                })
            
            # Extract thread events (messages) if available
            thread_events = chat.get('thread', {}).get('events', [])
            if thread_events:
                for event in thread_events:
                    if event.get('type') == 'message':
                        message_data = chat_data.copy()
                        message_data.update({
                            'event_id': event.get('id'),
                            'timestamp': event.get('created_at'),
                            'author_id': event.get('author_id'),
                            'author_type': event.get('author_type'),
                            'message_text': event.get('text', ''),
                            'message_type': event.get('type'),
                        })
                        processed_data.append(message_data)
            else:
                # If no thread events, just add the chat data
                processed_data.append(chat_data)
                    
        return pd.DataFrame(processed_data)
    
    def create_dataiku_project(self, project_key, project_name):
        try:
            project = self.dataiku_client.get_project(project_key)
            print(f"Project {project_key} already exists")
            return project
        except:
            print(f"Creating new project: {project_key}")
            project = self.dataiku_client.create_project(
                project_key, 
                project_name, 
                owner="admin"
            )
            return project
    
    def upload_to_dataiku(self, df, project_key, dataset_name):
        project = self.dataiku_client.get_project(project_key)
        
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
        
        with dataset.get_writer() as writer:
            df.to_csv(writer, index=False)
            
        dataset.autodetect_settings()
        print(f"Successfully uploaded {len(df)} records to Dataiku")
    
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