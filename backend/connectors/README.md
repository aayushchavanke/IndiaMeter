# IndiaMeter source connectors

All connectors run server-side. They preserve raw snapshots and generate reviewable output; they do not silently publish observations.

## 1. World Bank WDI (no API key)
The World Bank Indicators API v2 is keyless. This first adapter intentionally requests India national series only.

```bash
python backend/connectors/world_bank_wdi.py --start 2000 --end 2025
```

It creates immutable JSON snapshots under `data/raw/world_bank/` and an observations CSV under `data/processed/`. Register the country geography code `IND` before importing. Then upload the generated CSV to the authenticated `/v1/ingest/csv` endpoint; imported rows remain drafts until reviewed.

Mapped series include GNI per capita PPP, life expectancy, population, under-five mortality, GDP per capita PPP, PM2.5 exposure, female labour force participation, adult literacy, stunting and wasting. Some series may return no observations for particular years. Missing values are omitted, never replaced with zero.

## 2. Open Government Data Platform India (API key needed)
Register at https://data.gov.in/, generate an API key and inspect each dataset's API/resource page for its resource UUID and schema.

Set `DATA_GOV_IN_API_KEY` in `backend/.env`, then:

```bash
python backend/connectors/data_gov_in.py RESOURCE_UUID --limit 100 --max-pages 20
```

This generic adapter saves raw JSON. It does not guess field mappings because each resource has a different schema. Review its dataset licence, unit, period, geographic keys, definitions and refresh cadence before writing a mapping. The API key must never be placed in frontend variables or committed.

## 3. geoBoundaries India ADM1/ADM2 (no API key)
```bash
python backend/connectors/geoboundaries.py --levels ADM1 ADM2
python backend/scripts/import_geographies.py data/processed/geoboundaries_india_TIMESTAMP.csv
```

The generated manifest records the boundary source, vintage, licence and source URLs. Do not assume the boundary vintage equals today's LGD directory. Build and validate an explicit LGD crosswalk before joining administrative statistics. Different levels can have different underlying sources and licences.

## Ingestion policy
- Raw source response is immutable and retained with retrieval timestamp.
- Normalized records preserve source series, period, unit, population universe and caveats.
- All new observations enter as drafts.
- Human review checks source rights, definitions, unit, denominator, geography code, period and uncertainty before publication.
- National values must never be copied into state/district rows.


## 4. Our World in Data Grapher (no API key)

```bash
python backend/connectors/owid_grapher.py life-expectancy --indicator-code LIFE_EXP --value-column "Life expectancy - Sex: all - Age: 0" --unit years
```

The exact column name depends on the chart; the connector prints available columns if the requested one is absent. It preserves the chart CSV and metadata, filters the India ISO-3 code, and writes a normalized draft CSV. Check the underlying provider's licence in the metadata before publishing.

## 5. OpenAQ v3 (API key required)

Register for a free API key at https://explore.openaq.org/, put it in `backend/.env` as `OPENAQ_API_KEY`, then run:

```bash
python backend/connectors/openaq_v3.py --max-pages 3 --max-locations 100
```

This saves PM2.5 location and latest sensor data as raw snapshots. It intentionally does not create district observations: monitor readings are station-level, network coverage is incomplete, and any district aggregation needs an explicit spatial/temporal methodology.
