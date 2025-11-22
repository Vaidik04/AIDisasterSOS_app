#!/usr/bin/env python3
"""
Quick test script to send demo SOS messages for hackathon presentation
Run this while backend is running to populate dashboard with test data
"""

import requests
import time
import random

API_URL = 'http://localhost:5000/api/sos/send'

# Demo messages with different priority levels
DEMO_MESSAGES = [
    {
        'message': 'HELP! Trapped in building, fire on 3rd floor! URGENT!',
        'latitude': 28.6139,  # Delhi
        'longitude': 77.2090,
        'priority': 'HIGH'
    },
    {
        'message': 'Earthquake! Building collapsed, people stuck inside!',
        'latitude': 19.0760,  # Mumbai
        'longitude': 72.8777,
        'priority': 'HIGH'
    },
    {
        'message': 'Flood water rising fast, need immediate rescue!',
        'latitude': 22.5726,  # Kolkata
        'longitude': 88.3639,
        'priority': 'HIGH'
    },
    {
        'message': 'Injured person found, medical help needed',
        'latitude': 12.9716,  # Bangalore
        'longitude': 77.5946,
        'priority': 'MEDIUM'
    },
    {
        'message': 'Need food and water supplies',
        'latitude': 13.0827,  # Chennai
        'longitude': 80.2707,
        'priority': 'LOW'
    },
]

def send_sos(message_data):
    """Send a test SOS message"""
    try:
        response = requests.post(API_URL, data={
            'user_id': f'demo_user_{int(time.time())}',
            'message': message_data['message'],
            'latitude': message_data['latitude'],
            'longitude': message_data['longitude'],
        })
        
        if response.status_code == 201:
            result = response.json()
            priority = (result.get('priority_score', 0) * 100)
            print(f"✅ {message_data['priority']} Priority SOS sent!")
            print(f"   Message: {message_data['message'][:50]}...")
            print(f"   Priority Score: {priority:.0f}%")
            print(f"   Distress Detected: {result.get('distress_detected', False)}")
            print()
            return True
        else:
            print(f"❌ Error: {response.status_code} - {response.text}")
            return False
    except Exception as e:
        print(f"❌ Connection error: {e}")
        print("   Make sure backend is running: python app.py")
        return False

def main():
    print("🚨 SOS Demo Message Sender")
    print("=" * 50)
    print("This will send test SOS messages to populate the dashboard")
    print("Make sure backend is running on http://localhost:5000")
    print("=" * 50)
    print()
    
    input("Press Enter to start sending demo messages...")
    print()
    
    for i, msg in enumerate(DEMO_MESSAGES, 1):
        print(f"[{i}/{len(DEMO_MESSAGES)}] Sending {msg['priority']} priority message...")
        send_sos(msg)
        time.sleep(2)  # Wait 2 seconds between messages
    
    print("=" * 50)
    print("✅ Demo complete!")
    print("Check your dashboard at http://localhost:3000")
    print("You should see all messages appear in real-time!")

if __name__ == '__main__':
    main()

