
import os
import requests
from dotenv import load_dotenv

load_dotenv()

BOT_TOKEN = os.getenv("BOT_TOKEN")
CHAT_ID = os.getenv("CHAT_ID")
DOMAIN = "tg-proxy.ahmadrionix.workers.dev"

message = "🚀 Salam Ahmad! Aapka @AhmadUpworkAlertsBot bilkul ready hai."

url = f"https://{DOMAIN}/bot{BOT_TOKEN}/sendMessage"
payload = {
    "chat_id": CHAT_ID,
    "text": message
}

response = requests.post(url, data=payload)

if response.status_code == 200:
    print("✅ Message baghair VPN ke mobile par chala gaya!")
else:
    print("❌ Error:", response.text)
