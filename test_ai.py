import os
import requests
from dotenv import load_dotenv
from google import genai

load_dotenv()

BOT_TOKEN = os.getenv("BOT_TOKEN")
CHAT_ID = os.getenv("CHAT_ID")
GEMINI_API_KEY = os.getenv("GEMINI_API_KEY")
DOMAIN = "tg-proxy.ahmadrionix.workers.dev"

sample_job = """
Title: Need a Full-Stack Developer to build a custom E-commerce store
Budget: $400 (Fixed Price)
Client Info: Payment Verified, $2,500+ spent, 4.9 rating
Description: We are launching a modern clothing brand and need a fast, mobile-responsive e-commerce website with admin dashboard and payment integration. Looking for someone who can start immediately.
"""

prompt = f"""
You are Muhammad Ahmad, a skilled Full-Stack Developer & Tech Builder.
Analyze this Upwork job:
{sample_job}

Task 1: Decide if this job is WORTH APPLYING (good budget, verified client, clear requirements). If it's bad/spam, reply ONLY with: SKIP
Task 2: If it's worth it, write a short, natural, human-sounding Upwork proposal (max 110 words).
Rules for proposal:
- Do NOT use robotic openings like "I hope this finds you well" or "I am thrilled to apply".
- Start directly with a smart insight or quick question about their e-commerce store.
- Mention relevant experience building modern web platforms and e-commerce stores (like Luxe For Less).
- Keep the tone confident, friendly, and conversational.
- End with a simple call to action (e.g., asking for a quick chat).
"""

client = genai.Client(api_key=GEMINI_API_KEY)
response = client.models.generate_content(
    model="gemini-3.5-flash-lite",
    contents=prompt,
)

ai_reply = response.text.strip()

if ai_reply == "SKIP":
    print("⏭️ AI ne is job ko skip kar diya.")
else:
    telegram_msg = f"🔥 *NEW WORTH-IT JOB FOUND!*\n\n{ai_reply}\n\n🔗 [Open Job on Upwork](https://upwork.com)"
    url = f"https://{DOMAIN}/bot{BOT_TOKEN}/sendMessage"
    requests.post(url, data={
        "chat_id": CHAT_ID,
        "text": telegram_msg,
        "parse_mode": "Markdown"
    })
    print("✅ AI Proposal ban kar aapke mobile par bhej diya gaya hai!")
