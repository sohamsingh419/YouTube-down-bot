#!/usr/bin/env python3
"""
PO Token Generator (Simple Method) - Run on LOCAL machine
Uses yt-dlp's built-in method to extract PO Token.

No browser needed! Just yt-dlp.

Usage:
    pip install yt-dlp requests
    python get_po_token_simple.py
"""

import json
import re
import sys
import urllib.request
import urllib.parse

try:
    import yt_dlp
except ImportError:
    print("❌ yt-dlp install karein: pip install yt-dlp")
    sys.exit(1)

YOUTUBE_TEST_URL = "https://www.youtube.com/watch?v=dQw4w9WgXcQ"


def get_po_token_ydl():
    """Extract PO Token using yt-dlp's extract_info."""
    print("🔄 yt-dlp se PO Token extract kar raha hai...")
    print("   (Thoda wait karein, 10-20 seconds lagenge)")
    print()
    
    ydl_opts = {
        "quiet": True,
        "no_warnings": True,
        "extract_flat": True,
        "extractor_args": {
            "youtube": {
                "player_client": ["web"],
            }
        },
        "headers": {
            "User-Agent": "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/125.0.0.0 Safari/537.36",
            "Accept-Language": "en-US,en;q=0.9",
        }
    }
    
    po_token = None
    visitor_data = None
    
    try:
        with yt_dlp.YoutubeDL(ydl_opts) as ydl:
            info = ydl.extract_info(YOUTUBE_TEST_URL, download=False)
            
            # Check for po_token in formats
            formats = info.get("formats", [])
            for fmt in formats:
                url = fmt.get("url", "")
                if "pot=" in url:
                    parsed = urllib.parse.urlparse(url)
                    params = urllib.parse.parse_qs(parsed.query)
                    if "pot" in params:
                        po_token = params["pot"][0]
                        print("✅ PO Token mil gaya (from format URL)!")
                        break
            
            # Also check for visitorData
            webpage_url = info.get("webpage_url", "")
            # visitor_data might be in the response
            
    except Exception as e:
        print(f"⚠️ Error: {e}")
    
    return po_token, visitor_data


def get_visitor_data_from_innertube():
    """Try to get visitor data from YouTube's Innertube API."""
    print("🔄 Visitor Data extract kar raha hai...")
    
    visitor_data = None
    
    try:
        # YouTube's context endpoint sometimes returns visitorData
        req = urllib.request.Request(
            "https://www.youtube.com",
            headers={
                "User-Agent": "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/125.0.0.0 Safari/537.36",
                "Accept-Language": "en-US,en;q=0.9",
                "Cookie": "CONSENT=YES+cb.20210328-17-p0.en+FX+{};",
            }
        )
        
        response = urllib.request.urlopen(req, timeout=15)
        html = response.read().decode("utf-8")
        
        # Look for visitorData in the HTML
        # Pattern: "visitorData":"..."
        match = re.search(r'"visitorData":"([^"]+)"', html)
        if match:
            visitor_data = match.group(1)
            print("✅ Visitor Data mil gaya!")
        
        # Also look for VISITOR_INFO1_LIVE cookie
        cookies = response.headers.get_all("Set-Cookie") if hasattr(response.headers, "get_all") else []
        if not cookies:
            cookies = str(response.headers.get("Set-Cookie", "")).split(",")
        
        for cookie in cookies:
            if "VISITOR_INFO1_LIVE" in cookie:
                match = re.search(r'VISITOR_INFO1_LIVE=([^;]+)', cookie)
                if match:
                    visitor_data = match.group(1)
                    print("✅ Visitor Data (from cookie) mil gaya!")
                    break
                    
    except Exception as e:
        print(f"⚠️ Visitor Data extraction failed: {e}")
    
    return visitor_data


def main():
    print("=" * 60)
    print("  YouTube PO Token Generator (Simple)")
    print("=" * 60)
    print()
    
    # Method 1: yt-dlp extraction
    po_token, _ = get_po_token_ydl()
    
    # Method 2: Visitor data from Innertube
    visitor_data = get_visitor_data_from_innertube()
    
    print()
    print("=" * 60)
    print("  RESULTS:")
    print("=" * 60)
    print()
    
    if po_token:
        print(f"✅ PO_TOKEN:")
        print(f"   {po_token}")
        print()
    else:
        print("❌ PO Token automatic extract nahi ho paya.")
        print("   get_po_token.py (browser method) try karein.")
        print()
    
    if visitor_data:
        print(f"✅ VISITOR_DATA:")
        print(f"   {visitor_data}")
        print()
    else:
        print("⚠️ Visitor Data nahi mila.")
        print()
    
    # Print full environment variable format
    print("=" * 60)
    print("  RENDER ENVIRONMENT VARIABLES:")
    print("=" * 60)
    print()
    print("Render Dashboard > Your Service > Environment > Add:")
    print()
    if po_token:
        print(f"  Key:   PO_TOKEN")
        print(f"  Value: {po_token}")
        print()
    if visitor_data:
        print(f"  Key:   VISITOR_DATA")
        print(f"  Value: {visitor_data}")
        print()
    print("Save karke 'Manual Deploy' > 'Deploy latest commit' karein")
    print("=" * 60)


if __name__ == "__main__":
    main()
