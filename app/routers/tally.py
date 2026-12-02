from fastapi import APIRouter

router = APIRouter(prefix="/tally", tags=["tally"])


@router.get("")
async def tally_status():
    return {"module": "tally", "status": "placeholder", "available_in": "sprint 4"}
