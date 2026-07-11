#!/usr/bin/env python3
"""
YouTube Downloader Telegram Bot (Anti-Detection Version)
Uses PO Token + Visitor Data to bypass YouTube bot detection.

Required Environment Variables:
    BOT_TOKEN - Your Telegram Bot Token from @BotFather

Optional Environment Variables (for anti-detection):
    PO_TOKEN - Proof of Origin Token from your browser
    VISITOR_DATA - Visitor Data from YouTube cookies
    COOKIES_CONTENT - Base64-encoded cookies.txt content
"""

import os
import sys
import json
import base64
import logging
import asyncio
import tempfile
from pathlib import Path
from urllib.parse import urlparse, parse_qs

from telegram import Update
from telegram.ext import (
    Application,
    CommandHandler,
    MessageHandler,
    filters,
    ContextTypes,
)
import yt_dlp

# ── Logging ──────────────────────────────────────────────
logging.basicConfig(
    format="%(asctime)s - %(name)s - %(levelname)s - %(message)s",
    level=logging.INFO,
)
logger = logging.getLogger(__name__)

# ── Config ───────────────────────────────────────────────
BOT_TOKEN = os.environ.get("BOT_TOKEN")
if not BOT_TOKEN:
    raise ValueError("❌ BOT_TOKEN environment variable is required!")

# Anti-detection tokens (optional but recommended for cloud deploy)
PO_TOKEN = os.environ.get("PO_TOKEN", "")
VISITOR_DATA = os.environ.get("VISITOR_DATA", "")
COOKIES_CONTENT = os.environ.get("COOKIES_CONTENT", "")

# Temp directory for downloads
DOWNLOAD_DIR = Path(tempfile.gettempdir()) / "yt_downloads"
DOWNLOAD_DIR.mkdir(exist_ok=True)

# ── Extractor Args Builder ───────────────────────────────

def get_yt_extractor_args():
    """
    Build extractor args with PO Token for anti-detection.
    This bypasses the 'Sign in to confirm you're not a bot' error.
    """
    extractor_args = {
        "youtube": {
            "player_client": ["web"],
            "player_skip": ["webpage", "configs", "js"],
        }
    }
    
    # Add PO Token if available (recommended for cloud servers)
    if PO_TOKEN:
        extractor_args["youtube"]["po_token"] = [f"web+{PO_TOKEN}"]
        logger.info("✅ PO Token loaded - using anti-detection mode")
    
    # Add Visitor Data if available
    if VISITOR_DATA:
        extractor_args["youtube"]["visitor_data"] = [VISITOR_DATA]
        logger.info("✅ Visitor Data loaded")
    
    return extractor_args


def get_yt_headers():
    """Get browser-like headers to avoid detection."""
    return {
        "User-Agent": "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/125.0.0.0 Safari/537.36",
        "Accept": "text/html,application/xhtml+xml,application/xml;q=0.9,image/webp,*/*;q=0.8",
        "Accept-Language": "en-US,en;q=0.5",
        "Accept-Encoding": "gzip, deflate, br",
        "DNT": "1",
        "Connection": "keep-alive",
        "Upgrade-Insecure-Requests": "1",
        "Sec-Fetch-Dest": "document",
        "Sec-Fetch-Mode": "navigate",
        "Sec-Fetch-Site": "none",
        "Sec-Fetch-User": "?1",
        "Cache-Control": "max-age=0",
    }


def setup_cookies():
    """Setup cookies file from environment variable if provided."""
    if COOKIES_CONTENT:
        cookies_path = DOWNLOAD_DIR / "cookies.txt"
        try:
            decoded = base64.b64decode(COOKIES_CONTENT).decode("utf-8")
            cookies_path.write_text(decoded)
            logger.info("✅ Cookies file loaded from COOKIES_CONTENT")
            return str(cookies_path)
        except Exception as e:
            logger.warning(f"⚠️ Failed to decode cookies: {e}")
    return None


# ── YouTube Download Logic ───────────────────────────────

def download_youtube_video(url: str, output_dir: Path) -> dict:
    """
    Download YouTube video using yt-dlp with anti-detection.
    Returns dict with file path and video info.
    """
    outtmpl = str(output_dir / "%(id)s.%(ext)s")
    cookies_file = setup_cookies()
    extractor_args = get_yt_extractor_args()
    
    ydl_opts = {
        # Format: best quality under 50MB (Telegram limit workaround)
        "format": "best[filesize<50M]/best[filesize<100M]/best",
        "outtmpl": outtmpl,
        "merge_output_format": "mp4",
        "quiet": True,
        "no_warnings": True,
        "headers": get_yt_headers(),
        "extractor_args": extractor_args,
        "geo_bypass": True,
        "geo_bypass_country": "US",
        # Throttling to appear more human-like
        "sleep_interval": 1,
        "max_sleep_interval": 3,
        "sleep_interval_requests": 1,
    }
    
    # Add cookies if available
    if cookies_file:
        ydl_opts["cookiefile"] = cookies_file
    else:
        ydl_opts["cookiefile"] = None
    
    with yt_dlp.YoutubeDL(ydl_opts) as ydl:
        logger.info(f"📥 Downloading: {url}")
        logger.info(f"🔧 Using extractor args: {json.dumps(extractor_args, indent=2)}")
        
        info = ydl.extract_info(url, download=True)
        filename = ydl.prepare_filename(info)
        
        # Handle extension mismatch
        if not os.path.exists(filename):
            video_id = info.get("id", "")
            for ext in ["mp4", "webm", "mkv", "m4a"]:
                candidate = output_dir / f"{video_id}.{ext}"
                if candidate.exists():
                    filename = str(candidate)
                    break
        
        return {
            "file_path": filename,
            "title": info.get("title", "Video"),
            "duration": info.get("duration", 0),
            "uploader": info.get("uploader", ""),
            "thumbnail": info.get("thumbnail", ""),
        }


# ── Bot Handlers ─────────────────────────────────────────

async def start(update: Update, context: ContextTypes.DEFAULT_TYPE) -> None:
    """Send welcome message."""
    welcome_text = (
        "🎬 *YouTube Video Downloader Bot*\n\n"
        "Welcome! Send me any YouTube link and I'll download the video for you.\n\n"
        "*How to use:*\n"
        "1️⃣ Copy any YouTube video URL\n"
        "2️⃣ Paste it here\n"
        "3️⃣ I'll download and send the video!\n\n"
        f"{'✅ Anti-detection mode ON' if PO_TOKEN else '⚠️ Without PO Token, some videos may fail on cloud servers'}\n\n"
        "⚡ Fast & Reliable!"
    )
    await update.message.reply_text(welcome_text, parse_mode="Markdown")


async def help_command(update: Update, context: ContextTypes.DEFAULT_TYPE) -> None:
    """Send help message."""
    help_text = (
        "📖 *Help*\n\n"
        "Just send a YouTube video URL to download it.\n\n"
        "*Supported URLs:*\n"
        "• https://youtube.com/watch?v=...\n"
        "• https://youtu.be/...\n"
        "• https://youtube.com/shorts/...\n"
        "• https://youtube.com/embed/...\n\n"
        "*Commands:*\n"
        "/start - Start the bot\n"
        "/help - Show this help\n"
        "/status - Check bot configuration\n\n"
        "If you get 'bot detection' errors, ask admin to set up PO Token."
    )
    await update.message.reply_text(help_text, parse_mode="Markdown")


async def status(update: Update, context: ContextTypes.DEFAULT_TYPE) -> None:
    """Check bot status and configuration."""
    status_text = (
        "🔧 *Bot Status*\n\n"
        f"🤖 Bot Token: {'✅ Set' if BOT_TOKEN else '❌ Missing'}\n"
        f"🛡️ PO Token: {'✅ Set' if PO_TOKEN else '⚠️ Not Set'}\n"
        f"📊 Visitor Data: {'✅ Set' if VISITOR_DATA else '⚠️ Not Set'}\n"
        f"🍪 Cookies: {'✅ Set' if COOKIES_CONTENT else '⚠️ Not Set'}\n\n"
        "PO Token setup karne se 'bot detection' error solve hoga!\n"
        "See README.md for setup instructions."
    )
    await update.message.reply_text(status_text, parse_mode="Markdown")


async def download_video(update: Update, context: ContextTypes.DEFAULT_TYPE) -> None:
    """Handle YouTube URL and download video."""
    url = update.message.text.strip()
    chat_id = update.effective_chat.id
    
    # Validate YouTube URL
    valid_domains = ["youtube.com", "youtu.be", "youtube.be", "m.youtube.com"]
    parsed = urlparse(url)
    if not any(domain in parsed.netloc for domain in valid_domains):
        await update.message.reply_text(
            "⚠️ Please send a valid YouTube URL.\n"
            "Example: https://youtube.com/watch?v=xxxxx"
        )
        return
    
    # Delete any previous messages from this user to keep chat clean
    processing_msg = await update.message.reply_text("⏳ Video download ho raha hai, please wait...")
    
    try:
        # Run download in executor (blocking operation)
        loop = asyncio.get_event_loop()
        result = await loop.run_in_executor(
            None, download_youtube_video, url, DOWNLOAD_DIR
        )
        
        file_path = result["file_path"]
        
        if not os.path.exists(file_path):
            await processing_msg.edit_text("❌ Download failed. File not found.")
            return
        
        file_size = os.path.getsize(file_path)
        
        # Check Telegram 2GB limit
        if file_size > 1.9 * 1024 * 1024 * 1024:
            await processing_msg.edit_text(
                "❌ Video bahut bada hai (Telegram max: 2GB).\n"
                "Chhota video try karein."
            )
            os.remove(file_path)
            return
        
        # Show upload progress
        size_mb = file_size / (1024 * 1024)
        title = result.get("title", "Video")
        await processing_msg.edit_text(
            f"✅ Download complete: *{title[:30]}...*\n"
            f"📦 Size: {size_mb:.1f} MB\n"
            f"📤 Uploading to Telegram...",
            parse_mode="Markdown"
        )
        
        # Send video
        with open(file_path, "rb") as video_file:
            await context.bot.send_video(
                chat_id=chat_id,
                video=video_file,
                caption=f"✅ {result.get('title', 'Your Video')}",
                supports_streaming=True,
                read_timeout=300,
                write_timeout=300,
                connect_timeout=60,
            )
        
        # Clean up
        await processing_msg.delete()
        if os.path.exists(file_path):
            os.remove(file_path)
        
    except Exception as e:
        error_msg = str(e)
        logger.error(f"Download error: {error_msg}")
        
        # User-friendly error messages
        if "bot" in error_msg.lower() and "sign in" in error_msg.lower():
            await processing_msg.edit_text(
                "❌ *YouTube Bot Detection Blocked!*\n\n"
                "YouTube ne bot detect kar liya hai.\n\n"
                "*Solution:* Admin ko PO Token setup karna hoga:\n"
                "1. Run `get_po_token.py` script locally\n"
                "2. Token ko Render env vars mein add karein\n\n"
                "See README.md for detailed instructions.",
                parse_mode="Markdown"
            )
        elif "unavailable" in error_msg.lower():
            await processing_msg.edit_text(
                "❌ Video unavailable hai. Private ya deleted ho sakta hai."
            )
        elif "copyright" in error_msg.lower():
            await processing_msg.edit_text(
                "❌ Ye video copyright claim ki wajah se block hai."
            )
        else:
            await processing_msg.edit_text(
                f"❌ Error: `{error_msg[:200]}`\n\n"
                "Try again ya dusra video try karein.",
                parse_mode="Markdown"
            )


async def unknown(update: Update, context: ContextTypes.DEFAULT_TYPE) -> None:
    """Handle unknown commands."""
    await update.message.reply_text(
        "Samajh nahi aaya. /help bhejein for usage."
    )


# ── Main ─────────────────────────────────────────────────

def main() -> None:
    """Start the bot."""
    logger.info("🚀 Starting YouTube Downloader Bot...")
    logger.info(f"🛡️ PO Token configured: {'Yes' if PO_TOKEN else 'No (anti-detection OFF)'}")
    
    application = Application.builder().token(BOT_TOKEN).build()
    
    # Handlers
    application.add_handler(CommandHandler("start", start))
    application.add_handler(CommandHandler("help", help_command))
    application.add_handler(CommandHandler("status", status))
    application.add_handler(MessageHandler(filters.TEXT & ~filters.COMMAND, download_video))
    application.add_handler(MessageHandler(filters.COMMAND, unknown))
    
    application.run_polling()


if __name__ == "__main__":
    main()
