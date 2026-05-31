import asyncio
from collections.abc import Awaitable, Callable
from datetime import date
from time import monotonic

import httpx


class AsyncRateLimiter:
    def __init__(
        self,
        requests_per_minute: int,
        *,
        time_fn: Callable[[], float] | None = None,
        sleep_fn: Callable[[float], Awaitable[None]] | None = None,
    ) -> None:
        self.requests_per_minute = max(1, requests_per_minute)
        self.min_interval_seconds = 60.0 / self.requests_per_minute
        self._next_allowed_at = 0.0
        self._time_fn = time_fn or monotonic
        self._sleep_fn = sleep_fn or asyncio.sleep

    async def wait(self) -> None:
        now = self._time_fn()
        delay = self._next_allowed_at - now
        if delay > 0:
            await self._sleep_fn(delay)
            now = self._time_fn()
        self._next_allowed_at = max(self._next_allowed_at, now) + self.min_interval_seconds


class PolygonPriceProvider:
    def __init__(
        self,
        api_key: str,
        *,
        requests_per_minute: int = 5,
        max_retries: int = 3,
        rate_limiter: AsyncRateLimiter | None = None,
    ) -> None:
        self.api_key = api_key
        self.max_retries = max(1, max_retries)
        self.rate_limiter = rate_limiter or AsyncRateLimiter(requests_per_minute)

    async def get_daily_bars(self, ticker: str, start_date: date, end_date: date) -> list[dict]:
        if not self.api_key:
            return []
        url = (
            f"https://api.polygon.io/v2/aggs/ticker/{ticker}/range/1/day/"
            f"{start_date.isoformat()}/{end_date.isoformat()}"
        )
        params = {"adjusted": "true", "sort": "asc", "apiKey": self.api_key}
        async with httpx.AsyncClient(timeout=30) as client:
            payload: dict = {}
            for attempt in range(1, self.max_retries + 1):
                await self.rate_limiter.wait()
                response = await client.get(url, params=params)
                if response.status_code != 429:
                    response.raise_for_status()
                    payload = response.json()
                    break

                retry_after_header = response.headers.get("Retry-After")
                retry_after_seconds = float(retry_after_header) if retry_after_header else 60.0 / self.rate_limiter.requests_per_minute
                if attempt == self.max_retries:
                    response.raise_for_status()
                await asyncio.sleep(retry_after_seconds)
        results = payload.get("results", [])
        return [
            {
                "date": item["t"],
                "open": item["o"],
                "high": item["h"],
                "low": item["l"],
                "close": item["c"],
                "adjusted_close": item["c"],
                "volume": item.get("v"),
                "vwap": item.get("vw"),
            }
            for item in results
        ]
