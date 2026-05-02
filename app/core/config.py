import os
from dotenv import load_dotenv

load_dotenv()

API_SECRET_KEY = os.getenv("API_SECRET_KEY")

# 🔑 API URLs
LOGIN_URL = "https://topupmobileapp.setaraganmutahed.com/api/auth/login"
TARGET_URL = "https://topupmobileapp.setaraganmutahed.com/api/member/RechargeService"

# ⚙️ App config
APP_VERSION = "3.4"
OS_DETAIL = "Android"
WALLET_TYPE = 1