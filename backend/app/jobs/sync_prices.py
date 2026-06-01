import asyncio
from datetime import date, timedelta

from app.db import SessionLocal, init_db
from app.services.price_service import sync_price_history
from app.services.universe_service import get_universe_price_sync_tickers


async def main() -> None:
    init_db()
    with SessionLocal() as db:
        tickers = get_universe_price_sync_tickers(db)
        results = await sync_price_history(db, tickers, date.today() - timedelta(days=365 * 3), date.today(), "polygon")
        stored = sum(int(item.get("stored", 0)) for item in results.values())
        with_data = sum(1 for item in results.values() if item.get("source"))
        print(
            f"Price sync completed for {len(tickers)} tickers. "
            f"{with_data} returned provider data and {stored} new price bars were stored."
        )


if __name__ == "__main__":
    asyncio.run(main())
