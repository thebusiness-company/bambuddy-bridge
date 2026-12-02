from fastapi import APIRouter

router = APIRouter(prefix="/pos", tags=["pos"])


@router.get("")
async def pos_status():
    return {"module": "pos", "status": "placeholder", "available_in": "sprint 3"}
