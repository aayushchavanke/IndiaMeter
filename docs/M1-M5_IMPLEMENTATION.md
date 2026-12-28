# M1–M5 Implementation Guide

This release establishes runnable implementation foundations for all five milestones. It does not claim that every official Indian dataset has been ingested or validated.

## M1 — Data infrastructure
- FastAPI service, SQLAlchemy models and PostgreSQL/PostGIS Docker Compose.
- Versioned indicator definitions, source registry, geography and observation tables.
- Health, geography, indicator, source, observation and coverage endpoints.
- Seed script loads metadata only. It deliberately creates no statistical observations.

Run:
```bash
cd backend
python -m venv .venv && source .venv/bin/activate
pip install -r requirements.txt
cp .env.example .env
python scripts/seed_registry.py
uvicorn app.main:app --reload
```
For PowerShell, activate with `.venv\\Scripts\\Activate.ps1`.

## M2 — Data ingestion and validation
- CSV observation ingestion endpoint is protected by X-IndiaMeter-Token.
- Imported records are draft by default; public endpoints expose only published records.
- Geography importer accepts canonical code, level, parent and optional GeoJSON geometry.
- CSV templates live in data/templates.
- Unknown indicator/geography/source codes are rejected.
- Production work still required: source-specific download adapters, licensing review, survey weights/SE handling, source snapshots, checksums, human review and publication workflow.

Import geography:
```bash
python scripts/import_geographies.py path/to/geographies.csv
```
Upload observations:
```bash
curl -X POST http://localhost:8000/v1/ingest/csv \\\
  -H "X-IndiaMeter-Token: $INGEST_API_TOKEN" \\\
  -F "file=@observations.csv"
```

## M3 — Geographic intelligence
- Geography hierarchy and profile endpoints.
- GeoJSON endpoint for imported geometry.
- Next.js explorer, geography search and profile pages.
- A real choropleth requires a licensed, versioned administrative boundary dataset and validated joins. No fabricated polygon map is bundled.

## M4 — Research intelligence
- Descriptive Pearson/Spearman relationship endpoint.
- Transparent weighted-mean methodology playground with missingness coverage.
- No causal inference is claimed. Official index formulas must be implemented as separate, versioned specifications.

## M5 — Ask IndiaMeter
- Retrieval assistant searches published observations only.
- Each answer includes evidence records, period, source publisher and source link.
- No matching record produces an explicit data-unavailable answer.
- This is a deterministic retrieval baseline. An LLM can be added later behind the same evidence contract, with citation validation and no unsupported claims.

## Environment
Frontend can use `NEXT_PUBLIC_API_URL=http://localhost:8000`. Never commit production credentials. Replace local compose passwords and ingestion token before deployment.

## Release gates before public launch
1. Add validated official geography data and boundary crosswalks.
2. Complete licence review for every ingested source.
3. Add source snapshot storage and checksums.
4. Add publication approval/audit log and tests for data validation.
5. Verify every published observation's indicator, geography, source and period.
6. Run typecheck, production build and API tests in CI.
7. Deploy behind HTTPS with secrets managed outside source control.
