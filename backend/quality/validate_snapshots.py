"""Validate the latest IndiaMeter data snapshots and emit a machine-readable report.

Warnings preserve useful but incomplete source data. Structural errors fail the
job. This validator never upgrades draft observations to published data.
"""
from __future__ import annotations

import csv
import json
from collections import Counter
from datetime import datetime, timezone
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
DATA = ROOT / "data" / "processed"
CATALOGUE = ROOT / "data" / "catalogue"
REPORT_DIR = ROOT / "data" / "quality"


def latest(pattern: str):
    files = sorted(DATA.glob(pattern))
    return files[-1] if files else None


def validate_world_bank(report):
    manifest_path = latest("world_bank_india_*.manifest.json")
    if not manifest_path:
        report["errors"].append("No World Bank manifest found.")
        return
    manifest = json.loads(manifest_path.read_text(encoding="utf-8"))
    csv_path = ROOT / manifest["output_csv"]
    if not csv_path.exists():
        report["errors"].append(f"World Bank CSV missing: {manifest['output_csv']}")
        return
    with csv_path.open(encoding="utf-8", newline="") as handle:
        rows = list(csv.DictReader(handle))
    required = {"indicator_code", "geography_code", "period", "value", "source_code", "estimate_type", "caveats"}
    if rows and not required.issubset(rows[0]):
        report["errors"].append("World Bank CSV is missing required columns.")
    if len(rows) != manifest.get("row_count"):
        report["errors"].append(f"World Bank row count mismatch: CSV={len(rows)}, manifest={manifest.get('row_count')}.")
    if any(row.get("geography_code") != "IND" for row in rows):
        report["errors"].append("World Bank connector emitted a non-national geography; review before use.")
    duplicates = Counter((r.get("indicator_code"), r.get("geography_code"), r.get("period")) for r in rows)
    duplicate_count = sum(count - 1 for count in duplicates.values() if count > 1)
    if duplicate_count:
        report["warnings"].append(f"World Bank CSV contains {duplicate_count} duplicate indicator/geography/period rows.")
    coverage = {}
    for indicator in sorted({r.get("indicator_code", "") for r in rows}):
        years = sorted(r.get("period", "") for r in rows if r.get("indicator_code") == indicator)
        coverage[indicator] = {"observations": len(years), "first_period": years[0] if years else None,
                               "latest_period": years[-1] if years else None}
    report["world_bank"] = {"status": manifest.get("retrieval_status", "unknown"),
                            "publication_status": manifest.get("publication_status", "unknown"),
                            "rows": len(rows), "indicators": coverage}
    if manifest.get("retrieval_status") != "complete":
        report["warnings"].append(f"World Bank retrieval status is {manifest.get('retrieval_status')!r}; inspect its manifest errors.")
    if manifest.get("publication_status") != "draft_only":
        report["warnings"].append("World Bank publication status is not draft_only; verify the publication workflow.")


def validate_boundaries(report):
    manifest_path = latest("geoboundaries_india_*.manifest.json")
    if not manifest_path:
        report["warnings"].append("No geoBoundaries manifest found in this run.")
        return
    manifest = json.loads(manifest_path.read_text(encoding="utf-8"))
    csv_path = ROOT / manifest["output_csv"]
    if not csv_path.exists():
        report["errors"].append(f"Boundary CSV missing: {manifest['output_csv']}")
        return
    with csv_path.open(encoding="utf-8", newline="") as handle:
        rows = list(csv.DictReader(handle))
    counts = Counter(row.get("level") for row in rows)
    invalid_geometry = 0
    for row in rows:
        try:
            geometry = json.loads(row.get("geometry_json") or "")
            if not isinstance(geometry, dict) or not geometry.get("type") or not geometry.get("coordinates"):
                invalid_geometry += 1
        except (json.JSONDecodeError, TypeError):
            invalid_geometry += 1
    if len(rows) != manifest.get("feature_rows"):
        report["errors"].append(f"Boundary row count mismatch: CSV={len(rows)}, manifest={manifest.get('feature_rows')}.")
    if invalid_geometry:
        report["errors"].append(f"{invalid_geometry} boundary rows have invalid or empty geometry.")
    by_level = {}
    for metadata in manifest.get("metadata_by_level", []):
        level = metadata.get("boundaryType")
        if not level:
            level = "ADM1" if metadata.get("boundaryCanonical") == "States" else "ADM2"
        actual_key = "state" if level == "ADM1" else "district"
        expected = metadata.get("admUnitCount")
        actual = counts.get(actual_key, 0)
        by_level[actual_key] = {"actual": actual, "metadata_expected": expected,
                                "boundary_year": metadata.get("boundaryYearRepresented")}
        if isinstance(expected, int) and expected != actual:
            report["warnings"].append(f"Boundary count mismatch for {actual_key}: source metadata={expected}, downloaded features={actual}.")
    missing_parents = sum(1 for row in rows if row.get("level") == "district" and not row.get("parent_code"))
    if missing_parents:
        report["warnings"].append(f"{missing_parents} district geometries have no parent state code; do not join district-to-state until crosswalked.")
    report["boundaries"] = {"rows": len(rows), "counts_by_level": dict(counts),
                            "metadata_comparison": by_level, "rows_without_parent": missing_parents}


def validate_ogd(report):
    manifests = sorted(CATALOGUE.glob("ogd_sync_*.manifest.json"))
    if not manifests:
        report["warnings"].append("No OGD catalogue sync manifest found; catalogue sync may have been skipped.")
        return
    manifest = json.loads(manifests[-1].read_text(encoding="utf-8"))
    report["ogd_catalogue"] = {"sync_status": manifest.get("sync_status"),
                               "database_available": manifest.get("database_available"),
                               "errors": manifest.get("errors", [])}
    if manifest.get("sync_status") in {"failed", "partial"}:
        report["warnings"].append("OGD catalogue refresh is incomplete. Any existing local database is a stale fallback, not a fresh sync.")


def main():
    report = {"generated_at_utc": datetime.now(timezone.utc).isoformat(),
              "publication_status": "draft_only", "status": "complete",
              "errors": [], "warnings": []}
    validate_world_bank(report)
    validate_boundaries(report)
    validate_ogd(report)
    if report["errors"]:
        report["status"] = "failed"
    elif report["warnings"]:
        report["status"] = "partial"
    REPORT_DIR.mkdir(parents=True, exist_ok=True)
    output = REPORT_DIR / "latest-data-quality.json"
    output.write_text(json.dumps(report, indent=2), encoding="utf-8")
    print(json.dumps(report, indent=2))
    try:
        import os
        summary = os.getenv("GITHUB_STEP_SUMMARY")
        if summary:
            with open(summary, "a", encoding="utf-8") as handle:
                handle.write("# IndiaMeter data quality\n\n")
                handle.write(f"**Status:** {report['status']} · **Publication:** draft only\n\n")
                for warning in report["warnings"]:
                    handle.write(f"- ⚠️ {warning}\n")
                for error in report["errors"]:
                    handle.write(f"- ❌ {error}\n")
    except OSError:
        pass
    if report["errors"]:
        raise SystemExit(1)


if __name__ == "__main__":
    main()
