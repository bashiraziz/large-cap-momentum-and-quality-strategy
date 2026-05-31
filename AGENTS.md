# AGENTS.md

## Project Goal

Build a full-stack Porterhouse-inspired equity momentum + quality research app. This is an educational research tool, not financial advice and not a clone of any proprietary strategy.

## Non-Negotiables

- Do not claim this app replicates Porterhouse.
- Do not implement auto-trading.
- Do not create buy or sell recommendations.
- Keep portfolio decisions deterministic and auditable.
- Use AI only for explanation, not security selection.
- Backend must include requirements.txt.
- Prefer clear tests for quant logic.
- Keep API keys in environment variables only.
- Never expose API keys in frontend code.
- Make Railway backend and Vercel frontend deployment easy.

## Coding Standards

- Python: FastAPI, SQLAlchemy, Pydantic.
- TypeScript: Next.js App Router.
- Use small focused functions.
- Add tests for factor calculations.
- Handle missing data gracefully.
- Show clear error messages.

## Done Means

- Backend and frontend run locally.
- Health endpoint works.
- Sample data can be seeded.
- Rebalance can run.
- Backtest can run.
- Dashboard displays results.
- README explains local setup and deployment.

