# Scheduled open-data refresh

GitHub Actions runs the keyless World Bank India WDI connector monthly (5th day of each month). Manual dispatch can also download geoBoundaries ADM1/ADM2 files.

The workflow uploads immutable raw snapshots, normalized observation CSVs and manifests as a 30-day Actions artifact. It does **not** publish observations or silently change the live database. Review the artifact, verify the source series and boundary vintage, then ingest observations through the draft-review workflow.

To refresh OGD India resources, first configure a GitHub Actions repository secret named `DATA_GOV_IN_API_KEY` and add a reviewed resource-ID/mapping configuration. Do not commit credentials. Dataset IDs, field names, licence terms and pagination differ per resource, so OGD resources are intentionally not bulk-scraped by the generic scheduled job.
