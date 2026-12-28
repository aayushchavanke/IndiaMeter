# IndiaMeter Architecture

## Architecture principle

The platform is data infrastructure first and a dashboard second. The interface, API, reports and future AI assistant must all query the same versioned indicator and geography layer.

## Logical flow

```mermaid
flowchart LR
  A[Official statistics / surveys] --> B[Source registry & connectors]
  C[Research / intergovernmental data] --> B
  D[Civic / environmental datasets] --> B
  B --> E[Immutable raw snapshots]
  E --> F[Validation & profiling]
  F --> G[Geography + indicator harmonisation]
  G --> H[(PostgreSQL + PostGIS)]
  H --> I[Analytics & index engine]
  H --> J[FastAPI]
  I --> J
  J --> K[Next.js observatory]
  K --> L[Maps / charts / District DNA]
  K --> M[Data explorer / API / downloads]
```

## Recommended stack

| Layer | Technology |
|---|---|
| Web | Next.js App Router, TypeScript, Tailwind CSS |
| Maps | MapLibre GL JS; vector tiles; GeoJSON for small layers |
| Charts | Apache ECharts or Recharts; Observable Plot for statistical views |
| API | Python FastAPI, Pydantic, OpenAPI |
| Database | PostgreSQL + PostGIS |
| Processing | Python, Polars/Pandas, GeoPandas, SciPy/statsmodels |
| Migrations | Alembic + SQLAlchemy |
| Jobs | Scheduled Python jobs initially; orchestration later if required |
| Deployment | Docker, managed PostgreSQL, CI/CD |

## Repository layout (target)

```
apps/
  web/
  api/
data-platform/
  connectors/
  pipelines/
  transformations/
  validations/
  geography/
analytics/
  indicators/
  indices/
  normalisation/
  uncertainty/
database/
  migrations/
  seeds/
config/
  sources/
  indicators/
docs/
tests/
infrastructure/
```

The current repository starts with the Next.js web experience at root. As the API/data platform is introduced, move into the target monorepo deliberately rather than prematurely adding unused scaffolding.

## Core API surface

- GET /v1/geographies
- GET /v1/indicators
- GET /v1/indicators/{id}
- GET /v1/observations
- GET /v1/geographies/{id}/profile
- GET /v1/compare
- GET /v1/coverage
- GET /v1/sources
- GET /v1/indices/{id}
- GET /v1/exports

## Operational rules

- Raw source snapshots are immutable and checksummed.
- Transformations are versioned and deterministic.
- Publish only records that pass data contracts and review.
- Track publication, retrieval and processing timestamps separately.
- Cache popular geography/indicator queries.
- The browser must never treat demo fixtures as validated source records.
