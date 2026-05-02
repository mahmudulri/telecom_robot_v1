import httpx
import re

from app.core.config import TARGET_URL, APP_VERSION, OS_DETAIL, WALLET_TYPE
from app.services.auth_service import get_or_create_user, login_user
from app.models.user_model import get_user
from app.models.recharge_model import save_recharge
from app.utils.constants import OPERATORS

client = httpx.AsyncClient()


async def process_recharge(body):

    user_name = body["USER_NAME"]
    password = body["PASSWORD"]
    number = body["number"]
    operator_name = body["operator"]
    amount = body["amount"]

    # 🔥 normalize operator (VERY IMPORTANT)
    normalized_operator = operator_name.strip().lower().replace(" ", "")

    operator_id = OPERATORS.get(normalized_operator)

    if not operator_id:
        raise Exception(f"Invalid operator: {operator_name}")

    # 🧠 user + device
    user = await get_user(user_name)
    if not user:
        user = await get_or_create_user(user_name, password)

    # 🔑 login / token
    token = await login_user(user)

    # 🔄 updated user (user_id, full_name)
    user = await get_user(user_name)

    payload = {
        "airtime_amount": amount,
        "mobile": number,
        "operator_id": operator_id,
        "app_version": APP_VERSION,
        "imei_no": user["imei_no"],
        "ip_address": user["ip_address"],
        "os_detail": OS_DETAIL,
        "user_id": user["user_id"],
        "user_name": user_name,
        "wallet_type": WALLET_TYPE
    }

    headers = {
        "Authorization": f"Bearer {token}",
        "Content-Type": "application/json"
    }

    response = await client.post(TARGET_URL, json=payload, headers=headers)

    # 🔁 retry if token expired
    if response.status_code == 401:
        token = await login_user(user)
        headers["Authorization"] = f"Bearer {token}"
        response = await client.post(TARGET_URL, json=payload, headers=headers)

    result = response.json()

    msg = ""
    txn_id = ""
    status = "failed"

    # 🔍 parse response
    if isinstance(result, dict) and "Transaction_Status" in result:
        msg = result.get("Message", "")
        txn_id = result.get("TXN_ID", "")
    else:
        msg = result.get("message", "")
        match = re.search(r"TnxID:(\d+)", msg)
        txn_id = match.group(1) if match else ""

    # 🔍 status detect
    if "SUCCESS" in msg.upper():
        status = "success"
    elif "same mobile" in msg.lower():
        status = "duplicate"

    # 💾 SAVE
    await save_recharge(
        user_name,
        user["user_id"],
        user.get("full_name"),
        number,
        operator_name,     # original input (log এর জন্য)
        operator_id,
        amount,
        status,
        txn_id,
        msg
    )

    return {
        "status": status,
        "txn_id": txn_id,
        "message": msg
    }