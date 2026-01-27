import requests
import time
import random
import re
import backend
from backend import process_text
from groq import Groq # Import Groq to re-initialize the client

# 🔑 Add your second Groq API key to this list
API_KEYS = [
    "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", # Key 1
    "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"                             # Key 2
]
current_key_index = 0

def rotate_key():
    """Switches to the next Groq API key in the list."""
    global current_key_index
    current_key_index = (current_key_index + 1) % len(API_KEYS)
    new_key = API_KEYS[current_key_index]
    
    # CRITICAL: Update the Groq client in backend.py globally
    backend.groq_client = Groq(api_key=new_key)
    print(f"🔄 Switched to Groq API Key #{current_key_index + 1}")

def safe_process_text(content):
    """Handles unique storage and rate-limiting rotation for Groq."""
    while True:
        try:
            # Calls the process_text from backend.py
            result = process_text(content)
            
            if result is None:
                # result is None if backend.py detected a duplicate
                return "skipped"
            
            return "success"

        except Exception as e:
            error_msg = str(e).lower()
            # Groq returns 429 when rate limits (RPM or TPD) are hit
            if "429" in error_msg or "rate_limit" in error_msg:
                print(f"⚠️ Groq Limit hit. Rotating key and cooling down...")
                rotate_key()
                time.sleep(10) # Groq resets faster than Gemini, 10s is usually enough
            else:
                print(f"❌ Error during processing: {e}")
                break

def hunt_news():
    NEWS_API_KEY = "0ad79740a83141a38b352b3a205219a7"
    NEWS_URL = "https://newsapi.org/v2/top-headlines"
    params = {"apiKey": NEWS_API_KEY, "language": "en", "category": "technology", "pageSize": 5}

    print("🛰️ News Hunter started. Fetching live data...")
    try:
        response = requests.get(NEWS_URL, params=params)
        articles = response.json().get('articles', [])
        
        processed_count = 0 

        for article in articles:
            if processed_count >= 5:
                break

            if not article['title'] or "[Removed]" in article['title']:
                continue

            # Process full content snippet from NewsAPI
            article_body = article.get('content') or f"{article['title']}. {article['description']}"
            
            print(f"\n🧐 Analyzing #{processed_count + 1}: {article['title'][:60]}...")
            
            status = safe_process_text(article_body)
            processed_count += 1
            
            # Since Groq is faster, you can lower the delay to 30 seconds
            if processed_count < 5:
                print("⏳ Throttling: Waiting 30 seconds...")
                time.sleep(30) 
            
        print(f"\n✅ News Hunt complete. Total processed: {processed_count}")
    except Exception as e:
        print(f"❌ News API Error: {e}")

if __name__ == "__main__":
    hunt_news()