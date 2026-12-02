from fastapi import APIRouter

router = APIRouter(prefix="/expenses", tags=["expenses"])


@router.get("")
async def expenses_status():
    return {"module": "expenses", "status": "placeholder", "available_in": "sprint 3"}
