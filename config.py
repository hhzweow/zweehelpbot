"""
ZWEHELP BOT — sodda sozlamalar.
Kompyuterda qiymatlarni qo‘shtirnoq ichiga yozing.
Render'da esa Environment Variables orqali berishingiz mumkin.
Maxfiy kalitlarni hech kimga yubormang.
"""

import os
from dataclasses import dataclass
from dotenv import load_dotenv

load_dotenv()

# ===== ASOSIY SOZLAMALAR =====
BOT_TOKEN = "9242977893:AAFI_HtrcO2vdMPClJpFevyCEDdFUN-qOr0"                 # BotFather bergan token
OWNER_ID = 7602624563           # Bot egasining Telegram ID raqami

# ===== TELEGRAM API (Multi Account uchun) =====
API_ID = 36074626                       # my.telegram.org saytidan olinadi
API_HASH = "9242977893:AAFI_HtrcO2vdMPClJpFevyCEDdFUN-qOr0"                   # my.telegram.org saytidan olinadi

# ===== QO‘SHIMCHA SOZLAMALAR =====
OPENAI_API_KEY = "AQ.Ab8RN6KSjlk2Ds6NHRZ8CWJRKM3RKBgWXQe3dRFRGIUJIJQGdg"             # AI uchun (ixtiyoriy)
OPENAI_MODEL = "gpt-4o-mini"
DATABASE_PATH = "data/zwehelp.sqlite3"
SESSION_ENCRYPTION_KEY = ""     # Multi Account sessiyalarini shifrlash uchun
TIMEZONE = "Asia/Tashkent"

# Render Environment Variables bo‘lsa, ular yuqoridagi qiymatlardan ustun turadi.
BOT_TOKEN = os.getenv("BOT_TOKEN", BOT_TOKEN).strip()
OWNER_ID = int(os.getenv("OWNER_ID", str(OWNER_ID)) or OWNER_ID)
API_ID = int(os.getenv("API_ID", os.getenv("TELEGRAM_API_ID", str(API_ID))) or API_ID)
API_HASH = os.getenv("API_HASH", os.getenv("TELEGRAM_API_HASH", API_HASH)).strip()
OPENAI_API_KEY = os.getenv("OPENAI_API_KEY", OPENAI_API_KEY).strip()
OPENAI_MODEL = os.getenv("OPENAI_MODEL", OPENAI_MODEL).strip()
DATABASE_PATH = os.getenv("DATABASE_PATH", DATABASE_PATH)
SESSION_ENCRYPTION_KEY = os.getenv("SESSION_ENCRYPTION_KEY", SESSION_ENCRYPTION_KEY).strip()
TIMEZONE = os.getenv("TIMEZONE", TIMEZONE).strip()


@dataclass(frozen=True)
class Config:
    bot_token: str = BOT_TOKEN
    owner_id: int = OWNER_ID
    database_path: str = DATABASE_PATH
    openai_api_key: str = OPENAI_API_KEY
    openai_model: str = OPENAI_MODEL
    telegram_api_id: int = API_ID
    telegram_api_hash: str = API_HASH
    session_encryption_key: str = SESSION_ENCRYPTION_KEY
    timezone: str = TIMEZONE


config = Config()
