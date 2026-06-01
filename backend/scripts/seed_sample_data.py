import asyncio
from datetime import date, timedelta
from pathlib import Path
import sys

sys.path.append(str(Path(__file__).resolve().parents[1]))

from app.db import SessionLocal, init_db
from app.schemas import RebalanceRequest
from app.services.fundamentals_service import sync_fundamentals
from app.services.price_service import sync_price_history
from app.services.strategy_engine import run_rebalance
from app.services.universe_service import STARTER_UNIVERSE, STARTER_UNIVERSE_NAME, seed_universe


async def main() -> None:
    init_db()
    with SessionLocal() as db:
        seed_universe(db, STARTER_UNIVERSE_NAME)
        tickers = [row["ticker"] for row in STARTER_UNIVERSE]
        equity_tickers = [row["ticker"] for row in STARTER_UNIVERSE if row["sector"] != "ETF"]
        await sync_price_history(db, tickers, date.today() - timedelta(days=365 * 4), date.today(), "synthetic")
        await sync_fundamentals(db, equity_tickers, "sample")
        run_rebalance(db, RebalanceRequest(rebalance_date=date.today(), universe_name=STARTER_UNIVERSE_NAME))
        print("Seeded sample universe, price history, fundamentals, and one rebalance run.")


if __name__ == "__main__":
    asyncio.run(main())
