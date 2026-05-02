import aiosqlite
from datetime import datetime
from app.core.database import DB_NAME


async def save_recharge(
    user_name: str,
    user_id: str,
    full_name: str,
    number: str,
    operator: str,
    operator_id: int,
    amount: float,
    status: str,
    txn_id: str,
    message: str
):
    try:
        async with aiosqlite.connect(DB_NAME) as db:

            await db.execute("""
            INSERT INTO recharges 
            (user_name, user_id, full_name, number, operator, operator_id, amount, status, txn_id, message, created_at)
            VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?)
            """, (
                user_name,
                user_id,
                full_name,
                number,
                operator,
                operator_id,
                amount,
                status,
                txn_id,
                message,
                datetime.now().strftime("%Y-%m-%d %H:%M:%S")
            ))

            await db.commit()

    except Exception as e:
        print("❌ save_recharge error:", str(e))
        raise e