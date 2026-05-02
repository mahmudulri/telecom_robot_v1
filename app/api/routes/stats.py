from fastapi import APIRouter, Header
import aiosqlite
from datetime import datetime, timedelta

from app.core.database import DB_NAME
from app.utils.security import verify_api_key

router = APIRouter()


@router.get("/myapi/stats")
async def get_stats(
    user_id: str = None,          # 🔥 NEW
    operator_id: int = None,      # 🔥 NEW
    full_name: str = None,
    x_api_key: str = Header(None)
):
    verify_api_key(x_api_key)

    async with aiosqlite.connect(DB_NAME) as db:

        def build_query(condition):
            base = "FROM recharges WHERE 1=1"
            params = []

            # 🔥 user_id filter
            if user_id:
                base += " AND user_id=?"
                params.append(str(user_id).strip())

            # 🔥 operator_id filter
            if operator_id is not None:
                base += " AND operator_id=?"
                params.append(operator_id)

            # 🔍 optional full_name (keep for backward compatibility)
            if full_name:
                base += " AND full_name=?"
                params.append(full_name.strip())

            # ⏱ date condition
            if condition:
                base += " AND created_at >= ?"
                params.append(condition)

            return base, params

        now = datetime.now()

        last_24h = now - timedelta(hours=24)
        last_7d = now - timedelta(days=7)
        last_30d = now - timedelta(days=30)

        async def get_data(date_cond=None):
            base, params = build_query(
                date_cond.strftime("%Y-%m-%d %H:%M:%S") if date_cond else None
            )

            query = f"""
            SELECT 
                COUNT(*) as total_count,
                SUM(amount) as total_amount
            {base}
            """

            cursor = await db.execute(query, params)
            row = await cursor.fetchone()

            return {
                "count": row[0] or 0,
                "amount": row[1] or 0
            }

        return {
            "all_time": await get_data(),
            "last_24h": await get_data(last_24h),
            "last_7_days": await get_data(last_7d),
            "last_30_days": await get_data(last_30d)
        }