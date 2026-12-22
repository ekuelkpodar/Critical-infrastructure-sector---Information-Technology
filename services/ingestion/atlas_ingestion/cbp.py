"""Census County Business Patterns: IT industries by state, from the official bulk "complete" files.

The Census Data API now requires a key, so this adapter uses the keyless bulk downloads instead.

Vintage note (checked against the files on 2026-12-20): the 2017, 2022 and 2023 CBP complete files all
publish the information-sector industries on a NAICS 2017 basis - they contain 511210 (Software Publishers)
and 519130, and no 513210 or 519290. Each observation records the vintage in its coverage text, and the
entity keys are the codes as published.
"""
from __future__ import annotations

import csv
import io
import zipfile
from datetime import date

from sector_core.settings import get_settings

from .core import ObservationRecord, Snapshot, download, http_client, sha256_file
from .regions import STATE_FIPS

BASE = "https://www2.census.gov/programs-surveys/cbp/datasets/{year}/cbp{yy}{geo}.zip"
# Industries extracted (codes and titles as published on the NAICS 2017 basis of these files).
INDUSTRIES = {
    "334": "Computer and electronic product manufacturing",
    "3341": "Computer and peripheral equipment manufacturing",
    "3342": "Communications equipment manufacturing",
    "3344": "Semiconductor and other electronic component manufacturing",
    "334413": "Semiconductor and related device manufacturing",
    "511210": "Software publishers (NAICS 2017)",
    "518210": "Data processing, hosting, and related services (NAICS 2017)",
    "519130": "Internet publishing and broadcasting and web search portals (NAICS 2017)",
    "5415": "Computer systems design and related services",
    "541511": "Custom computer programming services",
    "541512": "Computer systems design services",
    "541513": "Computer facilities management services",
    "541519": "Other computer related services",
}
NAICS_VINTAGE = {2017: "NAICS 2017", 2022: "NAICS 2017", 2023: "NAICS 2017"}
NOISE = {"G": "noise infusion under 2%", "H": "noise infusion 2% to under 5%", "J": "noise infusion 5% or more",
         "D": "withheld by source", "S": "withheld by source (quality)", "N": "not available"}


def _clean(code: str) -> str:
    return code.replace("/", "").replace("-", "").strip()


def parse_cbp(text: str, year: int, national: bool) -> list[ObservationRecord]:
    """Parse one CBP complete file into observation records (pure function; unit-tested)."""
    reader = csv.DictReader(io.StringIO(text))
    reader.fieldnames = [f.lower() for f in (reader.fieldnames or [])]
    cov = f"County Business Patterns {year}, {NAICS_VINTAGE.get(year, 'NAICS')} basis, all legal forms of organization"
    out: list[ObservationRecord] = []
    present: set[tuple[str, str]] = set()
    for row in reader:
        code = _clean(row["naics"])
        if code not in INDUSTRIES or row.get("lfo", "-") != "-":
            continue
        region = "US" if national else row["fipstate"].zfill(2)
        if region != "US" and region not in STATE_FIPS:
            continue
        present.add((region, code))
        common = dict(entity_type="industry", entity_key=f"naics:{code}", entity_label=INDUSTRIES[code],
                      region_code=region, period=str(year), coverage=cov)

        def flag(col: str) -> str | None:
            f = (row.get(col) or "").strip()
            return f"{f}: {NOISE.get(f, 'source flag')}" if f else None

        def num(col: str) -> float | None:
            v = (row.get(col) or "").strip()
            return float(v) if v not in ("", "N", "D") else None

        out.append(ObservationRecord(metric="establishments", value=num("est"), unit="establishments", **common))
        for metric, col, fcol, unit, scale in (("employment", "emp", "emp_nf", "employees", 1), ("annual-payroll", "ap", "ap_nf", "USD", 1000)):
            f = (row.get(fcol) or "").strip()
            v = num(col)
            withheld = f in ("D", "S") or v is None or (v == 0 and f in ("D", "S", "N"))
            out.append(ObservationRecord(
                metric=metric, unit=unit, quality_flag=flag(fcol),
                value=None if withheld else v * scale,
                suppression_status="suppressed_by_source" if withheld else "none", **common))
    if not national:
        # CBP omits cells with fewer than three establishments. Record them as suppressed - never as zero.
        for fips in STATE_FIPS:
            for code, label in INDUSTRIES.items():
                if (fips, code) not in present:
                    for metric, unit in (("establishments", "establishments"), ("employment", "employees"), ("annual-payroll", "USD")):
                        out.append(ObservationRecord(
                            metric=metric, unit=unit, entity_type="industry", entity_key=f"naics:{code}", entity_label=label,
                            region_code=fips, period=str(year), value=None, suppression_status="suppressed_by_source",
                            note="No row published for this state and industry: either no establishments or fewer than three (withheld by Census). The file does not distinguish the two.",
                            coverage=cov))
    return out


def fetch(years: tuple[int, ...] = (2017, 2022, 2023)) -> Snapshot:
    raw = get_settings().raw_dir / "cbp"
    snap = Snapshot(dataset="census-cbp-it", adapter="cbp", version_label=date.today().isoformat(), retrieved_at=date.today())
    with http_client() as client:
        for year in years:
            for geo, national in (("us", True), ("st", False)):
                url = BASE.format(year=year, yy=str(year)[2:], geo=geo)
                path = download(client, url, raw / f"cbp{year}{geo}.zip")
                snap.source_urls.append(url)
                snap.raw_checksums[path.name] = sha256_file(path)
                with zipfile.ZipFile(path) as zf:
                    text = zf.read(zf.namelist()[0]).decode("latin-1")
                snap.records.extend(parse_cbp(text, year, national))
    snap.notes.append("Extracted IT industries (NAICS 334 and selected groups, 511210, 518210, 519130, 5415 and its industries) on the NAICS 2017 basis of the files. Payroll converted from $1,000 to dollars.")
    return snap
