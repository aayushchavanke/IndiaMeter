# Scheduled open-data refresh

GitHub Actions runs the keyless World Bank India WDI connector monthly (5th day of each month). Manual dispatch can also download geoBoundaries ADM1/ADM2 files.

The workflow uploads immutable raw snapshots, normalized observation CSVs and manifests as a 30-day Actions artifact. It does **not** publish observations or silently change the live database. Review the artifact, verify the source series and boundary vintage, then ingest observations through the draft-review workflow.

To refresh OGD India resources, first configure a GitHub Actions repository secret named `DATA_GOV_IN_API_KEY` and add a reviewed resource-ID/mapping configuration. Do not commit credentials. Dataset IDs, field names, licence terms and pagination differ per resource, so OGD resources are intentionally not bulk-scraped by the generic scheduled job.


## Optional manual source runs

The manual workflow can also fetch a selected OGD India resource and an OpenAQ India PM2.5 station snapshot. Configure repository Actions secrets `DATA_GOV_IN_API_KEY` and/or `OPENAQ_API_KEY` first. The workflow skips optional connectors when the relevant secret is absent. Supply the exact OGD resource UUID from the dataset's API tab. Never place keys in workflow inputs or source files.

OWID Grapher is a keyless chart CSV + metadata connector; run it locally after reviewing the chart's exact value column and underlying provider licence. See `backend/connectors/README.md`.


## Master OGD catalogue discovery

India's OGD resource API is resource-ID based. The portal does not expose a simple official full-catalogue search endpoint for this workflow. IndiaMeter therefore uses the community-maintained MIT-licensed `datagovindia` Python client to synchronize OGD resource metadata into a local SQLite index, then runs IndiaMeter's own relevance ranking over titles, descriptions, publishers, sectors and fields. See https://github.com/addypy/datagovindia.

Run locally (with `DATA_GOV_IN_API_KEY` in `backend/.env`):

```bash
pip install -r backend/requirements.txt
python backend/catalogue/discover_ogd.py --sync --njobs 4 --top 1500
```

This creates:
- `data/catalogue/datagovindia.sqlite`: synchronized metadata index.
- `data/catalogue/ogd_shortlist_<timestamp>.json`: IndiaMeter candidate shortlist, ranked by a transparent keyword heuristic.

The shortlist is **discovery only**, not an endorsement or a validated indicator feed. Review resource status, publisher, methodology, period, geographic level, units, licensing and API availability before ingestion. The OGD catalogue synchronizer can take a few minutes and uses multiple requests; avoid running it on every scheduled data refresh.

To run it in GitHub: open Actions → **Refresh open data snapshots** → Run workflow → keep **Synchronize and rank the data.gov.in master resource catalogue** enabled. Download the `indiameter-open-data-<run id>` artifact and inspect `data/catalogue/`. The `DATA_GOV_IN_API_KEY` repository secret is consumed server-side by the workflow and is never written to source files.
