from __future__ import annotations

import json
from datetime import date
from pathlib import Path

import httpx

ANNUAL_FORMS = {"10-K", "10-K/A", "20-F", "20-F/A", "40-F", "40-F/A"}
USD_UNITS_PREFIX = "USD"
EPS_UNITS_PREFIX = "USD-per-shares"
SHARES_UNITS_PREFIX = "shares"

REVENUE_CONCEPTS = [
    "RevenueFromContractWithCustomerExcludingAssessedTax",
    "RevenueFromContractWithCustomerIncludingAssessedTax",
    "SalesRevenueNet",
    "Revenues",
]
NET_INCOME_CONCEPTS = ["NetIncomeLoss", "ProfitLoss"]
EPS_CONCEPTS = [
    "EarningsPerShareDiluted",
    "EarningsPerShareBasicAndDiluted",
    "EarningsPerShareBasic",
]
OPERATING_CASH_FLOW_CONCEPTS = [
    "NetCashProvidedByUsedInOperatingActivities",
    "NetCashProvidedByUsedInOperatingActivitiesContinuingOperations",
]
CAPEX_CONCEPTS = [
    "PaymentsToAcquirePropertyPlantAndEquipment",
    "PropertyPlantAndEquipmentAdditions",
    "CapitalExpendituresIncurredButNotYetPaid",
]
FREE_CASH_FLOW_CONCEPTS = ["FreeCashFlow"]
SHARES_OUTSTANDING_CONCEPTS = ["EntityCommonStockSharesOutstanding", "CommonStockSharesOutstanding"]
TOTAL_ASSETS_CONCEPTS = ["Assets"]
TOTAL_LIABILITIES_CONCEPTS = [
    "Liabilities",
    "LiabilitiesCurrentAndNoncurrent",
]


def _parse_date(value: str | None) -> date | None:
    if not value:
        return None
    try:
        return date.fromisoformat(value)
    except ValueError:
        return None


def _duration_days(fact: dict) -> int | None:
    start_date = _parse_date(fact.get("start"))
    end_date = _parse_date(fact.get("end"))
    if start_date is None or end_date is None:
        return None
    return (end_date - start_date).days


def _is_annual_duration_fact(fact: dict) -> bool:
    end_date = _parse_date(fact.get("end"))
    if end_date is None:
        return False
    form = str(fact.get("form") or "")
    fiscal_period = str(fact.get("fp") or "")
    if form not in ANNUAL_FORMS and fiscal_period != "FY":
        return False
    duration = _duration_days(fact)
    return duration is not None and 300 <= duration <= 430


def _is_annual_instant_fact(fact: dict) -> bool:
    end_date = _parse_date(fact.get("end"))
    if end_date is None:
        return False
    form = str(fact.get("form") or "")
    fiscal_period = str(fact.get("fp") or "")
    return form in ANNUAL_FORMS or fiscal_period == "FY"


class SecEdgarClient:
    def __init__(self, user_agent: str) -> None:
        self.user_agent = user_agent
        self._ticker_cache: dict[str, str] | None = None

    def _headers(self) -> dict[str, str]:
        return {
            "User-Agent": self.user_agent,
            "Accept-Encoding": "gzip, deflate",
        }

    async def get_company_tickers(self) -> list[dict]:
        async with httpx.AsyncClient(headers=self._headers(), timeout=30) as client:
            response = await client.get("https://www.sec.gov/files/company_tickers.json")
            response.raise_for_status()
            payload = response.json()
        if isinstance(payload, dict):
            return list(payload.values())
        return payload

    async def resolve_cik(self, ticker: str) -> str | None:
        if self._ticker_cache is None:
            items = await self.get_company_tickers()
            self._ticker_cache = {
                str(item.get("ticker", "")).upper(): str(item.get("cik_str", "")).zfill(10)
                for item in items
                if item.get("ticker") and item.get("cik_str") is not None
            }
        return self._ticker_cache.get(ticker.upper())

    async def get_company_facts(self, cik: str) -> dict:
        async with httpx.AsyncClient(headers=self._headers(), timeout=30) as client:
            response = await client.get(f"https://data.sec.gov/api/xbrl/companyfacts/CIK{cik}.json")
            response.raise_for_status()
            return response.json()

    def _select_fact_map(
        self,
        taxonomy_facts: dict,
        concepts: list[str],
        *,
        unit_prefix: str,
        instant: bool = False,
    ) -> dict[date, dict]:
        selected: dict[date, dict] = {}

        for priority, concept in enumerate(concepts):
            concept_units = taxonomy_facts.get(concept, {}).get("units", {})
            for unit_name, facts in concept_units.items():
                if not str(unit_name).startswith(unit_prefix):
                    continue
                for fact in facts:
                    fact_is_valid = _is_annual_instant_fact(fact) if instant else _is_annual_duration_fact(fact)
                    if not fact_is_valid:
                        continue
                    end_date = _parse_date(fact.get("end"))
                    if end_date is None or fact.get("val") is None:
                        continue

                    filed_date = _parse_date(fact.get("filed"))
                    candidate = {
                        "value": float(fact["val"]),
                        "concept_priority": priority,
                        "filed_date": filed_date or end_date,
                        "fiscal_year": int(fact["fy"]) if fact.get("fy") is not None else end_date.year,
                        "fiscal_period": str(fact.get("fp") or ("FY" if not instant else "")) or None,
                    }
                    existing = selected.get(end_date)
                    if existing is None:
                        selected[end_date] = candidate
                        continue
                    if candidate["concept_priority"] < existing["concept_priority"] or (
                        candidate["concept_priority"] == existing["concept_priority"]
                        and candidate["filed_date"] >= existing["filed_date"]
                    ):
                        selected[end_date] = candidate

        return selected

    def extract_fundamentals(self, company_facts: dict) -> list[dict]:
        facts = company_facts.get("facts", {})
        us_gaap = facts.get("us-gaap", {})
        dei = facts.get("dei", {})

        revenue_map = self._select_fact_map(us_gaap, REVENUE_CONCEPTS, unit_prefix=USD_UNITS_PREFIX)
        net_income_map = self._select_fact_map(us_gaap, NET_INCOME_CONCEPTS, unit_prefix=USD_UNITS_PREFIX)
        eps_map = self._select_fact_map(us_gaap, EPS_CONCEPTS, unit_prefix=EPS_UNITS_PREFIX)
        operating_cash_flow_map = self._select_fact_map(
            us_gaap,
            OPERATING_CASH_FLOW_CONCEPTS,
            unit_prefix=USD_UNITS_PREFIX,
        )
        capex_map = self._select_fact_map(us_gaap, CAPEX_CONCEPTS, unit_prefix=USD_UNITS_PREFIX)
        free_cash_flow_map = self._select_fact_map(us_gaap, FREE_CASH_FLOW_CONCEPTS, unit_prefix=USD_UNITS_PREFIX)
        shares_map = self._select_fact_map(dei, SHARES_OUTSTANDING_CONCEPTS, unit_prefix=SHARES_UNITS_PREFIX, instant=True)
        total_assets_map = self._select_fact_map(us_gaap, TOTAL_ASSETS_CONCEPTS, unit_prefix=USD_UNITS_PREFIX, instant=True)
        total_liabilities_map = self._select_fact_map(
            us_gaap,
            TOTAL_LIABILITIES_CONCEPTS,
            unit_prefix=USD_UNITS_PREFIX,
            instant=True,
        )
        if not shares_map:
            shares_map = self._select_fact_map(
                us_gaap,
                SHARES_OUTSTANDING_CONCEPTS,
                unit_prefix=SHARES_UNITS_PREFIX,
                instant=True,
            )

        all_periods = sorted(
            set(revenue_map)
            | set(net_income_map)
            | set(eps_map)
            | set(operating_cash_flow_map)
            | set(capex_map)
            | set(free_cash_flow_map)
            | set(total_assets_map)
            | set(total_liabilities_map)
        )

        results: list[dict] = []
        for period_end_date in all_periods:
            revenue = revenue_map.get(period_end_date, {}).get("value")
            net_income = net_income_map.get(period_end_date, {}).get("value")
            eps = eps_map.get(period_end_date, {}).get("value")
            operating_cash_flow = operating_cash_flow_map.get(period_end_date, {}).get("value")
            capex_value = capex_map.get(period_end_date, {}).get("value")
            capital_expenditures = -abs(capex_value) if capex_value is not None else None
            free_cash_flow = free_cash_flow_map.get(period_end_date, {}).get("value")
            if free_cash_flow is None and operating_cash_flow is not None and capital_expenditures is not None:
                free_cash_flow = operating_cash_flow + capital_expenditures

            shares_outstanding = shares_map.get(period_end_date, {}).get("value")
            total_assets = total_assets_map.get(period_end_date, {}).get("value")
            total_liabilities = total_liabilities_map.get(period_end_date, {}).get("value")

            metadata_sources = [
                revenue_map.get(period_end_date),
                net_income_map.get(period_end_date),
                eps_map.get(period_end_date),
                operating_cash_flow_map.get(period_end_date),
                free_cash_flow_map.get(period_end_date),
                shares_map.get(period_end_date),
                total_assets_map.get(period_end_date),
                total_liabilities_map.get(period_end_date),
            ]
            metadata = next((item for item in metadata_sources if item is not None), None)
            fiscal_year = metadata.get("fiscal_year") if metadata else period_end_date.year
            fiscal_period = metadata.get("fiscal_period") if metadata else "FY"

            if all(
                value is None
                for value in (
                    revenue,
                    net_income,
                    eps,
                    operating_cash_flow,
                    capital_expenditures,
                    free_cash_flow,
                    shares_outstanding,
                    total_assets,
                    total_liabilities,
                )
            ):
                continue

            results.append(
                {
                    "period_end_date": period_end_date,
                    "fiscal_year": int(fiscal_year) if fiscal_year is not None else period_end_date.year,
                    "fiscal_period": fiscal_period or "FY",
                    "revenue": revenue,
                    "net_income": net_income,
                    "eps": eps,
                    "operating_cash_flow": operating_cash_flow,
                    "capital_expenditures": capital_expenditures,
                    "free_cash_flow": free_cash_flow,
                    "shares_outstanding": shares_outstanding,
                    "total_assets": total_assets,
                    "total_liabilities": total_liabilities,
                }
            )

        return results

    def load_cached_company_tickers(self, cache_path: Path) -> list[dict]:
        if not cache_path.exists():
            return []
        return json.loads(cache_path.read_text(encoding="utf-8"))
