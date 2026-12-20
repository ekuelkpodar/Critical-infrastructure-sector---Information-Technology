"""BLS Public Data API v1 (keyless): employment and producer price indexes for IT industries."""
from __future__ import annotations

from datetime import date

from .core import ObservationRecord, Snapshot, http_client, request_with_retry

API = "https://api.bls.gov/publicAPI/v1/timeseries/data/"
# series id -> (metric, entity_key, label, unit, scale). Every series was checked to exist on 2026-12-20.
SERIES = {
    "CES5000000001": ("employment", "naics:51", "Information (sector)", "employees", 1000),
    "CES5051320001": ("employment", "naics:5132", "Software publishers", "employees", 1000),
    "CES5051800001": ("employment", "naics:518", "Computing infrastructure providers, data processing, web hosting, and related services", "employees", 1000),
    "CES6054150001": ("employment", "naics:5415", "Computer systems design and related services", "employees", 1000),
    "CES3133400001": ("employment", "naics:334", "Computer and electronic products", "employees", 1000),
    "CES3133440001": ("employment", "naics:3344", "Semiconductors and electronic components", "employees", 1000),
    "PCU334413334413": ("producer-price-index", "naics:334413", "Semiconductor and related device manufacturing", "index", 1),
    "PCU334111334111": ("producer-price-index", "naics:334111", "Electronic computer manufacturing", "index", 1),
    "PCU513210513210": ("producer-price-index", "naics:513210", "Software publishers", "index", 1),
    "PCU518210518210": ("producer-price-index", "naics:518210", "Computing infrastructure providers, data processing, web hosting, and related services", "index", 1),
}


def parse_bls(payload: dict) -> tuple[list[ObservationRecord], list[str]]:
    records: list[ObservationRecord] = []
    notes: list[str] = [str(x) for x in payload.get("message", [])]
    for series in payload.get("Results", {}).get("series", []):
        sid = series["seriesID"]
        if sid not in SERIES:
            continue
        metric, key, label, unit, scale = SERIES[sid]
        if not series.get("data"):
            notes.append(f"{sid}: no data returned")
        for d in series.get("data", []):
            if not d["period"].startswith("M") or d["period"] == "M13":
                continue
            raw = d["value"].strip()
            codes = [f.get("code") for f in d.get("footnotes", []) if f and f.get("code")]
            texts = [f.get("text", "") for f in d.get("footnotes", []) if f and f.get("text")]
            missing = raw in ("", "-")
            is_ces = sid.startswith("CES")
            records.append(ObservationRecord(
                metric=metric, entity_type="industry", entity_key=key, entity_label=label, region_code="US",
                period=f"{d['year']}-{d['period'][1:]}", period_type="month", unit=unit,
                value=None if missing else float(raw) * scale,
                suppression_status="not_available" if missing else "none",
                quality_flag=("; ".join(texts)[:60] or None) if codes else None,
                coverage=f"BLS series {sid}" + (", seasonally adjusted, all employees" if is_ces else ", not seasonally adjusted"),
                verification_status="verified"))
    return records, notes


def fetch(start_year: int | None = None, end_year: int | None = None) -> Snapshot:
    end_year = end_year or date.today().year
    start_year = start_year or end_year - 9  # API v1 returns at most ten years per request
    snap = Snapshot(dataset="bls-it-series", adapter="bls", version_label=date.today().isoformat(), retrieved_at=date.today(),
                    source_urls=[API + sid for sid in SERIES])
    with http_client(60) as client:
        r = request_with_retry(client, "POST", API, json={"seriesid": list(SERIES), "startyear": str(start_year), "endyear": str(end_year)})
        payload = r.json()
    if payload.get("status") != "REQUEST_SUCCEEDED":
        raise RuntimeError(f"BLS API did not succeed: {payload.get('status')} {payload.get('message')}")
    snap.records, snap.notes = parse_bls(payload)
    snap.notes.append("Employment (CES) converted from thousands to persons. Index series are stored as published.")
    return snap
