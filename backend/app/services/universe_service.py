from datetime import date

from sqlalchemy import select
from sqlalchemy.orm import Session

from app.models import Ticker, UniverseMembership

STARTER_UNIVERSE: list[dict] = [
    {"ticker": "AAPL", "company_name": "Apple", "sector": "Technology", "market_cap": 3_000_000_000_000},
    {"ticker": "MSFT", "company_name": "Microsoft", "sector": "Technology", "market_cap": 3_100_000_000_000},
    {"ticker": "NVDA", "company_name": "NVIDIA", "sector": "Technology", "market_cap": 2_500_000_000_000},
    {"ticker": "GOOGL", "company_name": "Alphabet", "sector": "Communication Services", "market_cap": 2_000_000_000_000},
    {"ticker": "AMZN", "company_name": "Amazon", "sector": "Consumer Discretionary", "market_cap": 1_900_000_000_000},
    {"ticker": "META", "company_name": "Meta Platforms", "sector": "Communication Services", "market_cap": 1_400_000_000_000},
    {"ticker": "AVGO", "company_name": "Broadcom", "sector": "Technology", "market_cap": 900_000_000_000},
    {"ticker": "LLY", "company_name": "Eli Lilly", "sector": "Health Care", "market_cap": 800_000_000_000},
    {"ticker": "JPM", "company_name": "JPMorgan Chase", "sector": "Financials", "market_cap": 600_000_000_000},
    {"ticker": "V", "company_name": "Visa", "sector": "Financials", "market_cap": 550_000_000_000},
    {"ticker": "MA", "company_name": "Mastercard", "sector": "Financials", "market_cap": 500_000_000_000},
    {"ticker": "COST", "company_name": "Costco", "sector": "Consumer Staples", "market_cap": 400_000_000_000},
    {"ticker": "XOM", "company_name": "Exxon Mobil", "sector": "Energy", "market_cap": 450_000_000_000},
    {"ticker": "UNH", "company_name": "UnitedHealth", "sector": "Health Care", "market_cap": 480_000_000_000},
    {"ticker": "HD", "company_name": "Home Depot", "sector": "Consumer Discretionary", "market_cap": 350_000_000_000},
    {"ticker": "PG", "company_name": "Procter & Gamble", "sector": "Consumer Staples", "market_cap": 380_000_000_000},
    {"ticker": "NFLX", "company_name": "Netflix", "sector": "Communication Services", "market_cap": 300_000_000_000},
    {"ticker": "CRM", "company_name": "Salesforce", "sector": "Technology", "market_cap": 280_000_000_000},
    {"ticker": "AMD", "company_name": "AMD", "sector": "Technology", "market_cap": 260_000_000_000},
    {"ticker": "ORCL", "company_name": "Oracle", "sector": "Technology", "market_cap": 350_000_000_000},
    {"ticker": "SPY", "company_name": "SPDR S&P 500 ETF", "sector": "ETF", "market_cap": 0},
    {"ticker": "IWB", "company_name": "iShares Russell 1000 ETF", "sector": "ETF", "market_cap": 0},
    {"ticker": "QQQ", "company_name": "Invesco QQQ", "sector": "ETF", "market_cap": 0},
    {"ticker": "SGOV", "company_name": "iShares 0-3 Month Treasury Bond ETF", "sector": "ETF", "market_cap": 0},
]


def seed_universe(db: Session, universe_name: str = "large_cap_us") -> int:
    effective_date = date.today()
    count = 0
    for rank, item in enumerate(STARTER_UNIVERSE, start=1):
        ticker = db.scalar(select(Ticker).where(Ticker.ticker == item["ticker"]))
        if ticker is None:
            ticker = Ticker(
                ticker=item["ticker"],
                company_name=item["company_name"],
                sector=item["sector"],
                market_cap=item["market_cap"],
                exchange="NASDAQ",
                industry=item["sector"],
                is_active=True,
            )
            db.add(ticker)
        else:
            ticker.company_name = item["company_name"]
            ticker.sector = item["sector"]
            ticker.market_cap = item["market_cap"]
            ticker.is_active = True

        existing_membership = db.scalar(
            select(UniverseMembership).where(
                UniverseMembership.universe_name == universe_name,
                UniverseMembership.ticker == item["ticker"],
                UniverseMembership.is_active.is_(True),
            )
        )
        if existing_membership is None:
            db.add(
                UniverseMembership(
                    universe_name=universe_name,
                    ticker=item["ticker"],
                    effective_date=effective_date,
                    market_cap=item["market_cap"],
                    rank_by_market_cap=rank,
                    sector=item["sector"],
                    is_active=True,
                )
            )
            count += 1
    db.commit()
    return count


def get_active_universe(db: Session, universe_name: str) -> list[UniverseMembership]:
    stmt = (
        select(UniverseMembership)
        .where(UniverseMembership.universe_name == universe_name, UniverseMembership.is_active.is_(True))
        .order_by(UniverseMembership.rank_by_market_cap.asc())
    )
    return list(db.scalars(stmt).all())

