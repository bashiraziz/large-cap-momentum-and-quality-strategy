import json
from pathlib import Path

import httpx


class SecEdgarClient:
    def __init__(self, user_agent: str) -> None:
        self.user_agent = user_agent

    async def get_company_tickers(self) -> list[dict]:
        async with httpx.AsyncClient(headers={"User-Agent": self.user_agent}, timeout=30) as client:
            response = await client.get("https://www.sec.gov/files/company_tickers.json")
            response.raise_for_status()
            payload = response.json()
        if isinstance(payload, dict):
            return list(payload.values())
        return payload

    async def resolve_cik(self, ticker: str) -> str | None:
        company_tickers = await self.get_company_tickers()
        ticker_upper = ticker.upper()
        for item in company_tickers:
            if item.get("ticker", "").upper() == ticker_upper:
                return str(item.get("cik_str", "")).zfill(10)
        return None

    async def get_company_facts(self, cik: str) -> dict:
        async with httpx.AsyncClient(headers={"User-Agent": self.user_agent}, timeout=30) as client:
            response = await client.get(f"https://data.sec.gov/api/xbrl/companyfacts/CIK{cik}.json")
            response.raise_for_status()
            return response.json()

    def extract_fundamentals(self, company_facts: dict) -> list[dict]:
        us_gaap = company_facts.get("facts", {}).get("us-gaap", {})
        revenue_units = us_gaap.get("RevenueFromContractWithCustomerExcludingAssessedTax", {}).get("units", {})
        revenue_rows = revenue_units.get("USD", [])
        results: list[dict] = []
        for row in revenue_rows:
            if "end" not in row:
                continue
            results.append({"period_end_date": row["end"], "revenue": row.get("val")})
        return results

    def load_cached_company_tickers(self, cache_path: Path) -> list[dict]:
        if not cache_path.exists():
            return []
        return json.loads(cache_path.read_text(encoding="utf-8"))

