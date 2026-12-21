import os
import json
import time
import requests
from datetime import datetime, timezone, timedelta
from dotenv import load_dotenv
from apify_client import ApifyClient
from google import genai

# 1. Load Secrets (Local .env ya GitHub Secrets dono se kaam karega)
load_dotenv()
BOT_TOKEN = os.getenv("BOT_TOKEN")
CHAT_ID = os.getenv("CHAT_ID")
GEMINI_API_KEY = os.getenv("GEMINI_API_KEY")
APIFY_TOKEN = os.getenv("APIFY_TOKEN")
DOMAIN = "tg-proxy.ahmadrionix.workers.dev"

apify_client = ApifyClient(APIFY_TOKEN)
ai_client = genai.Client(api_key=GEMINI_API_KEY)

SEEN_FILE = "seen_jobs.json"
SEARCH_KEYWORDS = "html OR css OR javascript OR \"landing page\" OR wordpress OR excel OR \"data entry\" OR \"virtual assistant\""

def load_seen_jobs():
    if os.path.exists(SEEN_FILE):
        with open(SEEN_FILE, "r") as f:
            return set(json.load(f))
    return set()

def save_seen_jobs(seen_set):
    with open(SEEN_FILE, "w") as f:
        json.dump(list(seen_set), f)

def send_telegram(message):
    url = f"https://{DOMAIN}/bot{BOT_TOKEN}/sendMessage"
    payload = {
        "chat_id": CHAT_ID,
        "text": message,
        "parse_mode": "Markdown",
        "disable_web_page_preview": True
    }
    requests.post(url, data=payload)

def analyze_and_propose(job):
    title = job.get("title", "No Title")
    desc = job.get("description", "")
    budget = job.get("budget") or job.get("hourly_rate") or "Not specified"
    proposals = job.get("proposals", "Unknown")
    client_info = job.get("client", {})
    qualifications = job.get("qualifications") or job.get("requirements") or "Not specified"

    prompt = f"""
You are Muhammad Ahmad's personal Upwork Job Analyst. Ahmad is based in Pakistan, has strong English & communication skills, and offers Web Development (HTML, CSS, JS, Landing Pages, WordPress), Excel, Data Entry, and Virtual Assistant services.
His #1 goal is winning easy, quick-turnaround entry-level jobs on a new Upwork profile to build 5-star reviews.

Analyze this Upwork job:
Title: {title}
Budget: {budget}
Current Proposals: {proposals}
Qualifications/Restrictions: {qualifications}
Client Info: {client_info}
Description: {desc}

STEP 1: Strict Filter & Restriction Check
Reply ONLY with "SKIP" if ANY of these are true:
- Strict location restriction excluding Pakistan (e.g., "US Only", "UK residents only", "Must be in UAE").
- Requires senior/enterprise architecture, complex backend, or 5+ years niche experience.
- Proposals are already very high (20+) unless it says "Hiring multiple freelancers".
- Scam signals (asking for Telegram/WhatsApp outside Upwork, or shady unverified $0 client).

STEP 2: If WORTH APPLYING, output in this EXACT clean, mobile-friendly structured format (do NOT use markdown pipes |):

🎯 *WIN CHANCE:* [High / Very High] ([Short reason, e.g., Under 5 proposals])

📋 *REQUIREMENTS & PRIORITY:*
• *Restrictions:* [None / e.g., Fluent English required - OK for you]
• *Must-Have Skill:* [Main skill] — *Impact:* High (Must show in proposal)
• *Client Status:* [Payment Verified / Spend / Rating] — *Impact:* [High/Medium]
• *Competition:* [Proposals count / Multiple hires] — *Impact:* High

✍️ *READY-TO-SEND PROPOSAL:*
[Write a short, natural, human-sounding proposal under 100 words.
Rules:
- NO robotic intros like "I hope this finds you well" or "I am thrilled".
- Confirm you can complete this exact task quickly and accurately.
- Mention immediate availability to start right now.
- Keep it warm, confident, and focused on 100% client satisfaction.
- End with a short, friendly question.]
"""
    try:
        response = ai_client.models.generate_content(
            model="gemini-3.5-flash-lite",
            contents=prompt,
        )
        return response.text.strip()
    except Exception as e:
        print(f"⚠️ AI Error: {e}")
        return "SKIP"

def check_upwork_jobs():
    print("🔍 Upwork par nayi easy jobs check ho rahi hain...")
    seen_jobs = load_seen_jobs()

    try:
        run_input = {
            "keywords": SEARCH_KEYWORDS,
            "limit": 10,
            "notifications_only": True
        }
        run = apify_client.actor("hyperbach/upwork-scraper-ai").call(run_input=run_input)
        dataset_id = run.default_dataset_id

        jobs_found = 0
        for item in apify_client.dataset(dataset_id).iterate_items():
            jobs_found += 1
            job_id = item.get("id") or item.get("uid") or item.get("url")
            if not job_id or job_id in seen_jobs:
                continue

            seen_jobs.add(job_id)
            save_seen_jobs(seen_jobs)

            ai_output = analyze_and_propose(item)
            if ai_output != "SKIP":
                job_title = item.get("title", "Upwork Job")
                job_url = item.get("url", "https://upwork.com")
                job_budget = item.get("budget") or item.get("hourly_rate") or "N/A"

                alert_msg = (
                    f"🚨 *NEW EASY JOB ALERT!*\n"
                    f"━━━━━━━━━━━━━━━━━━━━\n"
                    f"📌 *{job_title}*\n"
                    f"💰 *Budget:* {job_budget}\n\n"
                    f"{ai_output}\n"
                    f"━━━━━━━━━━━━━━━━━━━━\n"
                    f"🔗 [Apply Now on Upwork]({job_url})"
                )
                send_telegram(alert_msg)
                print(f"✅ Mobile par job bhej di gayi: {job_title}")
                time.sleep(2)
            else:
                print(f"⏭️ Skipped: {item.get('title', 'Job')}")
        print(f"📊 Total {jobs_found} nayi jobs scan huin.")
    except Exception as e:
        print(f"❌ Scraper Error: {e}")

if __name__ == "__main__":
    pkt_time = datetime.now(timezone.utc) + timedelta(hours=5)
    current_hour = pkt_time.hour

    # Raat 1 baje se subah 10 baje PKT tak automatic sleep mode
    if 1 <= current_hour < 10:
        print(f"😴 Sleep hours ({pkt_time.strftime('%I:%M %p')} PKT). Skipping check.")
    else:
        print(f"🚀 Running Upwork Check at {pkt_time.strftime('%I:%M %p')} PKT...")
        check_upwork_jobs()
