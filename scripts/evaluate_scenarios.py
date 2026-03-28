"""
Automated Scenario Evaluation – queries the /analyse endpoint for
all 5 curated shock scenarios to verify logic and latency metrics.
"""

import time
import json
import httpx

SCENARIOS = [
    "China restricts Graphite exports",
    "Red Sea shipping crisis disrupts Crude Oil supply",
    "Global Steel prices surge 40% amid supply shortage",
    "Lithium supply disrupted by Chile export restrictions",
    "Rubber shortage as Southeast Asian floods hit plantations"
]

API_URL = "http://localhost:8000/analyse"

def main():
    print("🚀 Running Scenario Evaluations against Ripple API...")
    
    with httpx.Client(timeout=30.0) as client:
        for i, headline in enumerate(SCENARIOS, 1):
            print(f"\n[{i}/5] Headline: '{headline}'")
            
            max_retries = 3
            for attempt in range(max_retries):
                t0 = time.time()
                try:
                    res = client.post(API_URL, json={"headline": headline})
                    res.raise_for_status()
                    data = res.json()
                    latency = time.time() - t0
                    
                    print(f"   ⏱️  Latency: {latency:.2f}s (Goal: <10s)")
                    print(f"   📦 Extracted Commodity: {data.get('commodity')}")
                    
                    entries = data.get("entries", [])
                    downside = [e for e in entries if e["category"] == "Downside Risk"]
                    upside = [e for e in entries if e["category"] == "Upside Potential"]
                    neutral = [e for e in entries if e["category"] == "Neutral"]
                    
                    print(f"   📊 Results: {len(downside)} Downside, {len(upside)} Upside, {len(neutral)} Neutral")
                    
                    # Print a few examples
                    if downside:
                        print(f"      📉 e.g. Downside: {downside[0]['company']} - {downside[0]['reason'][:60]}...")
                    if upside:
                        print(f"      📈 e.g. Upside:   {upside[0]['company']} - {upside[0]['reason'][:60]}...")
                    if neutral:
                        print(f"      ⚖️  e.g. Neutral:  {neutral[0]['company']} - {neutral[0]['reason'][:60]}...")
                    
                    break # Success, so break the retry loop
                        
                except Exception as e:
                    print(f"   ❌ Error on attempt {attempt+1}: {e}")
                    if attempt < max_retries - 1:
                        print(f"   ⏳ Waiting 45 seconds to respect gemini-2.5-pro rate limit...")
                        time.sleep(45)
            
            # Wait between successful scenarios as well
            time.sleep(35)

if __name__ == "__main__":
    main()
