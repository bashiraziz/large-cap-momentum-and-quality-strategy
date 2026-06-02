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
- Current biggest gap: research-grade guardrails and natural-language screening are not implemented yet
- Current strength: deterministic ranking, rebalance, backtest, live price sync, and real SEC fundamentals are already working

## Done

- [x] Monorepo scaffold with `backend/` and `frontend/`
- [x] FastAPI backend with `/api/health` and core API routes
- [x] Next.js frontend with home, dashboard, model, backtest, stock detail, data health, and settings pages
- [x] SQLAlchemy models for prices, fundamentals, universe, rebalances, factor scores, portfolio positions, and backtests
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
- [x] Real fundamentals ingestion from SEC EDGAR
- [x] Russell 1000 subset universe support
- [x] Roadmap file added to the repo
- [x] Sticky headers, inline search, sorting, and filtering for large model tables
- [x] User-facing column guides and header tooltips

## Now

Highest-value work that should be executed before anything lower-priority.

- [ ] Add hard guardrails for research-grade vs demo-grade runs
  Why: users should not be able to confuse incomplete or sample-backed results with trustworthy research output.
  Scope:
  - warn or block rebalance when price data is synthetic only
  - warn or block backtests when fundamentals coverage is incomplete or sample-backed
  - add clear UI status banners for incomplete data quality

- [ ] Move local workflow onto live price sync by default
  Why: the app should start from real market data when a provider key exists.
  Scope:
  - update README run flow
  - add a clean `seed universe, sync live prices, run rebalance` path
  - reduce reliance on `seed_sample_data.py`

- [ ] Add a plain-English screener for structured research queries
  Why: users should be able to ask for screens like `risk below 0 and liabilities/assets at or below 33%` without manually building every filter.
  Scope:
  - support natural-language-to-structured queries for `Latest Factor Scores` first
  - validate parsed fields, operators, units, and datasets before execution
  - return both the interpreted query and the matching rows so the system stays auditable

## Next

Important work with strong impact, but lower priority than `Now`.

- [ ] Extend the plain-English screener beyond the first factor-table release
  Impact: high
  Scope:
  - add `Current Model` dataset support
  - support saved screens and reusable query presets
  - support conversational refinement like `now only show eligible ones`

- [ ] Add SPUS snapshot comparison against the house Sharia-style screen
  Impact: high
  Scope:
  - compare an SPUS holdings snapshot to the app's screened universe
  - show names that appear in the SPUS snapshot but fail the app's methodology
  - show explicit failure reasons, methodology version, enabled optional screens, and snapshot dates
  - label the feature as a snapshot comparison, not a replication or endorsement claim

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

- [ ] Broad AI agent layer beyond structured screening
  Impact: low until the constrained screener is proven safe and useful

## Blocked

- [ ] Fully useful momentum + quality model
  Blocked by:
  - research-grade guardrails are not finished yet
  - natural-language screening/querying is not implemented yet

- [ ] Trustworthy quality scoring
  Blocked by:
  - some tickers still have partial SEC coverage and incomplete balance-sheet fields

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
- [ ] Users can express common research screens in plain English and see the interpreted query before trusting the result
