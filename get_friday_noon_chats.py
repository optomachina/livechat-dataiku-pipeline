#!/usr/bin/env python3
"""
Get one hour of chats from Friday August 8th, 2025 at noon Arizona time
"""
import os
import requests
import json
from datetime import datetime, timedelta
import pytz
from dotenv import load_dotenv

load_dotenv()

class FridayNoonChatsFetcher:
    def __init__(self):
        self.livechat_base64_token = os.getenv('LIVECHAT_BASE64_TOKEN')
        self.base_url = "https://api.livechatinc.com/v3.5"
        
    def get_headers(self):
        return {
            'Authorization': f'Basic {self.livechat_base64_token}',
            'Content-Type': 'application/json'
        }
    
    def get_arizona_time_range(self):
        """Get the time range for Friday Aug 8, 2025 noon Arizona time (1 hour)"""
        # Arizona doesn't observe daylight saving time, so it's always MST (UTC-7)
        arizona_tz = pytz.timezone('US/Arizona')
        
        # Create datetime for Friday Aug 8, 2025 at noon Arizona time
        friday_noon = datetime(2025, 8, 8, 12, 0, 0)
        friday_noon_az = arizona_tz.localize(friday_noon)
        
        # One hour later
        friday_1pm_az = friday_noon_az + timedelta(hours=1)
        
        # Convert to UTC for API
        start_utc = friday_noon_az.astimezone(pytz.UTC)
        end_utc = friday_1pm_az.astimezone(pytz.UTC)
        
        print(f"🕐 Time Range:")
        print(f"   Arizona Time: {friday_noon_az.strftime('%Y-%m-%d %H:%M:%S %Z')} to {friday_1pm_az.strftime('%Y-%m-%d %H:%M:%S %Z')}")
        print(f"   UTC Time: {start_utc.strftime('%Y-%m-%d %H:%M:%S %Z')} to {end_utc.strftime('%Y-%m-%d %H:%M:%S %Z')}")
        
        return start_utc.isoformat(), end_utc.isoformat()
    
    def fetch_chats_for_timerange(self, start_time, end_time):
        """Fetch all chats for the specified time range"""
        print(f"\n🔍 Fetching chats from {start_time} to {end_time}")
        
        all_chats = []
        page_id = None
        page_count = 0
        
        while True:
            page_count += 1
            print(f"📄 Fetching page {page_count}...", end=" ")
            
            if page_id:
                payload = {"page_id": page_id}
            else:
                payload = {
                    "filters": {
                        "created_at": {
                            "from": start_time,
                            "to": end_time
                        }
                    },
                    "limit": 25
                }
            
            response = requests.post(
                f"{self.base_url}/agent/action/list_chats",
                headers=self.get_headers(),
                json=payload
            )
            
            if response.status_code != 200:
                print(f"❌ Error: {response.status_code} - {response.text}")
                break
            
            data = response.json()
            page_chats = data.get('chats_summary', [])
            all_chats.extend(page_chats)
            
            print(f"✅ Found {len(page_chats)} chats (Total: {len(all_chats)})")
            
            next_page_id = data.get('next_page_id')
            if not next_page_id:
                print(f"🏁 No more pages. Total chats: {len(all_chats)}")
                break
            page_id = next_page_id
        
        return all_chats
    
    def analyze_chats(self, chats):
        """Analyze the fetched chats"""
        if not chats:
            print("\n❌ No chats found for this time period")
            return
        
        print(f"\n📊 Chat Analysis for Friday Aug 8, 2025 12:00-13:00 Arizona Time")
        print("-" * 60)
        print(f"Total chats: {len(chats)}")
        
        # Analyze agents
        agent_emails = set()
        us_agents = set()
        customer_countries = {}
        
        for chat in chats:
            users = chat.get('users', [])
            
            for user in users:
                if user.get('type') == 'agent':
                    email = user.get('email', '')
                    agent_emails.add(email)
                    if email.endswith('@edmundoptics.in'):
                        us_agents.add(email)
                elif user.get('type') == 'customer':
                    country = user.get('last_visit', {}).get('geolocation', {}).get('country', 'Unknown')
                    customer_countries[country] = customer_countries.get(country, 0) + 1
        
        print(f"\n👥 Agents involved: {len(agent_emails)}")
        for agent in sorted(agent_emails):
            print(f"   - {agent}")
        
        print(f"\n🌍 Customer countries:")
        for country, count in sorted(customer_countries.items(), key=lambda x: x[1], reverse=True):
            print(f"   - {country}: {count} chats")
        
        # Show sample chats with details
        print(f"\n💬 Sample Chat Details:")
        for i, chat in enumerate(chats[:5]):  # Show first 5
            chat_id = chat.get('id', 'unknown')
            
            # Get agent info
            agents = [u for u in chat.get('users', []) if u.get('type') == 'agent']
            agent_name = agents[0].get('name', 'No agent') if agents else 'No agent'
            
            # Get customer info
            customers = [u for u in chat.get('users', []) if u.get('type') == 'customer']
            customer_name = customers[0].get('name', 'No customer') if customers else 'No customer'
            customer_country = customers[0].get('last_visit', {}).get('geolocation', {}).get('country', 'Unknown') if customers else 'Unknown'
            
            # Get last message
            last_msg = chat.get('last_event_per_type', {}).get('message', {}).get('event', {})
            last_text = last_msg.get('text', 'No message')[:60] + ('...' if len(last_msg.get('text', '')) > 60 else '')
            
            print(f"   {i+1}. {chat_id}")
            print(f"      Agent: {agent_name}")
            print(f"      Customer: {customer_name} ({customer_country})")
            print(f"      Last msg: '{last_text}'")
            print()
        
        return {
            "total_chats": len(chats),
            "agents": list(agent_emails),
            "customer_countries": customer_countries,
            "chats": chats
        }
    
    def save_results(self, chats, analysis):
        """Save the results to a file"""
        filename = "friday_aug8_2025_noon_chats.json"
        
        output_data = {
            "metadata": {
                "request_time": datetime.now().isoformat(),
                "time_range": "Friday Aug 8, 2025 12:00-13:00 Arizona Time",
                "total_chats": analysis["total_chats"],
                "agents_involved": analysis["agents"],
                "customer_countries": analysis["customer_countries"]
            },
            "chats": chats
        }
        
        with open(filename, 'w') as f:
            json.dump(output_data, f, indent=2, default=str)
        
        print(f"💾 Results saved to: {filename}")
        print(f"📁 File size: {os.path.getsize(filename) / 1024:.1f} KB")
        
        return filename
    
    def run(self):
        """Main execution"""
        print("🗓️  Fetching Friday Aug 8, 2025 Noon Arizona Time Chats")
        print("=" * 60)
        
        # Get time range
        start_time, end_time = self.get_arizona_time_range()
        
        # Fetch chats
        chats = self.fetch_chats_for_timerange(start_time, end_time)
        
        if chats:
            # Analyze results
            analysis = self.analyze_chats(chats)
            
            # Save to file
            filename = self.save_results(chats, analysis)
            
            print(f"\n✅ Successfully retrieved {len(chats)} chats from the requested time period")
            return filename, analysis
        else:
            print("\n❌ No chats found for the requested time period")
            return None, None

if __name__ == "__main__":
    fetcher = FridayNoonChatsFetcher()
    filename, analysis = fetcher.run()