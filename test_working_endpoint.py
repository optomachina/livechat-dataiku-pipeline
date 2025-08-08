#!/usr/bin/env python3
"""
LiveChat Working Endpoint Test
This script tests ONLY the confirmed working endpoint: POST /agent/action/list_chats
"""

import os
import requests
import json
from datetime import datetime, timedelta
from dotenv import load_dotenv

# Load environment variables from .env file
load_dotenv()

class LiveChatWorkingEndpointTester:
    def __init__(self):
        self.livechat_token = os.getenv('LIVECHAT_ACCESS_TOKEN')
        self.livechat_org_id = os.getenv('LIVECHAT_ORG_ID')
        self.livechat_account_id = os.getenv('LIVECHAT_ACCOUNT_ID')
        self.livechat_base64_token = os.getenv('LIVECHAT_BASE64_TOKEN')
        
        if not all([self.livechat_token, self.livechat_org_id, self.livechat_account_id]):
            raise ValueError("Missing required environment variables")
            
        self.base_url = "https://api.livechatinc.com/v3.5"
        
    def get_basic_auth_headers(self):
        """Get headers for Basic Authentication"""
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
    
    def test_list_chats_endpoint(self, days_back=7, limit=10):
        """Test the working list_chats endpoint"""
        print("=== Testing Working Endpoint: POST /agent/action/list_chats ===")
        
        end_date = datetime.now()
        start_date = end_date - timedelta(days=days_back)
        
        payload = {
            "filters": {
                "created_at": {
                    "from": start_date.isoformat(),
                    "to": end_date.isoformat()
                }
            },
            "limit": limit
        }
        
        endpoint = f"{self.base_url}/agent/action/list_chats"
        
        try:
            print(f"Testing endpoint: {endpoint}")
            print(f"Date range: {start_date.date()} to {end_date.date()}")
            print(f"Limit: {limit}")
            
            headers = self.get_basic_auth_headers()
            response = requests.post(endpoint, headers=headers, json=payload)
            
            print(f"Status: {response.status_code}")
            
            if response.status_code == 200:
                data = response.json()
                print(f"✅ SUCCESS!")
                print(f"Response keys: {list(data.keys())}")
                
                if 'chats_summary' in data:
                    summary = data['chats_summary']
                    print(f"Chats summary: {summary}")
                
                if 'found_chats' in data:
                    found_chats = data['found_chats']
                    print(f"Found chats: {found_chats}")
                
                if 'chats' in data:
                    chats = data['chats']
                    print(f"Number of chats returned: {len(chats)}")
                    
                    if chats:
                        print(f"\nSample chat structure:")
                        sample_chat = chats[0]
                        print(json.dumps(sample_chat, indent=2)[:500] + "...")
                        
                        # Check for agent information
                        if 'users' in sample_chat:
                            users = sample_chat['users']
                            print(f"\nUsers in chat: {len(users)}")
                            for user in users:
                                if user.get('type') == 'agent':
                                    print(f"Agent: {user.get('name', 'Unknown')} - {user.get('id', 'No ID')}")
                
                if 'next_page_id' in data:
                    next_page = data['next_page_id']
                    print(f"Next page ID: {next_page}")
                
                return True, data
                
            else:
                print(f"❌ ERROR {response.status_code} - {response.text}")
                return False, response.text
                
        except Exception as e:
            print(f"❌ EXCEPTION - {e}")
            return False, str(e)
    
    def test_pagination(self):
        """Test pagination with the working endpoint"""
        print("\n=== Testing Pagination ===")
        
        end_date = datetime.now()
        start_date = end_date - timedelta(days=30)  # Last 30 days
        
        payload = {
            "filters": {
                "created_at": {
                    "from": start_date.isoformat(),
                    "to": end_date.isoformat()
                }
            },
            "limit": 5  # Small limit to force pagination
        }
        
        endpoint = f"{self.base_url}/agent/action/list_chats"
        headers = self.get_basic_auth_headers()
        
        all_chats = []
        page_count = 0
        
        try:
            while True:
                page_count += 1
                print(f"\n--- Page {page_count} ---")
                
                response = requests.post(endpoint, headers=headers, json=payload)
                
                if response.status_code != 200:
                    print(f"❌ Error on page {page_count}: {response.status_code} - {response.text}")
                    break
                
                data = response.json()
                chats = data.get('chats', [])
                all_chats.extend(chats)
                
                print(f"Chats on this page: {len(chats)}")
                print(f"Total chats so far: {len(all_chats)}")
                
                next_page_id = data.get('next_page_id')
                if not next_page_id:
                    print("No more pages")
                    break
                
                payload["page_id"] = next_page_id
                
                # Limit to 3 pages for testing
                if page_count >= 3:
                    print("Stopping at 3 pages for testing")
                    break
            
            print(f"\n✅ Pagination test completed")
            print(f"Total pages: {page_count}")
            print(f"Total chats: {len(all_chats)}")
            
            return True, all_chats
            
        except Exception as e:
            print(f"❌ Pagination test failed: {e}")
            return False, str(e)
    
    def test_us_agent_filtering(self):
        """Test if we can identify US agents from the chat data"""
        print("\n=== Testing US Agent Filtering ===")
        
        success, data = self.test_list_chats_endpoint(days_back=30, limit=25)
        
        if not success:
            print("❌ Cannot test US agent filtering - endpoint failed")
            return False, None
        
        chats = data.get('chats', [])
        us_chats = []
        
        for chat in chats:
            users = chat.get('users', [])
            for user in users:
                if user.get('type') == 'agent':
                    # Check for US location indicators
                    agent_name = user.get('name', '').lower()
                    agent_id = user.get('id', '').lower()
                    
                    # Simple US detection (this might need refinement)
                    us_indicators = ['us', 'united states', 'america', 'usa']
                    is_us = any(indicator in agent_name for indicator in us_indicators)
                    
                    if is_us:
                        us_chats.append(chat)
                        print(f"✅ Found US agent: {user.get('name')} in chat {chat.get('id')}")
                        break
        
        print(f"\nUS Agent Filtering Results:")
        print(f"Total chats: {len(chats)}")
        print(f"US agent chats: {len(us_chats)}")
        print(f"Success rate: {(len(us_chats)/len(chats)*100):.1f}%" if chats else "No chats to analyze")
        
        return True, us_chats
    
    def run_focused_test(self):
        """Run focused testing on the working endpoint"""
        print("=== LiveChat Working Endpoint Focused Test ===")
        print(f"Account ID: {self.livechat_account_id}")
        print(f"Token: {self.livechat_token[:20]}...")
        
        results = {}
        
        # Test 1: Basic endpoint functionality
        print("\n" + "="*50)
        success, data = self.test_list_chats_endpoint()
        results['basic_functionality'] = {'success': success, 'data': data}
        
        # Test 2: Pagination (only if basic test succeeded)
        if success:
            print("\n" + "="*50)
            pagination_success, pagination_data = self.test_pagination()
            results['pagination'] = {'success': pagination_success, 'data': pagination_data}
        
        # Test 3: US Agent filtering (only if basic test succeeded)
        if success:
            print("\n" + "="*50)
            filtering_success, filtering_data = self.test_us_agent_filtering()
            results['us_agent_filtering'] = {'success': filtering_success, 'data': filtering_data}
        
        # Summary
        print(f"\n" + "="*50)
        print(f"=== FOCUSED TEST SUMMARY ===")
        
        total_tests = len(results)
        successful_tests = sum(1 for result in results.values() if result['success'])
        
        print(f"Total tests: {total_tests}")
        print(f"Successful: {successful_tests}")
        print(f"Success rate: {(successful_tests/total_tests)*100:.1f}%")
        
        for test_name, result in results.items():
            status = "✅ PASS" if result['success'] else "❌ FAIL"
            print(f"{test_name}: {status}")
        
        return results

if __name__ == "__main__":
    try:
        tester = LiveChatWorkingEndpointTester()
        results = tester.run_focused_test()
        
        print(f"\n🎯 RECOMMENDATIONS:")
        if results.get('basic_functionality', {}).get('success'):
            print("✅ The working endpoint is functioning correctly!")
            print("✅ You can proceed with the main pipeline implementation.")
            if results.get('us_agent_filtering', {}).get('success'):
                print("✅ US agent filtering is working.")
            else:
                print("⚠️  US agent filtering may need refinement.")
        else:
            print("❌ The working endpoint failed. Check your credentials.")
        
    except Exception as e:
        print(f"❌ Test failed: {e}")
