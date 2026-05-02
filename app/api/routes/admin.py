from fastapi import APIRouter, Header, HTTPException
from fastapi.responses import FileResponse
import os
import aiosqlite

from app.core.database import DB_NAME
from app.core.config import API_SECRET_KEY

router = APIRouter()


# 📥 DOWNLOAD DB
@router.get("/myapi/admin/download-db")
async def download_db(x_api_key: str = Header(None)):

    if x_api_key != API_SECRET_KEY:
        raise HTTPException(status_code=403, detail="Forbidden")

    if not os.path.exists(DB_NAME):
        raise HTTPException(status_code=404, detail="DB not found")

    return FileResponse(
        path=DB_NAME,
        filename="recharge_backup.db",
        media_type="application/octet-stream"
    )


# 🔥 CLEAR DATA
@router.post("/myapi/admin/clear-db")
async def clear_db(x_api_key: str = Header(None)):

    if x_api_key != API_SECRET_KEY:
        raise HTTPException(status_code=403, detail="Forbidden")

    async with aiosqlite.connect(DB_NAME) as db:
        await db.execute("DELETE FROM users")
        await db.execute("DELETE FROM recharges")
        await db.execute("DELETE FROM sqlite_sequence WHERE name='recharges'")
        await db.commit()

    return {
        "status": "success",
        "message": "All data cleared"
    }