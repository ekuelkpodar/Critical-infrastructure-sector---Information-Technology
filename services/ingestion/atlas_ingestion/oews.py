"""BLS Occupational Employment and Wage Statistics (OEWS), national cross-industry estimates, via API v1.

Series id layout (BLS OE survey): OE + U + area type "N" + area "0000000" + industry "000000" + SOC (6 digits,
no hyphen) + data type (2 digits). Data types used: 01 employment, 04 annual mean wage, 13 annual median wage.
"""
from __future__ import annotations

from datetime import date

from .core import ObservationRecord, Snapshot, http_client, request_with_retry

API = "https://api.bls.gov/publicAPI/v1/timeseries/data/"
OCCUPATIONS = {
    "15-1211": "Computer systems analysts",
    "15-1212": "Information security analysts",
    "15-1221": "Computer and information research scientists",
    "15-1231": "Computer network support specialists",
    "15-1232": "Computer user support specialists",
    "15-1241": "Computer network architects",
    "15-1242": "Database administrators",
    "15-1243": "Database architects",
    "15-1244": "Network and computer systems administrators",
    "15-1251": "Computer programmers",
    "15-1252": "Software developers",
    "15-1253": "Software quality assurance analysts and testers",
    "15-1254": "Web developers",
    "15-1255": "Web and digital interface designers",
    "15-2051": "Data scientists",
    "11-3021": "Computer and information systems managers",
    "17-2061": "Computer hardware engineers",
}
DATATYPES = {"01": ("occupational-employment", "employees"), "04": ("annual-mean-wage", "USD"), "13": ("annual-median-wage", "USD")}
BATCH = 25  # API v1 limit on series per request


def series_id(soc: str, datatype: str) -> str:
    return f"OEUN0000000000000{soc.replace('-', '')}{datatype}"


def series_map() -> dict[str, tuple[str, str]]:
    return {series_id(soc, dt): (soc, dt) for soc in OCCUPATIONS for dt in DATATYPES}


def parse_oews(payload: dict) -> tuple[list[ObservationRecord], list[str]]:
    """Parse one API response (pure function; unit-tested). Only annual values are kept."""
    smap = series_map()
    records: list[ObservationRecord] = []
    notes = [str(x) for x in payload.get("message", []) if "No Data Available" not in str(x)]
    for series in payload.get("Results", {}).get("series", []):
        sid = series["seriesID"]
        if sid not in smap:
            continue
        soc, dt = smap[sid]
        metric, unit = DATATYPES[dt]
        for d in series.get("data", []):
            if not str(d.get("period", "")).startswith("A"):
                continue
            raw = str(d.get("value", "")).strip()
            # OEWS publishes '-' (not available), '*' (not released) and '#' (above the top-code) as non-numeric markers.
            numeric = raw.replace(".", "", 1).isdigit()
            records.append(ObservationRecord(
                metric=metric, entity_type="occupation", entity_key=f"soc:{soc}", entity_label=OCCUPATIONS[soc],
                region_code="US", period=str(d["year"]), period_type="year", unit=unit,
                value=float(raw) if numeric else None,
                suppression_status="none" if numeric else ("suppressed_by_source" if raw in ("*", "#") else "not_available"),
                quality_flag=None if numeric else f"source marker '{raw}'",
                coverage=f"OEWS national estimate, all industries, SOC {soc}, BLS series {sid}",
                verification_status="verified"))
    return records, notes


def fetch() -> Snapshot:
    ids = list(series_map())
    year = date.today().year
    snap = Snapshot(dataset="bls-oews-it-occupations", adapter="oews", version_label=date.today().isoformat(), retrieved_at=date.today(),
                    source_urls=[API + sid for sid in ids])
    with http_client(60) as client:
        for i in range(0, len(ids), BATCH):
            r = request_with_retry(client, "POST", API, json={"seriesid": ids[i:i + BATCH], "startyear": str(year - 2), "endyear": str(year)})
            payload = r.json()
            if payload.get("status") != "REQUEST_SUCCEEDED":
                raise RuntimeError(f"BLS API did not succeed: {payload.get('status')} {payload.get('message')}")
            recs, notes = parse_oews(payload)
            snap.records.extend(recs)
            snap.notes.extend(notes)
    snap.notes.append("National cross-industry OEWS estimates; the API serves the latest estimate year only.")
    return snap
