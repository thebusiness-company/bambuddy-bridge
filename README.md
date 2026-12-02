# bambuddy-bridge

FastAPI + SQLite bridge between **InvenTree** and **Bambuddy** (Raspberry Pi 5, port `8085`).

**Sprint 1:** scaffold, config, DB schema, API clients, Docker, `/health`.
Poller, POS checkout and Tally export arrive in Sprints 2–4.

## Run (Docker, Pi 5)
```
cp .env.example ../.env   # then edit secrets
docker compose up -d --build
curl http://localhost:8085/health
```
SQLite lives in `./data/bridge.db` (mounted to `/app/data`).

## Local dev / tests
```
pip install -r requirements.txt
pytest
DB_PATH=./data/bridge.db uvicorn app.main:app --port 8085
```
Locally, settings are read from `./.env`; in Docker from compose `env_file: ../.env`.

## Endpoints
- `GET /health` → `{bridge, db, inventree:{status,version}, bambuddy:{status,printer_count}}`. Returns 200 while bridge is up; upstream failures appear as error strings.
- `GET /`, `/pos`, `/expenses`, `/tally` → placeholder JSON.

## Rule
InvenTree is the source of truth for `SP-xxx` spools; the bridge never auto-creates spools from Bambuddy.
