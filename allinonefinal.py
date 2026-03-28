#!/usr/bin/env python3
"""
Nothing All Rounder - Lightning Fast Data Generator (Optimized for GitHub)
"""

import os
import re
import json
import asyncio
import requests
from datetime import datetime
from dotenv import load_dotenv

# Try to import aiohttp for faster async requests
try:
    import aiohttp
except ImportError:
    aiohttp = None

from telethon import TelegramClient, events

# Load environment variables from .env file
load_dotenv()

# ==========================
# Config (Fetched from .env)
# ==========================
TG_BOT_TOKEN = os.getenv("TG_BOT_TOKEN")
TELETHON_API_ID = int(os.getenv("TELETHON_API_ID", 0))
TELETHON_API_HASH = os.getenv("TELETHON_API_HASH")
FORWARD_CHAT_ID = int(os.getenv("FORWARD_CHAT_ID", 0))
ADMIN_USER_ID = int(os.getenv("ADMIN_USER_ID", 0))

GMAIL_BOT_USERNAME = "@GmailBot"

# Regex Patterns
CODE_REGEX = re.compile(r'\b\d{6}\b')
CACHED_PATTERNS = [
    (re.compile(r'(?:login|вход|giriş|entrada|anmeldung|ログイン|登录|تسجيل الدخول|كود تسجيل الدخول)[\s\w]*code[\s\w]*:?\s*(\d{4,6})', re.IGNORECASE), "Telegram Login"),
    (re.compile(r'(?:code|код|kod|código|code|コード|代码|كود|رمز)[^:]*[:\s]*(\d{4,6})', re.IGNORECASE), "General Code"),
    (re.compile(r'(?:verification|подтверждение|doğrulama|verificación|verification|確認|验证|التحقق)[\s\w]*code[\s\w]*:?\s*(\d{4,6})', re.IGNORECASE), "Verification"),
    (re.compile(r'(?:otp|одноразовый|tek kullanımlık|una vez|einmal|ワンタイム|一次性|مرة واحدة)[\s\w]*code[\s\w]*:?\s*(\d{4,6})', re.IGNORECASE), "OTP"),
    (re.compile(r'(?:pin|пин|şifre|contraseña|pin|ピン|密码|رقم سري)[:\s]*(\d{4,6})', re.IGNORECASE), "PIN"),
    (re.compile(r'(?:security|безопасность|güvenlik|seguridad|sicherheit|セキュリティ|安全|أمان)[\s\w]*code[\s\w]*:?\s*(\d{4,6})', re.IGNORECASE), "Security"),
    (re.compile(r'(?:access|доступ|erişim|acceso|zugang|アクセス|访问|وصول)[\s\w]*code[\s\w]*:?\s*(\d{4,6})', re.IGNORECASE), "Access"),
    (re.compile(r'(?:auth|авторизация|kimlik|autenticación|authentifizierung|認証|认证|مصادقة)[\s\w]*code[\s\w]*:?\s*(\d{4,6})', re.IGNORECASE), "Authentication"),
    (CODE_REGEX, "6-digit Code")
]

# ==========================
# Bot Globals & Helpers
# ==========================
user_data = {}
processed_updates = set()
sent_codes = set()
user_states = {}
shared_data = {"numbers": [], "emails": [], "names": []}
added_users = set()
session = None

def is_admin(user_id): return user_id == ADMIN_USER_ID
def has_full_access(user_id): return is_admin(user_id) or user_id in added_users

# --- Data Persistence ---
def save_shared_data():
    for key in ["numbers", "emails", "names"]:
        with open(f"shared_{key}.txt", "w", encoding='utf-8') as f:
            f.write('\n'.join(shared_data[key]))

def load_shared_data():
    global shared_data
    for key in ["numbers", "emails", "names"]:
        path = f"shared_{key}.txt"
        if os.path.exists(path):
            with open(path, "r", encoding='utf-8') as f:
                shared_data[key] = [line.strip() for line in f if line.strip()]

def save_added_users():
    with open("added_users.txt", "w", encoding='utf-8') as f:
        for uid in added_users: f.write(f"{uid}\n")

def load_added_users():
    global added_users
    if os.path.exists("added_users.txt"):
        with open("added_users.txt", "r") as f:
            added_users = set(int(l.strip()) for l in f if l.strip().isdigit())

# --- Networking ---
async def get_session():
    global session
    if session is None or session.closed:
        session = aiohttp.ClientSession()
    return session

async def send(chat_id, text, keyboard=None, reply_keyboard=None):
    payload = {"chat_id": chat_id, "text": text, "parse_mode": "Markdown"}
    if keyboard: payload["reply_markup"] = json.dumps(keyboard)
    elif reply_keyboard: payload["reply_markup"] = json.dumps(reply_keyboard)
    
    try:
        if aiohttp:
            sess = await get_session()
            async with sess.post(f"https://api.telegram.org/bot{TG_BOT_TOKEN}/sendMessage", json=payload, timeout=2): pass
        else:
            requests.post(f"https://api.telegram.org/bot{TG_BOT_TOKEN}/sendMessage", json=payload, timeout=2)
    except: pass

# --- Logic ---
def detect_codes(text):
    codes = []
    found = set()
    for pattern, name in CACHED_PATTERNS:
        matches = pattern.findall(text)
        for m in matches:
            code = m[0] if isinstance(m, tuple) else m
            if code and code not in found:
                codes.append((code, name))
                found.add(code)
    return codes

def process_text(text):
    items = []
    for line in text.replace(',', '\n').split('\n'):
        line = line.strip()
        if not line: continue
        if re.match(r'^[\d\s\-\+\(\)\.]+$', line) and len(line) >= 7: items.append(("number", line))
        elif re.match(r'^[a-zA-Z0-9._%+-]+@[a-zA-Z0-9.-]+\.[a-zA-Z]{2,}$', line): items.append(("email", line))
        elif re.match(r'^[a-zA-Z\s\-\.]+$', line) and len(line) >= 2: items.append(("name", line))
    return items

# ==========================
# Telegram Clients
# ==========================
client = TelegramClient("gmail_forwarder", TELETHON_API_ID, TELETHON_API_HASH)
bot = TelegramClient("bot_session", TELETHON_API_ID, TELETHON_API_HASH)

@client.on(events.NewMessage(from_users=GMAIL_BOT_USERNAME))
async def gmail_handler(event):
    codes = detect_codes(event.raw_text)
    for code, ctype in codes:
        if code not in sent_codes:
            msg = f"📧 **Gmail Code Received:**\n\n`{code}` ({ctype})"
            tasks = [send(uid, msg) for uid in added_users]
            await asyncio.gather(*tasks, return_exceptions=True)
            sent_codes.add(code)

@bot.on(events.NewMessage)
async def bot_handler(event):
    chat_id = event.sender_id
    text = event.raw_text.strip()
    
    # Simple Admin/User Keyboards
    admin_kb = {"keyboard": [[{"text": "📱 Generate Number"}, {"text": "📧 Generate Email"}], [{"text": "👤 Generate Name"}, {"text": "📤 Upload Data"}], [{"text": "👥 Manage User"}]], "resize_keyboard": True}
    user_kb = {"keyboard": [[{"text": "📱 Generate Number"}, {"text": "📧 Generate Email"}], [{"text": "👤 Generate Name"}]], "resize_keyboard": True}

    if text in ["/start", "/help", "🔙 Back to Menu"]:
        kb = admin_kb if is_admin(chat_id) else user_kb
        await send(chat_id, "⚡ **Nothing All Rounder Active**", reply_keyboard=kb)
        return

    # Data Generation Logic
    if text == "📱 Generate Number" and has_full_access(chat_id):
        if shared_data["numbers"]:
            val = shared_data["numbers"].pop(0)
            save_shared_data()
            await send(chat_id, f"📱 **Number:**\n\n`{val}`")
        else:
            await send(chat_id, "❌ No numbers left.")
        return

    # User Management (Admin Only)
    if text == "➕ Add User" and is_admin(chat_id):
        user_states[chat_id] = "waiting_add"
        await send(chat_id, "Send the Chat ID to add:")
        return

    if chat_id in user_states and text.isdigit():
        new_id = int(text)
        added_users.add(new_id)
        save_added_users()
        await send(chat_id, f"✅ Added {new_id}")
        del user_states[chat_id]
        return

async def main():
    load_shared_data()
    load_added_users()
    await bot.start(bot_token=TG_BOT_TOKEN)
    print("🤖 Bot is running...")
    
    try:
        await client.start()
        print("📧 Gmail Forwarder active...")
    except:
        print("⚠️ Gmail Forwarder login failed (check API credentials).")
        
    await bot.run_until_disconnected()

if __name__ == "__main__":
    asyncio.run(main())