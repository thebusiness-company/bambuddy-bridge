import httpx


class BambuddyClient:
    def __init__(self, base_url: str, api_key: str, timeout: float = 5.0):
        self.base_url = base_url.rstrip("/")
        self.timeout = timeout
        self.headers = {"X-API-Key": api_key}

    def _client(self) -> httpx.AsyncClient:
        return httpx.AsyncClient(
            base_url=self.base_url, headers=self.headers, timeout=self.timeout
        )

    async def get_printers(self) -> list:
        async with self._client() as c:
            r = await c.get("/api/v1/printers/")
            r.raise_for_status()
            data = r.json()
        if isinstance(data, dict):
            data = data.get("items") or data.get("printers") or []
        return data

    async def check_health(self) -> dict:
        """-> {status, printer_count} (status 'ok' or an error string)."""
        try:
            printers = await self.get_printers()
            return {"status": "ok", "printer_count": len(printers)}
        except httpx.HTTPStatusError as e:
            return {
                "status": f"error: HTTP {e.response.status_code}",
                "printer_count": None,
            }
        except Exception as e:
            return {
                "status": f"unreachable: {type(e).__name__}: {e}",
                "printer_count": None,
            }
