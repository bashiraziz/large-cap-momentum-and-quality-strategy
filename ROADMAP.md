# Roadmap

## Purpose

This file is the execution board for the project.

Use it to track:

- what is already done
- what is being worked now
- what should happen next
- what can wait
- what is blocked and why

This app implements a Porterhouse-inspired large-cap momentum and quality research model using transparent public rules. It does not replicate any proprietary strategy.

## Status

- Product state: MVP research platform
- Current biggest gap: real fundamentals are not implemented yet
- Current strength: deterministic ranking, rebalance, backtest, and UI flow are already working

## Done

- [x] Monorepo scaffold with `backend/` and `frontend/`
- [x] FastAPI backend with `/api/health` and core API routes
- [x] Next.js frontend with home, dashboard, model, backtest, stock detail, data health, and settings pages
- [x] SQLAlchemy models for prices, fundamentals, universe, rebalances, factor scores, portfolio positions, and backtests
- [x] Seeded starter large-cap universe with company names
- [x] Deterministic factor engine for momentum, trend, risk, quality, and final composite score
- [x] Monthly rebalance engine with cash proxy support
- [x] Backtest engine with equity curve and metrics
- [x] Deterministic explanation layer
- [x] Backend tests for factor, strategy, and backtest logic
- [x] Deployment scaffolding for Railway and Vercel
- [x] Company names added to the model portfolio UI
- [x] Data provenance badges added to the UI
- [x] Silent synthetic fallback disabled by default
- [x] Real-data-first price sync path wired for Polygon / Massive and Alpha Vantage fallback
- [x] Roadmap file added to the repo

## Now

Highest-value work that should be executed before anything lower-priority.

- [ ] Implement real fundamentals ingestion from SEC EDGAR
  Why: the app is not honestly useful as a momentum + quality research tool until quality inputs stop being sample data.
  Scope:
  - normalize revenue, EPS, net income, operating cash flow, capex, and free cash flow
  - persist real source metadata
  - handle missing and partial filings gracefully

- [ ] Add hard guardrails for research-grade vs demo-grade runs
  Why: users should not be able to confuse sample-backed results with real research output.
  Scope:
  - warn or block rebalance when price data is synthetic only
  - warn or block backtests when fundamentals are sample only
  - add clear UI status banners for incomplete data quality

- [ ] Move local workflow onto live price sync by default
  Why: the app should start from real market data when a provider key exists.
  Scope:
  - update README run flow
  - add a clean “seed universe, sync live prices, run rebalance” path
  - reduce reliance on `seed_sample_data.py`

## Next

Important work with strong impact, but lower priority than `Now`.

- [ ] Expand the universe beyond the starter list
  Impact: very high
  Scope:
  - move from the 20-name starter subset to a materially larger large-cap universe
  - support effective-date membership records
  - keep the current subset as an explicit demo option only

- [ ] Add a historical data management workflow
  Impact: high
  Scope:
  - sync history by universe from an admin endpoint or UI
  - show sync failures, stale data dates, and data coverage
  - keep source preference explicit

- [ ] Improve backtest integrity checks
  Impact: high
  Scope:
  - validate minimum lookback before running
  - surface survivorship-bias and missing-data warnings more aggressively
  - expose coverage diagnostics alongside results

- [ ] Add Alembic migrations
  Impact: medium-high
  Scope:
  - stop relying on `create_all` for schema evolution
  - create a stable migration path before more real data lands

## Later

Useful features, but not worth doing before the app is trustworthy on real data.

- [ ] Editable strategy configuration UI
  Impact: medium

- [ ] Sector constraints and richer portfolio construction
  Impact: medium

- [ ] Better observability and operational diagnostics
  Impact: medium

- [ ] Scheduled monthly jobs
  Impact: medium

- [ ] Export to CSV / PDF
  Impact: medium

- [ ] Point-in-time universe improvements
  Impact: medium

- [ ] AI explanation layer on top of deterministic facts
  Impact: low until real data is complete

## Blocked

- [ ] Fully useful momentum + quality model
  Blocked by:
  - real fundamentals ingestion not implemented yet
  - starter universe is too small for a serious large-cap ranking model

- [ ] Trustworthy quality scoring
  Blocked by:
  - sample fundamentals still stand in for real filings

## Immediate Next Actions

These are the 6 concrete operational steps already identified for moving a local environment from demo data toward live price data.

- [ ] Stop the backend.
- [ ] In `backend/.env`, set `POLYGON_API_KEY`, `ALLOW_SYNTHETIC_FALLBACK=false`, and `ALLOW_SAMPLE_FUNDAMENTALS_FALLBACK=false`.
- [ ] If you want to clear old dummy data, delete `backend/porterhouse_model.db` while the server is stopped.
- [ ] Seed only the universe, not sample data: `python scripts\seed_universe.py`.
- [ ] Start the backend and sync real prices: `uvicorn app.main:app --reload` and then `python -m app.jobs.sync_prices`.
- [ ] Refresh `/model` and `/data-health` and confirm price source badges are no longer only `synthetic`.

## Definition Of Useful

The app becomes genuinely useful when all of the following are true:

- [ ] Price history is sourced from live providers
- [ ] Fundamentals are sourced from real filings or a real provider
- [ ] The universe is materially larger than the starter list
- [ ] Rebalance and backtest pages visibly report data coverage and provenance
