from datetime import date

from app.db import SessionLocal, init_db
from app.schemas import RebalanceRequest
from app.services.strategy_engine import run_rebalance


def main() -> None:
    init_db()
    with SessionLocal() as db:
        run_rebalance(db, RebalanceRequest(rebalance_date=date.today()))


if __name__ == "__main__":
    main()

