import aiosqlite

DB_NAME = "recharge_v2.db"


async def init_db():
    async with aiosqlite.connect(DB_NAME) as db:

        # 🧑 USERS TABLE
        await db.execute("""
        CREATE TABLE IF NOT EXISTS users (
            user_name TEXT PRIMARY KEY,
            full_name TEXT,
            password TEXT,
            user_id TEXT,
            imei_no TEXT,
            ip_address TEXT,
            mac_address TEXT,
            auth_token TEXT,
            token_expiry REAL
        )
        """)

        # 💳 RECHARGES TABLE (🔥 UPDATED)
        await db.execute("""
        CREATE TABLE IF NOT EXISTS recharges (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            user_name TEXT,
            user_id TEXT,              -- 🔥 NEW
            full_name TEXT,
            number TEXT,
            operator TEXT,
            operator_id INTEGER,       -- 🔥 NEW
            amount REAL,
            status TEXT,
            txn_id TEXT,
            message TEXT,
            created_at TEXT
        )
        """)

        await db.commit()