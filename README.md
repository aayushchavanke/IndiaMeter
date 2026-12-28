# IndiaMeter

**The India Development Observatory**  
Understand India. Down to every district.

IndiaMeter is an evidence-first public-interest platform for exploring India's development and quality of life across geography and time. It brings together official statistics, surveys, research datasets and administrative sources in a versioned indicator system.

> **Trust principle:** every published number should explain what it measures, where and when it applies, who produced it, how it was calculated, and what limitations apply.

## Current status

The repository now includes source connectors for keyless World Bank WDI national series, India's Open Government Data API (key required), and geoBoundaries administrative boundaries. Connector outputs are preserved as raw snapshots and normalized into reviewable files. Imported observations remain drafts until reviewed and explicitly published. No state/district values are fabricated from national series.

## Product differentiators

- **District DNA:** a multi-domain profile of each district.
- **Trust & Evidence Layer:** indicator passports, provenance, source versions and quality notes.
- **Development Time Machine:** historical trends with explicit comparability warnings.
- **Data Gap Observatory:** makes missing, stale and weak-coverage data visible.
- **Development Relationship Explorer:** descriptive analysis without unsupported causal claims.
- **Ask IndiaMeter:** planned natural-language interface grounded in published observations.
- **Methodology Playground:** planned reproducible custom-index and sensitivity analysis.

## Domains

Education; Health & Nutrition; Economy & Income; Poverty & Living Standards; Happiness & Well-being; Freedom & Democracy; Press Freedom; Environment; Governance; Safety & Equality; Infrastructure; Science & Innovation.

## Tech stack

- Next.js App Router + TypeScript
- Tailwind CSS
- Recharts for initial charts
- MapLibre GL for geographic exploration
- FastAPI + Python (planned API)
- PostgreSQL + PostGIS (planned data store)
- Polars/Pandas, GeoPandas and documented Python transformations (planned data layer)

## Run locally

```bash
npm install
npm run dev
```

Open http://localhost:3000.

## Run the API locally

```bash
cd backend
python -m venv .venv
# Windows PowerShell: .venv\\Scripts\\Activate.ps1
# macOS/Linux: source .venv/bin/activate
pip install -r requirements.txt
cp .env.example .env
python scripts/seed_registry.py
uvicorn app.main:app --reload
```

Open API docs at http://localhost:8000/docs. The seed loads indicator/source metadata and the national India geography, not statistical observations. Run the World Bank connector from the repository root with `python backend/connectors/world_bank_wdi.py --start 2000 --end 2025`. Run `python backend/connectors/geoboundaries.py --levels ADM1 ADM2` to retrieve boundary files and a provenance manifest. Import only after checking boundary vintage and licence. For OGD India, add `DATA_GOV_IN_API_KEY` to `backend/.env` and run the resource connector with the dataset's resource ID. Connector CSVs can be uploaded to `/v1/ingest/csv`; they remain drafts until reviewed and published.

Set `NEXT_PUBLIC_API_URL=http://localhost:8000` for the frontend. Set `NEXT_PUBLIC_MAP_STYLE_URL` to a production map style URL before deployment.

## Project structure

```
apps/web/                 # Next.js app
docs/                     # PRD, architecture, methods, sources
data/                     # Illustrative development fixtures only
```

## Data integrity rules

1. Missing is not zero.
2. Never downscale national/state values to districts without a validated method.
3. Separate source reference period, publication date, retrieval date and processing date.
4. Preserve original source versions and indicator definitions.
5. Show coverage and limitations beside charts and maps.
6. Keep official indices distinct from IndiaMeter-derived experimental indices.
7. Do not make causal policy claims from correlation or before/after comparisons alone.

## Roadmap

1. Credible observatory foundation: indicator registry, geography model, provenance and validated observations.
2. District intelligence: District DNA, comparisons, trends and coverage.
3. Research tools: inequality, relationship explorer, API and exports.
4. Advanced ecosystem: Ask IndiaMeter, city/ward observatory, contributions and scenario tools.

See [Product Requirements](docs/PRD.md), [Architecture](docs/ARCHITECTURE.md), [Methodology](docs/METHODOLOGY.md), [Source Registry](docs/SOURCES.md) and [Data Model](docs/DATA_MODEL.md).

## Contributing

Contributions should include source documentation, licence/reuse notes, methodology and tests. Do not submit personal or identifiable health data. See [CONTRIBUTING.md](CONTRIBUTING.md).

## Disclaimer

IndiaMeter is an independent data and research project. It is not a government portal and does not endorse or certify government performance. All published statistics must be attributed to their source and accompanied by appropriate limitations.
