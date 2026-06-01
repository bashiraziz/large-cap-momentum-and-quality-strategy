from datetime import date

from app.db import SessionLocal, init_db
from app.schemas import RebalanceRequest
from app.services.strategy_engine import run_rebalance


def main() -> None:
    init_db()
    with SessionLocal() as db:
        run = run_rebalance(db, RebalanceRequest(rebalance_date=date.today()))
        print(
            f"Rebalance completed for {run.universe_name} on {run.rebalance_date}. "
            f"Run id {run.id}, cash weight {run.cash_weight:.2%}, turnover {run.turnover:.2%}."
        )


if __name__ == "__main__":
    main()
