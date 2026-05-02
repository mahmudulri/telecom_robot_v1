import aiosqlite
from app.core.database import DB_NAME

async def get_user(user_name: str):
    async with aiosqlite.connect(DB_NAME) as db:
        db.row_factory = aiosqlite.Row

        cursor = await db.execute(
            "SELECT * FROM users WHERE user_name=?",
            (user_name,)
        )
        row = await cursor.fetchone()

        return dict(row) if row else None


async def create_user(user_name, password, imei, ip, mac):
    async with aiosqlite.connect(DB_NAME) as db:
        await db.execute("""
        INSERT INTO users (user_name, password, imei_no, ip_address, mac_address)
        VALUES (?, ?, ?, ?, ?)
        """, (user_name, password, imei, ip, mac))
        await db.commit()


async def update_token(user_name, token, expiry, full_name):
    async with aiosqlite.connect(DB_NAME) as db:
        await db.execute("""
        UPDATE users 
        SET auth_token=?, token_expiry=?, full_name=?
        WHERE user_name=?
        """, (token, expiry, full_name, user_name))
        await db.commit()