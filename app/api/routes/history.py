from fastapi import APIRouter, Header
import aiosqlite
import math
from datetime import datetime

from app.core.database import DB_NAME
from app.utils.security import verify_api_key

router = APIRouter()


def normalize_start_date(date_str):
    date_str = date_str.strip()
    if len(date_str) == 10:  # YYYY-MM-DD
        return date_str + " 00:00:00"
    return date_str


def normalize_end_date(date_str):
    date_str = date_str.strip()
    if len(date_str) == 10:  # YYYY-MM-DD
        return date_str + " 23:59:59"
    return date_str


def is_valid_date(date_str):
    try:
        if len(date_str) == 10:
            datetime.strptime(date_str, "%Y-%m-%d")
        else:
            datetime.strptime(date_str, "%Y-%m-%d %H:%M:%S")
        return True
    except:
        return False


@router.get("/myapi/recharges")
async def get_recharges(
    page: int = 1,
    limit: int = 50,
    user_id: str = None,
    full_name: str = None,
    users: str = None,
    operator: str = None,
    operator_id: int = None,
    number: str = None,
    status: str = None,
    start_date: str = None,
    end_date: str = None,
    x_api_key: str = Header(None)
):
    verify_api_key(x_api_key)

    async with aiosqlite.connect(DB_NAME) as db:
        db.row_factory = aiosqlite.Row

        base_query = "FROM recharges WHERE 1=1"
        params = []

        # 🔥 user_id filter
        if user_id:
            user_id = str(user_id).strip()
            base_query += " AND user_id=?"
            params.append(user_id)

        # 🔍 filters
        if full_name:
            full_name = full_name.strip()
            base_query += " AND full_name=?"
            params.append(full_name)

        if users:
            user_list = [u.strip() for u in users.split(",")]
            placeholders = ",".join(["?"] * len(user_list))
            base_query += f" AND full_name IN ({placeholders})"
            params.extend(user_list)

        if operator:
            operator = operator.strip()
            base_query += " AND operator=?"
            params.append(operator)

        if operator_id is not None:
            base_query += " AND operator_id=?"
            params.append(operator_id)

        if number:
            number = number.strip()
            base_query += " AND number LIKE ?"
            params.append(f"%{number}%")

        if status:
            status = status.lower().strip()
            base_query += " AND LOWER(status)=?"
            params.append(status)

        # 🔥 DATE FILTER (UPDATED)
        if start_date:
            if not is_valid_date(start_date):
                return {"error": "Invalid start_date format"}
            start_date = normalize_start_date(start_date)
            base_query += " AND created_at >= ?"
            params.append(start_date)

        if end_date:
            if not is_valid_date(end_date):
                return {"error": "Invalid end_date format"}
            end_date = normalize_end_date(end_date)
            base_query += " AND created_at <= ?"
            params.append(end_date)

        # 🔢 total count
        count_sql = "SELECT COUNT(*) " + base_query
        cursor = await db.execute(count_sql, params)
        total_items = (await cursor.fetchone())[0]

        total_pages = math.ceil(total_items / limit) if total_items else 1

        # 📄 pagination
        offset = (page - 1) * limit
        data_sql = "SELECT * " + base_query + " ORDER BY id DESC LIMIT ? OFFSET ?"

        cursor = await db.execute(data_sql, params + [limit, offset])
        rows = await cursor.fetchall()

        data = [dict(r) for r in rows]

        return {
            "data": data,
            "pagination": {
                "current_page": page,
                "limit": limit,
                "total_items": total_items,
                "total_pages": total_pages
            }
        }