#!/usr/bin/env python3
"""
Quick check for Friday Aug 8, 2025 chats
"""
import os
import requests
from datetime import datetime, timedelta
import pytz
from dotenv import load_dotenv

load_dotenv()

# Arizona doesn't observe daylight saving time, so it's always MST (UTC-7)
arizona_tz = pytz.timezone('US/Arizona')

# Friday Aug 8, 2025 at noon Arizona time
friday_noon = datetime(2025, 8, 8, 12, 0, 0)
friday_noon_az = arizona_tz.localize(friday_noon)
friday_1pm_az = friday_noon_az + timedelta(hours=1)

# Convert to UTC
start_utc = friday_noon_az.astimezone(pytz.UTC)
end_utc = friday_1pm_az.astimezone(pytz.UTC)

print(f"Looking for chats from:")
print(f"Arizona Time: {friday_noon_az} to {friday_1pm_az}")
print(f"UTC Time: {start_utc} to {end_utc}")

# Check if this is in the future
now = datetime.now(pytz.UTC)
print(f"Current UTC time: {now}")

if start_utc > now:
    print(f"\n❌ ERROR: August 8, 2025 is in the FUTURE!")
    print(f"The date you requested hasn't happened yet.")
    print(f"Current date: {now.strftime('%Y-%m-%d')}")
    print(f"Requested date: {start_utc.strftime('%Y-%m-%d')}")
else:
    print(f"\n✅ Date is in the past, proceeding with API call...")
    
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
        "limit": 10
    }
    
    response = requests.post(
        "https://api.livechatinc.com/v3.5/agent/action/list_chats",
        headers=headers,
        json=payload,
        timeout=30
    )
    
    print(f"API Response: {response.status_code}")
    if response.status_code == 200:
        data = response.json()
        chats = data.get('chats_summary', [])
        print(f"Found {len(chats)} chats in that time period")
    else:
        print(f"Error: {response.text}")