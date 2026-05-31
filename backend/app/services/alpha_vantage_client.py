from datetime import date

import httpx


class AlphaVantagePriceProvider:
    def __init__(self, api_key: str) -> None:
        self.api_key = api_key

    async def get_daily_bars(self, ticker: str, start_date: date, end_date: date) -> list[dict]:
        if not self.api_key:
            return []
        params = {
            "function": "TIME_SERIES_DAILY_ADJUSTED",
            "symbol": ticker,
            "outputsize": "full",
            "apikey": self.api_key,
        }
        async with httpx.AsyncClient(timeout=30) as client:
            response = await client.get("https://www.alphavantage.co/query", params=params)
            response.raise_for_status()
            payload = response.json()
        series = payload.get("Time Series (Daily)", {})
        rows: list[dict] = []
        for raw_date, values in series.items():
            current_date = date.fromisoformat(raw_date)
            if current_date < start_date or current_date > end_date:
                continue
            rows.append(
                {
                    "date": current_date.isoformat(),
                    "open": float(values["1. open"]),
                    "high": float(values["2. high"]),
                    "low": float(values["3. low"]),
                    "close": float(values["4. close"]),
                    "adjusted_close": float(values["5. adjusted close"]),
                    "volume": float(values["6. volume"]),
                    "vwap": None,
                }
            )
        rows.sort(key=lambda row: row["date"])
        return rows

