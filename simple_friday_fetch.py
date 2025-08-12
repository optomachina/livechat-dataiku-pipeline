#!/usr/bin/env python3
import os
import requests
import json
from datetime import datetime, timedelta
import pytz
from dotenv import load_dotenv

load_dotenv()

# Calculate Arizona noon time on Friday Aug 8, 2025
arizona_tz = pytz.timezone('US/Arizona')
friday_noon = datetime(2025, 8, 8, 12, 0, 0)
friday_noon_az = arizona_tz.localize(friday_noon)
friday_1pm_az = friday_noon_az + timedelta(hours=1)

start_utc = friday_noon_az.astimezone(pytz.UTC)
end_utc = friday_1pm_az.astimezone(pytz.UTC)

print(f"Fetching chats from Friday Aug 8, 2025 12:00-13:00 Arizona time")
print(f"UTC range: {start_utc} to {end_utc}")

headers = {
    'Authorization': f'Basic {os.getenv("LIVECHAT_BASE64_TOKEN")}',
    'Content-Type': 'application/json'
}

payload = {
    "filters": {
        "created_at": {
            "from": start_utc.isoformat(),
            "to": end_utc.isoformat()
        }
    },
    "limit": 50  # Get more at once
}

response = requests.post(
    "https://api.livechatinc.com/v3.5/agent/action/list_chats",
    headers=headers,
    json=payload
)

if response.status_code == 200:
    data = response.json()
    chats = data.get('chats_summary', [])
    
    print(f"✅ Found {len(chats)} chats")
    
    # Quick analysis
    agents = set()
    countries = {}
    
    for chat in chats:
        users = chat.get('users', [])
        for user in users:
            if user.get('type') == 'agent':
                agents.add(user.get('email', 'unknown'))
            elif user.get('type') == 'customer':
                country = user.get('last_visit', {}).get('geolocation', {}).get('country', 'Unknown')
                countries[country] = countries.get(country, 0) + 1
    
    print(f"Agents: {list(agents)}")
    print(f"Top countries: {dict(sorted(countries.items(), key=lambda x: x[1], reverse=True)[:5])}")
    
    # Save results
    filename = "friday_noon_chats_aug8_2025.json"
    with open(filename, 'w') as f:
        json.dump({
            "time_range": f"{start_utc} to {end_utc}",
            "total_chats": len(chats),
            "agents": list(agents),
            "countries": countries,
            "chats": chats
        }, f, indent=2, default=str)
    
    print(f"💾 Saved {len(chats)} chats to {filename}")
    
else:
    print(f"❌ Error {response.status_code}: {response.text}")