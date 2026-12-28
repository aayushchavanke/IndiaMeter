"""Synchronize India's OGD catalogue and rank useful resources for IndiaMeter.

The upstream datagovindia package synchronizes OGD metadata into SQLite. It does
not download observations. Sync failures are recorded explicitly so a green
workflow cannot be mistaken for a successful catalogue refresh.
"""
from __future__ import annotations

import argparse
import json
import os
import time
from datetime import datetime, timezone
from pathlib import Path

from dotenv import load_dotenv
from datagovindia import DataGovIndia

ROOT = Path(__file__).resolve().parents[2]
OUT = ROOT / "data" / "catalogue"
DB = OUT / "datagovindia.sqlite"
load_dotenv(ROOT / "backend" / ".env")

DOMAINS = {
    "population_demographics": ["population", "demographic", "birth rate", "death rate", "census", "sex ratio", "age group", "urban population", "rural population"],
    "health_nutrition": ["health", "hospital", "doctor", "medical", "maternal", "infant mortality", "immunization", "immunisation", "nutrition", "anaemia", "anemia", "stunting", "wasting", "malnutrition", "phc", "primary health centre"],
    "education": ["education", "school", "udise", "literacy", "enrolment", "enrollment", "dropout", "higher education", "student", "teacher"],
    "economy_income": ["gsdp", "gdp", "per capita income", "state domestic product", "income", "employment", "unemployment", "labour", "labor", "wages", "industrial production"],
    "poverty_living": ["poverty", "consumption expenditure", "household expenditure", "housing", "drinking water", "sanitation", "electricity access", "multidimensional poverty"],
    "environment": ["rainfall", "air quality", "pm2.5", "pollution", "forest cover", "groundwater", "water quality", "river water", "climate", "temperature", "emissions"],
    "safety_equality": ["crime", "crimes against women", "road accident", "accidents", "atrocities", "gender", "violence", "safety"],
    "governance_freedom": ["election", "voter turnout", "public expenditure", "budget", "government expenditure", "panchayat", "municipal", "governance"],
    "infrastructure": ["road connectivity", "road length", "electricity", "power supply", "internet", "broadband", "drinking water", "railway", "transport", "urban infrastructure"],
    "agriculture": ["agriculture", "crop production", "yield", "irrigation", "fertilizer", "fertiliser", "mandi", "market price", "livestock"],
    "science_innovation": ["research and development", "patent", "innovation", "science", "technology", "higher education research"],
}
GEO_TERMS = ["district", "district-wise", "district wise", "state-wise", "state wise", "state/ut", "state ut", "ut-wise", "block-wise", "village", "city-wise", "municipal"]
TIME_TERMS = ["year-wise", "year wise", "annual", "monthly", "quarterly", "daily", "2024", "2023", "2022", "2021", "2020", "2019"]


def text_value(value):
    return " ".join(str(item) for item in value) if isinstance(value, list) else str(value or "")


def score_record(record):
    title = text_value(record.get("title")).lower()
    blob = " ".join([title, text_value(record.get("description")).lower(),
                     text_value(record.get("fields")).lower(), text_value(record.get("orgs")).lower(),
                     text_value(record.get("sectors")).lower()])
    domains = {name: sum(3 if term in title else 1 for term in words if term in blob)
               for name, words in DOMAINS.items()}
    domains = {name: score for name, score in domains.items() if score}
    geography = [term for term in GEO_TERMS if term in blob]
    time = [term for term in TIME_TERMS if term in blob]
    score = sum(domains.values()) + (3 if geography else 0) + (2 if time else 0) + (1 if record.get("date_updated") else 0)
    return score, domains, geography, time


def write_status(status, errors, stamp):
    OUT.mkdir(parents=True, exist_ok=True)
    path = OUT / f"ogd_sync_{stamp}.manifest.json"
    payload = {"source": "data.gov.in OGD catalogue", "retrieved_at_utc": stamp,
               "sync_status": status, "database_available": DB.exists(), "errors": errors,
               "publication_status": "discovery_only"}
    path.write_text(json.dumps(payload, indent=2), encoding="utf-8")
    print(json.dumps(payload, indent=2))
    return path


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--sync", action="store_true")
    parser.add_argument("--njobs", type=int, default=2)
    parser.add_argument("--batch-size", type=int, default=500)
    parser.add_argument("--top", type=int, default=1000)
    parser.add_argument("--sync-attempts", type=int, default=3)
    parser.add_argument("--retry-backoff", type=float, default=10)
    parser.add_argument("--query", action="append", default=[])
    args = parser.parse_args()
    key = os.getenv("DATA_GOV_IN_API_KEY") or os.getenv("DATAGOVINDIA_API_KEY")
    if not key:
        raise SystemExit("DATA_GOV_IN_API_KEY secret/environment variable is missing.")
    OUT.mkdir(parents=True, exist_ok=True)
    os.environ["DATAGOVINDIA_API_KEY"] = key
    os.environ["DATAGOVINDIA_DB_PATH"] = str(DB)
    client = DataGovIndia(api_key=key, db_path=str(DB))
    stamp = datetime.now(timezone.utc).strftime("%Y%m%dT%H%M%SZ")
    sync_errors = []
    sync_status = "not_requested"
    if args.sync:
        sync_status = "complete"
        for attempt in range(1, max(1, args.sync_attempts) + 1):
            try:
                print(f"OGD metadata sync attempt {attempt}/{max(1, args.sync_attempts)} (batch={args.batch_size}, workers={args.njobs})")
                client.sync_metadata(batch_size=args.batch_size, njobs=args.njobs)
                sync_status = "complete"
                break
            except Exception as exc:
                sync_status = "failed"
                sync_errors.append({"attempt": attempt, "error": f"{type(exc).__name__}: {exc}"})
                print(f"OGD sync attempt {attempt} failed: {exc}")
                if attempt < max(1, args.sync_attempts):
                    delay = args.retry_backoff * attempt
                    print(f"Retrying after {delay:g}s")
                    time.sleep(delay)
        if sync_status == "failed":
            write_status(sync_status, sync_errors, stamp)
            if not DB.exists():
                raise SystemExit("OGD sync failed and no local catalogue database exists; see sync manifest.")
            print("Using existing local catalogue as a stale fallback; it is not a successful refresh.")
    if not DB.exists():
        write_status("failed", sync_errors + [{"error": "Catalogue database not found"}], stamp)
        raise SystemExit("Catalogue database not found. Run with --sync first.")

    records = {}
    terms = {name: words for name, words in DOMAINS.items()}
    if args.query:
        terms["custom_search"] = args.query
    search_errors = []
    for words in terms.values():
        for word in words:
            try:
                frame = client.search(word, search_fields=["title", "description", "sectors", "orgs"])
                for record in frame.to_dict(orient="records"):
                    resource_id = str(record.get("resource_id") or record.get("index_name") or "")
                    if resource_id:
                        records[resource_id] = record
            except Exception as exc:
                search_errors.append({"query": word, "error": f"{type(exc).__name__}: {exc}"})
                print(f"Search warning for {word!r}: {exc}")

    ranked = []
    for resource_id, record in records.items():
        score, domains, geography, periods = score_record(record)
        if score <= 0:
            continue
        ranked.append({
            "resource_id": resource_id, "title": record.get("title"),
            "description": record.get("description"), "publisher": record.get("orgs"),
            "organisation_type": record.get("org_type"), "sectors": record.get("sectors"),
            "fields": record.get("fields"), "created": record.get("date_created"),
            "updated": record.get("date_updated"), "relevance_score": score,
            "domain_matches": domains, "geography_clues": geography, "time_clues": periods,
            "review_status": "discovered_not_validated",
            "source_url": f"https://data.gov.in/resource/{resource_id}",
        })
    ranked.sort(key=lambda item: (-item["relevance_score"], str(item.get("updated") or "")))
    shortlist = {"source": "data.gov.in OGD catalogue via datagovindia metadata index",
                 "retrieved_at_utc": stamp, "catalogue_database": str(DB.relative_to(ROOT)),
                 "unique_candidates": len(ranked), "returned": min(args.top, len(ranked)),
                 "scoring_note": "Keyword heuristic only; does not establish accuracy, licence, currentness, geography or API availability.",
                 "resources": ranked[:args.top]}
    shortlist_path = OUT / f"ogd_shortlist_{stamp}.json"
    shortlist_path.write_text(json.dumps(shortlist, ensure_ascii=False, indent=2, default=str), encoding="utf-8")
    status = "partial" if sync_status == "failed" or search_errors else ("complete" if args.sync else "not_requested")
    manifest = write_status(status, sync_errors + search_errors, stamp)
    print(json.dumps({"shortlist": str(shortlist_path.relative_to(ROOT)), "manifest": str(manifest.relative_to(ROOT)),
                      "candidate_count": len(ranked), "sync_status": status}, indent=2))
    if status == "failed":
        raise SystemExit("OGD catalogue sync failed.")


if __name__ == "__main__":
    main()
