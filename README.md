# YouTube Video Downloader Telegram Bot

100% working YouTube downloader bot with **anti-detection support**. Deploy on Render without "client blocked" errors!

## What's New (Anti-Detection)

YouTube blocks cloud servers (like Render) with **"Sign in to confirm you're not a bot"** error. This bot uses **PO Token (Proof of Origin Token)** to bypass this!

## Project Files

| File | Purpose |
|------|---------|
| `bot.py` | Main bot code (with anti-detection) |
| `get_po_token.py` | PO Token generator (browser method - run locally) |
| `get_po_token_simple.py` | PO Token generator (no browser - run locally) |
| `requirements.txt` | Python dependencies |
| `runtime.txt` | Python version for Render |
| `.env.example` | Environment variables template |

## Quick Setup (2 Steps)

### Step 1: Get Bot Token

1. Open [@BotFather](https://t.me/BotFather) on Telegram
2. Send `/newbot`
3. Name your bot
4. **Copy the bot token**

### Step 2: Get PO Token (Anti-Detection)

**Ye aapke LOCAL computer par run hoga (Render par nahi):**

#### Method A: Simple (No Browser)

```bash
# Install dependencies
pip install yt-dlp requests

# Run token generator
python get_po_token_simple.py
```

#### Method B: Browser Method (More Reliable)

```bash
# Install dependencies
pip install yt-dlp selenium-wire selenium

# Run token generator (Chrome window khulega)
python get_po_token.py
```

**Output mein ye milega:**
```
PO_TOKEN = abc123... (long string)
VISITOR_DATA = xyz789... (string)
```

## Deploy on Render

1. **Create new Web Service** on [render.com](https://render.com)
2. **Upload code** (GitHub se connect ya manual upload)
3. **Set Environment Variables:**

| Key | Value | Required? |
|-----|-------|-----------|
| `BOT_TOKEN` | Your Telegram bot token | Yes |
| `PO_TOKEN` | Token from step above | Highly Recommended |
| `VISITOR_DATA` | Visitor data from step above | Optional |

4. **Deploy!**

> **Important:** `PO_TOKEN` set karne se "bot detection" error solve hoga. Bina iske YouTube Render ke IP ko block kar dega!

## Usage

1. Bot ko Telegram par start karein: `/start`
2. Koi bhi YouTube URL bhejein:
   - `https://youtube.com/watch?v=xxxxx`
   - `https://youtu.be/xxxxx`
   - `https://youtube.com/shorts/xxxxx`
3. Bot video download karke bhej dega!

## Bot Commands

| Command | Description |
|---------|-------------|
| `/start` | Bot start karein |
| `/help` | Help message |
| `/status` | Check PO Token status |

## Troubleshooting

### "Sign in to confirm you're not a bot" Error

**Solution:** PO Token setup karein (see Step 2 above)

### "Video too large" Error

Telegram ka max file size 2GB hai. Chhota video try karein ya `format` line in `bot.py` mein size limit adjust karein.

### Bot Not Responding

1. Render dashboard check karein (service running hai?)
2. `/status` command bhejein
3. Logs check karein: Render > Service > Logs

## Run Locally

```bash
# Dependencies install karein
pip install -r requirements.txt

# Token set karein
export BOT_TOKEN="your_bot_token"
export PO_TOKEN="your_po_token"  # optional

# Run
python bot.py
```

## Advanced: Cookies Method

Agar PO Token work nahi karta, to cookies use kar sakte hain:

1. Chrome extension "Get cookies.txt LOCALLY" install karein
2. YouTube kholein aur cookies export karein
3. Base64 encode karein:
   ```bash
   base64 cookies.txt > cookies_encoded.txt
   ```
4. Render par `COOKIES_CONTENT` key mein paste karein

## Notes

- Free Render tier mein bot sleep kar sakta hai (15 min inactivity ke baad). Paid tier recommended for 24/7.
- PO Token kabhi expire ho sakta hai. Tab dobara generate karna hoga.
- Bot sirf **public videos** download kar sakta hai. Private/age-restricted videos work nahi karengi.

## Credits

- [yt-dlp](https://github.com/yt-dlp/yt-dlp) - YouTube downloading
- [python-telegram-bot](https://github.com/python-telegram-bot/python-telegram-bot) - Telegram API
