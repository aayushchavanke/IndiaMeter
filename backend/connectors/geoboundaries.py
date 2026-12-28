"""Download geoBoundaries India ADM1/ADM2 geometry with source metadata.

Usage:
  python backend/connectors/geoboundaries.py --levels ADM1 ADM2

Boundary metadata is saved beside a CSV suitable for import_geographies.py.
Boundary vintage and licence differ by level. The script does not claim that a
boundary set represents today's LGD hierarchy; inspect the manifest and build
an explicit crosswalk before joining administrative observations.
"""
from __future__ import annotations

import argparse
import csv
import json
from datetime import datetime, timezone
from pathlib import Path
from urllib.request import Request, urlopen

ROOT = Path(__file__).resolve().parents[2]
OUT_DIR = ROOT / "data" / "processed"

def get_json(url: str):
    req = Request(url, headers={"User-Agent": "IndiaMeter/0.1 open geography connector", "Accept": "application/json"})
    with urlopen(req, timeout=90) as response:
        return json.loads(response.read().decode("utf-8"))

def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--levels", nargs="+", choices=["ADM1", "ADM2"], default=["ADM1", "ADM2"])
    args = parser.parse_args()
    OUT_DIR.mkdir(parents=True, exist_ok=True)
    stamp = datetime.now(timezone.utc).strftime("%Y%m%dT%H%M%SZ")
    out_csv = OUT_DIR / f"geoboundaries_india_{stamp}.csv"
    manifests = []
    rows = []
    for level in args.levels:
        metadata = get_json(f"https://www.geoboundaries.org/api/current/gbOpen/IND/{level}/")
        geojson = get_json(metadata["gjDownloadURL"])
        manifests.append({k: metadata.get(k) for k in ["boundaryID","boundaryISO","boundaryName","boundaryType","boundaryCanonical","admUnitCount","boundaryYear","boundaryYearRepresented","boundarySource","boundarySourceURL","boundaryLicense","licenseSource","gjDownloadURL","buildDate","sourceDataUpdateDate"]})
        for feature in geojson.get("features", []):
            props = feature.get("properties") or {}
            shape_id = str(props.get("shapeID") or feature.get("id") or "")
            name = props.get("shapeName") or props.get("shapeName_en") or props.get("name")
            if not shape_id or not name or not feature.get("geometry"):
                continue
            code = f"GB:IND:{level}:{shape_id}"
            parent_id = props.get("shapeID_1") or props.get("shapeID_0")
            parent_code = f"GB:IND:ADM1:{parent_id}" if level == "ADM2" and parent_id else None
            rows.append({
                "code": code,
                "name": name,
                "level": "state" if level == "ADM1" else "district",
                "parent_code": parent_code or "",
                "boundary_version": f"geoBoundaries {metadata.get('boundaryID')} | source vintage {metadata.get('boundaryYearRepresented')} | licence {metadata.get('boundaryLicense')}",
                "geometry_json": json.dumps(feature["geometry"], separators=(",", ":"), ensure_ascii=False)
            })
    with out_csv.open("w", newline="", encoding="utf-8") as handle:
        writer = csv.DictWriter(handle, fieldnames=["code","name","level","parent_code","boundary_version","geometry_json"])
        writer.writeheader()
        writer.writerows(rows)
    manifest = {"retrieved_at_utc": stamp, "provider": "geoBoundaries gbOpen", "country_iso3": "IND", "metadata_by_level": manifests, "feature_rows": len(rows), "output_csv": str(out_csv.relative_to(ROOT)), "warning": "Boundary vintages, legal terms and geographic coverage vary by ADM level. Validate against current LGD before joining state/district indicators."}
    manifest_path = OUT_DIR / f"geoboundaries_india_{stamp}.manifest.json"
    manifest_path.write_text(json.dumps(manifest, ensure_ascii=False, indent=2), encoding="utf-8")
    print(json.dumps({"csv": str(out_csv.relative_to(ROOT)), "manifest": str(manifest_path.relative_to(ROOT)), "features": len(rows), "metadata_by_level": manifests}, indent=2))

if __name__ == "__main__":
    main()
