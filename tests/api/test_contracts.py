"""Versioned data contracts: every document validates against its own schema, carries no forbidden field,
and the counterpart adapters keep to the shapes recorded in contracts/VERIFICATION.md."""
import json
import re
from datetime import datetime
from pathlib import Path

import pytest

from atlas_contracts import CONTRACTS, build, validate
from atlas_contracts.exporters import ACIP_MAX_RECORDS, cloud_ontology_turtle
from sector_core import disclosure
from sector_core.db import session_scope
from sector_core.modules import MODULES
from sector_core.sectors import SECTOR_NUMBERS, SECTORS
from sector_core.settings import REPO_ROOT

V = "/api/v1"


@pytest.mark.parametrize("cid", list(CONTRACTS))
def test_every_contract_validates_and_discloses_nothing_forbidden(seeded, cid):
    with session_scope() as s:
        doc = build(s, cid)
    assert validate(cid, doc) == []
    assert disclosure.find_forbidden(doc) == []


def test_sector_identity_is_sector_13_of_16(seeded):
    assert len(SECTORS) == 16 and SECTOR_NUMBERS["information-technology"] == 13 and SECTOR_NUMBERS["chemical"] == 1
    with session_scope() as s:
        doc = build(s, "sector-manifest")
    assert doc["sector"] == {"slug": "information-technology", "number": 13, "name": "Information Technology"}
    m = doc["records"][0]
    assert {c["id"] for c in m["contracts"]} == set(CONTRACTS)
    assert m["disclosure"]["finest_geography"] == "state"


def test_every_module_route_has_a_page():
    app_dir = REPO_ROOT / "apps" / "web" / "src" / "app"
    for _, route, _ in MODULES:
        parts = route.strip("/").split("/")
        direct = app_dir.joinpath(*parts, "page.tsx")
        dynamic = app_dir.joinpath(parts[0], "[slug]", "page.tsx") if len(parts) == 2 else None
        assert direct.exists() or (dynamic and dynamic.exists()), route


def test_observation_contract_keeps_each_observation_provenance(seeded):
    with session_scope() as s:
        doc = build(s, "observations", dataset="census-cbp-it")
    recs = doc["records"]
    assert recs and all(r["dataset"] == "census-cbp-it" and r["version"]["label"] and r["source"]["slug"] for r in recs)
    assert all(r["value"] is None for r in recs if r["suppression_status"] != "none")


def test_acip_document_matches_its_recorded_contract(seeded):
    """Shape of ekuelkpodar/Autonomous-Cyber-Defense packages/aigov/integrations.py (ci-intelligence-indicators 0.1)."""
    with session_scope() as s:
        doc = build(s, "acip-ci-intelligence-indicators", tenant_ref="demo")
    assert set(doc) == {"contract", "contract_version", "source_system", "tenant_ref", "generated_at", "data_label", "records"}
    assert doc["contract"] == "ci-intelligence-indicators" and re.fullmatch(r"\d+\.\d+", doc["contract_version"]) and doc["tenant_ref"] == "demo"
    assert doc["data_label"] in ("synthetic", "imported") and 0 < len(doc["records"]) <= ACIP_MAX_RECORDS
    keys = set()
    for r in doc["records"]:
        assert set(r) == {"sector_id", "indicator", "value", "unit", "as_of", "source_ref", "evidence_status"}
        assert r["sector_id"] == "information-technology" and r["unit"] in ("count", "ratio", "minutes", "percent")
        assert 1 <= len(r["indicator"]) <= 100 and 1 <= len(r["source_ref"]) <= 300 and r["evidence_status"] == "observed"
        assert datetime.fromisoformat(r["as_of"]).tzinfo is not None and isinstance(r["value"], float)
        k = (r["sector_id"], r["indicator"], r["as_of"])
        assert k not in keys
        keys.add(k)


def test_aegis_framework_matches_the_counterpart_schema(seeded):
    """Validated against AEGIS-T2A's framework.schema.json, a copy of which is kept under contracts/counterparts/."""
    from jsonschema import Draft202012Validator
    schema = json.loads((REPO_ROOT / "contracts" / "counterparts" / "aegis-t2a" / "framework.schema.json").read_text())
    with session_scope() as s:
        doc = build(s, "aegis-framework-catalog")
    assert [e.message for e in Draft202012Validator(schema).iter_errors(doc)] == []
    ids = [c["id"] for c in doc["controls"]]
    assert len(ids) == len(set(ids)) and all(c.get("parent") in ids for c in doc["controls"] if "parent" in c)
    assert len(doc["controls"]) > 6, "controls should be grouped under the six CSF functions"


def test_nde_upload_bodies_are_integer_edgelists_of_fictional_systems(seeded):
    with session_scope() as s:
        bodies = build(s, "nde-network-upload")
        nets = build(s, "service-networks")["records"]
    assert bodies and len(bodies) == len(nets)
    for b, n in zip(bodies, nets):
        assert set(b) == {"text", "name", "directed", "weighted"} and n["classification"] == "fictional"
        lines = [line.split() for line in b["text"].splitlines()]
        assert lines and all(len(p) == 2 and p[0].isdigit() and p[1].isdigit() for p in lines)
        assert all(int(x) < len(n["nodes"]) for p in lines for x in p)


def test_ontology_turtle_declares_every_class(seeded):
    with session_scope() as s:
        ttl = cloud_ontology_turtle(s)
        classes = build(s, "cloud-ontology")["records"]
    assert classes and ttl.count(" a owl:Class") == len(classes)
    assert all(c["iri"].startswith("https://") for c in classes)


def test_contract_api(client):
    d = client.get(V + "/contracts").json()
    assert {c["id"] for c in d["contracts"]} == set(CONTRACTS) and d["schemas"]
    assert client.get(V + "/contracts/not-a-contract").status_code == 404
    assert client.get(V + "/contracts/schemas/ci-platform/../../../pyproject.toml").status_code == 404
    r = client.get(V + "/contracts/cloud-ontology/turtle")
    assert r.status_code == 200 and r.headers["content-type"].startswith("text/turtle")
    assert client.get(V + "/contracts/schemas/ci-platform/envelope.v1.schema.json").status_code == 200


def test_committed_examples_still_validate():
    ex = REPO_ROOT / "contracts" / "examples"
    for cid, c in CONTRACTS.items():
        p = ex / ("it-atlas-controls-1.json" if cid == "aegis-framework-catalog" else f"{cid}.json")
        if c.enveloped and p.exists():
            assert validate(cid, json.loads(p.read_text())) == [], cid


def test_counterpart_claims_match_the_verification_record():
    ver = json.loads((REPO_ROOT / "contracts" / "verification.json").read_text())
    for cid, c in CONTRACTS.items():
        if c.counterpart:
            assert ver[cid]["status"] == "passed", f"{cid} is offered for {c.counterpart} without a passing verification"
    assert ver["cloud-ontology"]["counterpart_status"] == "not_verified"
    assert Path(REPO_ROOT / "contracts" / "VERIFICATION.md").exists()
