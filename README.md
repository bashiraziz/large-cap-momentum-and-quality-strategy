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

## User Guide

## Draft Sharia-Screened Universe Wording

If the app later adds an optional Sharia-screened universe, use neutral product wording that does not imply affiliation with SP Funds, S&P Dow Jones Indices, or AAOIFI.

Preferred UI wording:

- Feature name: `U.S. Sharia-Style Screened Universe`
- Subtitle: `Internal research universe using a published-rules-inspired screening framework`
- Status badge: `Draft methodology`
- Short helper text: `Applies business-activity and financial screens defined in this repo's methodology document.`
- Opt-in note: `Optional universe. Additional stricter screens, including the receivables screen, are user-selected and not enabled by default.`

Avoid in UI/product naming:

- `SPUS-style screened universe`
- `S&P Shariah-style universe`
- anything that implies endorsement, licensing, or official certification

Suggested disclaimer block:

> This screening framework is an internal research methodology informed by publicly available Sharia screening frameworks. It is not affiliated with, endorsed by, certified by, or licensed by SP Funds, S&P Dow Jones Indices, or AAOIFI. It is a research tool only and does not constitute religious, legal, tax, or investment advice.

Suggested optional receivables-screen wording:

- Setting label: `Accounts Receivable Screen`
- Setting help text: `Optional stricter screen. Excludes companies only when enabled.`
- Threshold label: `Receivables / Market Value Threshold`
- Supported thresholds: `30%`, `33%`, `33.33%`, `49%`

Methodology draft:

- [`SHARIA_SCREENING_METHODOLOGY.md`](/abs/path/c:/Users/user/Documents/github/large-cap-momentum-and-quality-strategy/SHARIA_SCREENING_METHODOLOGY.md)

### Model Page

The `/model` page has two main tables:

- `Current Model Portfolio`: what the strategy currently holds after the latest rebalance
- `Latest Factor Scores`: how the screened universe was scored before the portfolio was chosen

The page also shows a summary line such as:

- `25 holdings selected from a 250-stock screened universe in the latest rebalance`

This means:

- `250` stocks were screened
- `25` stocks passed selection and were included in the target portfolio

### Current Model Portfolio Columns

- `Rank`
  - Computed by sorting eligible names by final score, highest first.
  - Purpose: show relative strength within the final selected portfolio.
  - Tells the user which holdings ranked strongest in the latest rebalance.
- `Ticker`
  - Pulled from the stored market symbol.
  - Purpose: identify the exact security.
  - Tells the user which stock or ETF the row represents.
- `Company`
  - Pulled from the ticker master record.
  - Purpose: provide a human-readable name.
  - Tells the user which business sits behind the symbol.
- `Weight`
  - Computed in the portfolio-selection step using equal-weight sizing capped by `max_position_weight`.
  - Purpose: show target allocation.
  - Tells the user how much of the model portfolio belongs in the name.
- `Action`
  - Computed by comparing the latest portfolio with the previous rebalance.
  - Purpose: show what changed.
  - Tells the user whether the name was added, kept, removed, or whether capital stayed in cash.
- `Data`
  - Resolved from the latest stored price source and fundamentals source for the ticker.
  - Purpose: make data provenance visible.
  - Tells the user whether the row is backed by live prices, SEC filings, fallback data, or missing inputs.
- `Reason`
  - Built from the factor results and rebalance action.
  - Purpose: summarize the decision in plain English.
  - Tells the user why the model added, kept, or removed the stock.

### Latest Factor Scores Columns

- `Ticker / Company`
  - Pulled from the stored security master and scored-universe row.
  - Purpose: identify the stock being scored.
  - Tells the user which company the factor row belongs to.
- `Final`
  - Computed as `0.60 * momentum + 0.25 * quality + 0.10 * trend + 0.05 * risk`.
  - Purpose: create the overall ranking number.
  - Tells the user the stock's total model strength versus peers.
- `Momentum`
  - Computed from ranked `12-1`, `6-1`, and `3-month` momentum signals with `50% / 30% / 20%` weights.
  - Purpose: capture medium-term price leadership.
  - Tells the user whether the stock has strong relative price momentum.
- `Quality`
  - Computed from revenue growth, EPS growth, free-cash-flow margin, and positive FCF / net income checks.
  - Purpose: measure business quality.
  - Tells the user whether fundamentals help or hurt the stock's rank.
- `Trend`
  - Computed from price vs. 200-day moving average and 50-day moving average vs. 200-day moving average.
  - Purpose: confirm momentum with technical trend structure.
  - Tells the user whether the stock's trend is technically supportive.
- `Risk`
  - Computed as the negative z-score of 126-day realized volatility.
  - Purpose: modestly penalize more volatile names.
  - Tells the user whether volatility improves or drags the rank.
- `12-1 Mom`
  - Computed as `price 21 trading days ago / price 252 trading days ago - 1`.
  - Purpose: expose the classic long-horizon momentum input.
  - Tells the user the stock's raw momentum before composite scoring.
- `FCF Margin`
  - Computed as `free_cash_flow / revenue`.
  - Purpose: measure cash-generation efficiency.
  - Tells the user whether the company converts revenue into free cash flow effectively.
- `Liab / Assets`
  - Computed as `total_liabilities / total_assets` from the latest available SEC annual balance-sheet data.
  - Purpose: show balance-sheet leverage in a simple ratio.
  - Tells the user what share of the company's asset base is financed by liabilities. Higher percentages generally mean more leverage.
- `Data`
  - Resolved from the latest stored price and fundamentals sources used for the row.
  - Purpose: show input provenance.
  - Tells the user how complete and trustworthy the row's inputs are.
- `Status`
  - Computed from the filter rules: market cap, average dollar volume, momentum availability, 200-day trend, and positive FCF / net income when fundamentals are complete.
  - Purpose: separate ranked names from actually eligible names.
  - Tells the user whether the stock passed the model's selection rules or why it failed.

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

### Recommended Topology

- Database: Neon Postgres
- Backend: Railway
- Frontend: Vercel

### Railway Backend

Deploy the `backend/` directory to Railway.

Repo deployment files:

- [`backend/railway.toml`](/abs/path/c:/Users/user/Documents/github/large-cap-momentum-and-quality-strategy/backend/railway.toml)
- [`backend/railway.json`](/abs/path/c:/Users/user/Documents/github/large-cap-momentum-and-quality-strategy/backend/railway.json)
- [`backend/.env.railway.example`](/abs/path/c:/Users/user/Documents/github/large-cap-momentum-and-quality-strategy/backend/.env.railway.example)

Railway service settings for this monorepo:

- Root Directory: `/backend`
- Config-as-Code path: `/backend/railway.toml`
- Health check path: `/api/health`

Railway environment variables:

- `DATABASE_URL`  # Neon pooled connection string
- `POLYGON_API_KEY`  # Massive / Polygon API key
- `POLYGON_REQUESTS_PER_MINUTE`
- `POLYGON_MAX_RETRIES`
- `ALPHA_VANTAGE_API_KEY`
- `OPENAI_API_KEY`
- `FRONTEND_ORIGIN`
- `APP_ENV=production`
- `DEFAULT_UNIVERSE=russell_1000_subset`
- `RUSSELL_1000_SUBSET_SIZE=250`
- `DEFAULT_CASH_PROXY=SGOV`
- `MAX_BACKTEST_YEARS=2`
- `ALLOW_SYNTHETIC_FALLBACK=false`
- `ALLOW_SAMPLE_FUNDAMENTALS_FALLBACK=false`

### Vercel Frontend

Deploy the `frontend/` directory to Vercel.

Repo deployment file:

- [`frontend/.env.vercel.example`](/abs/path/c:/Users/user/Documents/github/large-cap-momentum-and-quality-strategy/frontend/.env.vercel.example)

Vercel project settings:

- Root Directory: `frontend`

Vercel environment variable:

```env
NEXT_PUBLIC_API_BASE_URL=https://your-railway-backend.up.railway.app
```

All frontend API access is centralized in `frontend/lib/api.ts`.

### Deployment Order

1. Create the Neon database.
2. Copy the Neon pooled `DATABASE_URL` into Railway.
3. Deploy the backend to Railway.
4. Generate the Railway public domain.
5. Copy the Railway public URL into Vercel as `NEXT_PUBLIC_API_BASE_URL`.
6. Deploy the frontend to Vercel.
7. Copy the final Vercel production origin into Railway as `FRONTEND_ORIGIN`.

### CLI Note

This machine appears to have Railway and Vercel CLI support available, but the repo does not depend on local CLI deployment. The repo-side configuration above is enough to deploy through the Railway and Vercel dashboards if needed.
