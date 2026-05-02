from fastapi import APIRouter, Header
import aiosqlite

from app.core.database import DB_NAME
from app.utils.security import verify_api_key

router = APIRouter()


@router.get("/myapi/users")
async def get_users(x_api_key: str = Header(None)):
    verify_api_key(x_api_key)

    async with aiosqlite.connect(DB_NAME) as db:
        db.row_factory = aiosqlite.Row

        cursor = await db.execute("""
        SELECT user_id, user_name, full_name 
        FROM users
        """)
        rows = await cursor.fetchall()

        return {
            "data": [dict(r) for r in rows]
        }