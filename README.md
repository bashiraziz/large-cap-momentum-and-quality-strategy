# Porterhouse-Inspired Equity Momentum + Quality Model

This app implements a Porterhouse-inspired large-cap momentum and quality model using transparent public rules. It does not replicate, license, or claim access to Ritholtz Wealth Management, Franklin Templeton, Canvas, or O'Shaughnessy Asset Management proprietary models, holdings, tax rules, or client-specific SMA logic.

Educational and research tool only. Not financial advice. No investment recommendation is made. Always consult a qualified financial adviser before making investment decisions.

Note: Polygon has rebranded to Massive. In this repo, environment variables and provider identifiers still use the name `POLYGON` for compatibility, but the current docs and account site are at `https://massive.com/` and `https://massive.com/docs`.

## Overview

This monorepo contains:

- `backend/`: FastAPI, SQLAlchemy, pandas-based quant engine, PostgreSQL support, explicit sample-data mode for local demos.
- `frontend/`: Next.js App Router dashboard for model portfolio, backtests, data health, and stock explanations.

The core model is deterministic and auditable:

- large-cap U.S. equity universe
- momentum ranking
- fundamental quality checks
- monthly rebalance
- trend confirmation
- modest volatility penalty
- cash or Treasury proxy fallback
- backtesting and explainability

## Local Setup

### Backend

```bash
cd backend
python -m venv .venv
# Windows PowerShell:
# .venv\Scripts\Activate.ps1
pip install -r requirements.txt
copy .env.example .env
uvicorn app.main:app --reload
```

### Frontend

```bash
cd frontend
npm install
copy .env.example .env.local
npm run dev
```

### Database

Set `DATABASE_URL` in `backend/.env`. PostgreSQL is the intended target, but the backend also supports SQLite for quick local testing.

Optional local Postgres:

```yaml
services:
  postgres:
    image: postgres:16
    environment:
      POSTGRES_USER: postgres
      POSTGRES_PASSWORD: postgres
      POSTGRES_DB: porterhouse_model
    ports:
      - "5432:5432"
```

## Seed and Run

For a demo-only local run with sample data:

```bash
cd backend
python scripts/seed_universe.py
python scripts/seed_sample_data.py
```

For a more useful local run with live prices:

```bash
cd backend
python scripts/seed_universe.py
uvicorn app.main:app --reload
```

Then, with `POLYGON_API_KEY` set in `backend/.env`, sync live prices:

```bash
cd backend
python -m app.jobs.sync_prices
```

If you are using the free Polygon / Massive plan, price syncs are intentionally paced to respect the configured request limit.

Then:

- `GET /api/health`
- `POST /api/universe/seed`
- `POST /api/data/sync-prices`
- `POST /api/data/sync-fundamentals`
- `POST /api/strategy/run-rebalance`
- `POST /api/backtest/run`

## Testing

Backend:

```bash
cd backend
pytest
ruff check .
```

Frontend:

```bash
cd frontend
npm run lint
npm run build
```

## Deployment

### Railway Backend

- Deploy `backend/`
- Set:
  - `DATABASE_URL`
  - `POLYGON_API_KEY`  # Massive / Polygon API key
  - `ALPHA_VANTAGE_API_KEY`
  - `OPENAI_API_KEY`
  - `FRONTEND_ORIGIN`
  - `APP_ENV=production`
- Start command:

```bash
uvicorn app.main:app --host 0.0.0.0 --port ${PORT}
```

### Vercel Frontend

- Deploy `frontend/`
- Set:

```env
NEXT_PUBLIC_API_BASE_URL=https://your-railway-backend.up.railway.app
```

All API access is centralized in `frontend/lib/api.ts`.
