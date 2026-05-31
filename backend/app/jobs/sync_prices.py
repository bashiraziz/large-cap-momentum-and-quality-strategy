import asyncio
from datetime import date, timedelta

from app.db import SessionLocal, init_db
from app.services.price_service import sync_price_history
from app.services.universe_service import STARTER_UNIVERSE


async def main() -> None:
    init_db()
    with SessionLocal() as db:
        tickers = [row["ticker"] for row in STARTER_UNIVERSE]
        await sync_price_history(db, tickers, date.today() - timedelta(days=365 * 3), date.today(), "polygon")


if __name__ == "__main__":
    asyncio.run(main())

