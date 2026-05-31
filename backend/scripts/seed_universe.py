from pathlib import Path
import sys

sys.path.append(str(Path(__file__).resolve().parents[1]))

from app.db import SessionLocal, init_db
from app.services.strategy_engine import ensure_default_strategy_config
from app.services.universe_service import seed_universe


def main() -> None:
    init_db()
    with SessionLocal() as db:
        ensure_default_strategy_config(db)
        seeded = seed_universe(db)
        print(f"Seeded {seeded} universe memberships.")


if __name__ == "__main__":
    main()
