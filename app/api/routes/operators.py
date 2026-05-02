from fastapi import APIRouter, Header

from app.utils.security import verify_api_key
from app.utils.constants import OPERATORS

router = APIRouter()


@router.get("/myapi/operators")
async def get_operators(x_api_key: str = Header(None)):
    verify_api_key(x_api_key)

    data = []

    for name, op_id in OPERATORS.items():
        data.append({
            "operator_name": name,
            "operator_id": op_id
        })

    return {
        "data": data
    }