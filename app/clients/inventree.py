import httpx


class InvenTreeClient:
    def __init__(self, base_url: str, token: str, timeout: float = 5.0):
        self.base_url = base_url.rstrip("/")
        self.timeout = timeout
        self.headers = {"Authorization": f"Token {token}"}

    def _client(self) -> httpx.AsyncClient:
        return httpx.AsyncClient(
            base_url=self.base_url, headers=self.headers, timeout=self.timeout
        )

    async def check_health(self) -> dict:
        """GET /api/ -> {status, version} (status 'ok' or an error string)."""
        try:
            async with self._client() as c:
                r = await c.get("/api/")
                r.raise_for_status()
                data = r.json()
            return {"status": "ok", "version": data.get("version")}
        except httpx.HTTPStatusError as e:
            return {"status": f"error: HTTP {e.response.status_code}", "version": None}
        except Exception as e:
            return {"status": f"unreachable: {type(e).__name__}: {e}", "version": None}
