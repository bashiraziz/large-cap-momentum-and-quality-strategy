import asyncio

from app.db import SessionLocal, init_db
from app.services.fundamentals_service import sync_fundamentals
from app.services.universe_service import STARTER_UNIVERSE


async def main() -> None:
    init_db()
    with SessionLocal() as db:
        tickers = [row["ticker"] for row in STARTER_UNIVERSE if row["sector"] != "ETF"]
        await sync_fundamentals(db, tickers, "sec_edgar")


if __name__ == "__main__":
    asyncio.run(main())
