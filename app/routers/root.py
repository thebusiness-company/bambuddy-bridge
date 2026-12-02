from fastapi import APIRouter

router = APIRouter()


@router.get("/")
async def root():
    return {"service": "bambuddy-bridge", "sprint": 1, "status": "ok"}
