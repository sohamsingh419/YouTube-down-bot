#!/usr/bin/env python3
"""
PO Token Generator - Run this on your LOCAL machine (not on Render)
This extracts PO Token from your browser to bypass YouTube bot detection.

Usage:
    1. Install requirements: pip install yt-dlp selenium-wire
    2. Run: python get_po_token.py
    3. Copy the output and set as environment variables on Render

Requirements:
    - Chrome or Edge browser installed
    - Python 3.8+
"""

import json
import logging
import sys
import time
import os

try:
    from seleniumwire import webdriver
    from selenium.webdriver.chrome.options import Options
    from selenium.webdriver.chrome.service import Service
    from selenium.webdriver.common.by import By
except ImportError:
    print("❌ selenium-wire not installed!")
    print("   Run: pip install selenium-wire")
    sys.exit(1)

logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)

YOUTUBE_URL = "https://www.youtube.com/watch?v=dQw4w9WgXcQ"

def extract_tokens_from_browser():
    """
    Open YouTube in Chrome, intercept network requests, 
    and extract PO Token and Visitor Data.
    """
    print("🚀 Opening YouTube in Chrome to extract tokens...")
    print("   (Chrome window khulega, wait karein)")
    
    # Chrome options
    chrome_options = Options()
    chrome_options.add_argument("--no-sandbox")
    chrome_options.add_argument("--disable-dev-shm-usage")
    # Uncomment to run headless (no visible window)
    # chrome_options.add_argument("--headless=new")
    
    # Create driver
    try:
        driver = webdriver.Chrome(options=chrome_options)
    except Exception as e:
        print(f"❌ Chrome open nahi ho raha: {e}")
        print("   Chrome ya Chromium install karein")
        return None, None
    
    po_token = None
    visitor_data = None
    
    try:
        # Navigate to YouTube
        driver.get(YOUTUBE_URL)
        time.sleep(5)  # Wait for page to load
        
        # Scroll to trigger video load
        driver.execute_script("window.scrollBy(0, 300);")
        time.sleep(3)
        
        # Method 1: Extract from network requests (player requests)
        for request in driver.requests:
            if "googlevideo.com" in request.url and "po_token=" in request.url:
                url = request.url
                # Extract po_token from URL
                if "po_token=" in url:
                    start = url.find("po_token=") + 9
                    end = url.find("&", start) if "&" in url[start:] else len(url)
                    po_token = url[start:end]
                    print(f"✅ PO Token found in network request!")
                    break
        
        # Method 2: Extract from page JavaScript / ytInitialPlayerResponse
        if not po_token:
            try:
                page_source = driver.execute_script("return document.body.innerHTML")
                
                # Look for poToken in page source
                if "poToken" in page_source or "po_token" in page_source:
                    # Try to extract from ytInitialPlayerResponse
                    player_response = driver.execute_script("""
                        if (window.ytInitialPlayerResponse) {
                            return JSON.stringify(window.ytInitialPlayerResponse);
                        }
                        return "";
                    """)
                    
                    if player_response:
                        try:
                            data = json.loads(player_response)
                            # Navigate through response to find token
                            streaming_data = data.get("streamingData", {})
                            if "poToken" in str(streaming_data):
                                # Extract poToken
                                po_token_match = str(streaming_data).split("poToken'")[0].split("'")[-1] if "poToken" in str(streaming_data) else None
                                if po_token_match and len(po_token_match) > 20:
                                    po_token = po_token_match
                                    print("✅ PO Token found in player response!")
                        except:
                            pass
            except Exception as e:
                logger.warning(f"Method 2 failed: {e}")
        
        # Method 3: Get visitor data from cookies
        try:
            cookies = driver.get_cookies()
            for cookie in cookies:
                if cookie["name"] == "VISITOR_DATA":
                    visitor_data = cookie["value"]
                    print("✅ Visitor Data found in cookies!")
                    break
        except Exception as e:
            logger.warning(f"Cookie extraction failed: {e}")
        
        # Method 4: Look for visitor_info1_live
        if not visitor_data:
            try:
                cookies = driver.get_cookies()
                for cookie in cookies:
                    if cookie["name"] == "VISITOR_INFO1_LIVE":
                        visitor_data = cookie["value"]
                        print("✅ Visitor Info found in cookies!")
                        break
            except:
                pass
        
        # If still no PO token, try alternate yt-dlp method
        if not po_token:
            print("🔄 Trying alternate method via yt-dlp...")
            try:
                import yt_dlp
                
                # Use yt-dlp to extract token
                ydl_opts = {
                    "quiet": True,
                    "no_warnings": True,
                    "extractor_args": {
                        "youtube": {
                            "player_client": ["web"],
                            "po_token": ["web+gvs"]  # Request token generation
                        }
                    }
                }
                
                with yt_dlp.YoutubeDL(ydl_opts) as ydl:
                    info = ydl.extract_info(YOUTUBE_URL, download=False)
                    # Check for any token hints in info
                    formats = info.get("formats", [])
                    for fmt in formats:
                        url = fmt.get("url", "")
                        if "pot=" in url or "po_token" in url:
                            # Extract from URL
                            import urllib.parse
                            parsed = urllib.parse.urlparse(url)
                            params = urllib.parse.parse_qs(parsed.query)
                            if "pot" in params:
                                po_token = params["pot"][0]
                                print("✅ PO Token found via yt-dlp!")
                                break
            except Exception as e:
                logger.warning(f"yt-dlp method failed: {e}")
        
    finally:
        driver.quit()
    
    return po_token, visitor_data


def main():
    """Main function to generate and display tokens."""
    print("=" * 60)
    print("  YouTube PO Token Generator")
    print("  (Run this on your LOCAL machine)")
    print("=" * 60)
    print()
    
    po_token, visitor_data = extract_tokens_from_browser()
    
    print()
    print("=" * 60)
    print("  RESULTS - Copy these to Render Environment Variables:")
    print("=" * 60)
    print()
    
    if po_token:
        print(f"✅ PO_TOKEN:")
        print(f"   {po_token[:50]}...")
        print()
    else:
        print("❌ PO Token nahi mila.")
        print("   Alternate method try karein (neeche dekhein)")
        print()
    
    if visitor_data:
        print(f"✅ VISITOR_DATA:")
        print(f"   {visitor_data}")
        print()
    else:
        print("⚠️ Visitor Data nahi mila (optional hai)")
        print()
    
    # Manual fallback instructions
    print("=" * 60)
    print("  ALTERNATE METHOD - Manual Extraction:")
    print("=" * 60)
    print()
    print("Agar automatic method fail ho to ye karein:")
    print()
    print("1. Chrome mein YouTube.com kholein")
    print("2. F12 (DevTools) dabayein")
    print("3. 'Network' tab par click karein")
    print("4. Koi video play karein")
    print("5. Search karein: 'googlevideo' ya 'player'")
    print("6. Request URL mein 'po_token=' dhoondhein")
    print("7. Token copy karein")
    print()
    print("=" * 60)
    print("  RENDER SETUP:")
    print("=" * 60)
    print()
    print("Render Dashboard > Your Service > Environment:")
    if po_token:
        print(f"  PO_TOKEN = {po_token[:30]}...")
    if visitor_data:
        print(f"  VISITOR_DATA = {visitor_data}")
    print()
    print("Add karke 'Apply' dabayein aur bot restart hoga!")
    print("=" * 60)


if __name__ == "__main__":
    main()
