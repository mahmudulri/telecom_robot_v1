import time
import httpx
import aiosqlite

from app.core.config import LOGIN_URL, APP_VERSION, OS_DETAIL
from app.core.database import DB_NAME
from app.services.device_service import generate_imei, generate_ip, generate_mac

client = httpx.AsyncClient()


# =========================
# 🧑 GET OR CREATE USER
# =========================
async def get_or_create_user(user_name, password):

    async with aiosqlite.connect(DB_NAME) as db:
        db.row_factory = aiosqlite.Row

        # ❌ old: execute_fetchone
        cursor = await db.execute(
            "SELECT * FROM users WHERE user_name=?",
            (user_name,)
        )
        row = await cursor.fetchone()

        if row:
            return dict(row)

        # 🆕 new user → generate device
        imei = generate_imei()
        ip = generate_ip()
        mac = generate_mac()

        await db.execute("""
        INSERT INTO users (user_name, password, imei_no, ip_address, mac_address)
        VALUES (?, ?, ?, ?, ?)
        """, (user_name, password, imei, ip, mac))

        await db.commit()

        return {
            "user_name": user_name,
            "password": password,
            "imei_no": imei,
            "ip_address": ip,
            "mac_address": mac
        }


# =========================
# 🔑 LOGIN USER
# =========================
async def login_user(user):

    async with aiosqlite.connect(DB_NAME) as db:
        db.row_factory = aiosqlite.Row

        # 🔁 token reuse check
        cursor = await db.execute(
            "SELECT auth_token, token_expiry FROM users WHERE user_name=?",
            (user["user_name"],)
        )
        row = await cursor.fetchone()

        if row and row["auth_token"] and time.time() < row["token_expiry"]:
            return row["auth_token"]

    # 🔑 login API call
    payload = {
        "app_version": APP_VERSION,
        "imei_no": user["imei_no"],
        "ip_address": user["ip_address"],
        "mac_address": user["mac_address"],
        "os_detail": OS_DETAIL,
        "password": user["password"],
        "user_name": user["user_name"]
    }

    try:
        res = await client.post(LOGIN_URL, json=payload)
        data = res.json()
    except Exception as e:
        raise Exception(f"Login request failed: {str(e)}")

    if not data or not data.get("data"):
        raise Exception(f"Login failed: {data}")

    token = data["data"][0]["auth_token"]
    full_name = data["data"][0]["full_name"]
    user_id = data["data"][0]["user_id"]

    # 💾 update DB
    async with aiosqlite.connect(DB_NAME) as db:
        await db.execute("""
        UPDATE users 
        SET auth_token=?, token_expiry=?, full_name=?, user_id=?
        WHERE user_name=?
        """, (
            token,
            time.time() + 3500,
            full_name,
            user_id,
            user["user_name"]
        ))

        await db.commit()

    return token