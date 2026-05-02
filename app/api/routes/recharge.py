from fastapi import APIRouter, HTTPException, Header
from pydantic import BaseModel, Field

from app.services.recharge_service import process_recharge
from app.utils.helpers import format_number
from app.core.config import API_SECRET_KEY

router = APIRouter()


# 🔥 Request Model
class RechargeRequest(BaseModel):
    USER_NAME: str
    PASSWORD: str
    number: str
    operator: str
    amount: float = Field(gt=0)


@router.post("/myapi/makerecharge")
async def make_recharge(
    body: RechargeRequest,
    x_api_key: str = Header(None)
):

    # 🔐 API KEY CHECK
    if x_api_key != API_SECRET_KEY:
        raise HTTPException(status_code=403, detail="Forbidden")

    try:
        data = body.dict()

        # 📱 number normalize
        data["number"] = format_number(data["number"])

        result = await process_recharge(data)
        return result

    except Exception as e:
        return {
            "status": "failed",
            "txn_id": "",
            "message": str(e)
        }