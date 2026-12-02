import asyncio
from contextlib import asynccontextmanager

from fastapi import FastAPI

from app.clients.bambuddy import BambuddyClient
from app.clients.inventree import InvenTreeClient
from app.config import get_settings
from app.db import check_db, init_db
from app.routers import expenses, pos, root, tally


@asynccontextmanager
async def lifespan(app: FastAPI):
    await init_db(get_settings().db_path)
    yield


app = FastAPI(title="bambuddy-bridge", version="0.1.0", lifespan=lifespan)

app.include_router(root.router)
app.include_router(pos.router)
app.include_router(expenses.router)
app.include_router(tally.router)


@app.get("/health")
async def health():
    s = get_settings()
    inv = InvenTreeClient(s.inventree_url, s.inventree_api_token, s.upstream_timeout)
    bam = BambuddyClient(s.bambuddy_url, s.bambuddy_api_key, s.upstream_timeout)
    db_ok, inv_h, bam_h = await asyncio.gather(
        check_db(s.db_path), inv.check_health(), bam.check_health()
    )
    # Always 200 while bridge is running; upstream failures are reported in the body.
    return {
        "bridge": "ok",
        "db": "ok" if db_ok else "error: database unavailable",
        "inventree": inv_h,
        "bambuddy": bam_h,
    }
