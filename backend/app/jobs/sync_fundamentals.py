import asyncio

from app.db import SessionLocal, init_db
from app.services.fundamentals_service import sync_fundamentals
from app.services.universe_service import get_universe_equity_tickers


async def main() -> None:
    init_db()
    with SessionLocal() as db:
        tickers = get_universe_equity_tickers(db)
        results = await sync_fundamentals(db, tickers, "sec_edgar")
        stored = sum(int(item.get("stored", 0)) for item in results.values())
        updated = sum(int(item.get("updated", 0)) for item in results.values())
        with_data = sum(1 for item in results.values() if item.get("source"))
        print(
            f"Fundamentals sync completed for {len(tickers)} tickers. "
            f"{with_data} returned SEC filing data, {stored} new fundamentals rows were stored, "
            f"and {updated} existing rows were refreshed."
        )


if __name__ == "__main__":
    asyncio.run(main())
