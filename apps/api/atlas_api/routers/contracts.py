"""Versioned data contracts for the unified platform and for counterpart systems (read-only, published data only)."""
from __future__ import annotations

import json

from fastapi import APIRouter, HTTPException, Query, Response

from atlas_contracts import CONTRACTS, build, validate
from atlas_contracts.exporters import SCHEMA_DIR, cloud_ontology_turtle
from sector_core.settings import REPO_ROOT

from ..deps import Db

router = APIRouter(prefix="/contracts", tags=["contracts"])


def _verification() -> dict:
    p = REPO_ROOT / "contracts" / "verification.json"
    return json.loads(p.read_text()) if p.exists() else {}


def _summary(ver: dict, cid: str) -> dict | None:
    """Flat summary of contracts/verification.json for one contract (see contracts/VERIFICATION.md for the full record)."""
    r = ver.get(cid)
    if not r:
        return None
    repo = r.get("repo") or r.get("counterpart_repo") or {}
    out = {"status": r["status"], "checked_on": ver.get("_verified_on"), "method": r.get("check") or r.get("reason"),
           "repository": repo.get("remote"), "commit": repo.get("commit")}
    if "counterpart_status" in r:
        out["counterpart_status"] = r["counterpart_status"]
        out["notes"] = r.get("counterpart_reason")
    return out


@router.get("")
def list_contracts() -> dict:
    ver = _verification()
    return {"contracts": [{"id": c.id, "version": c.version, "title": c.title, "description": c.description, "enveloped": c.enveloped,
                           "schema": c.schema, "counterpart": c.counterpart, "path": f"/api/v1/contracts/{c.id}",
                           "verification": _summary(ver, c.id)} for c in CONTRACTS.values()],
            "schemas": sorted(str(p.relative_to(SCHEMA_DIR)) for p in SCHEMA_DIR.rglob("*.schema.json")),
            "verified_on": ver.get("_verified_on"),
            "note": "Counterpart compatibility is claimed only where contracts/VERIFICATION.md records a passing check against that repository."}


@router.get("/schemas/{group}/{name}")
def schema(group: str, name: str) -> Response:
    p = (SCHEMA_DIR / group / name).resolve()
    if SCHEMA_DIR.resolve() not in p.parents or not p.is_file() or not name.endswith(".schema.json"):
        raise HTTPException(404, "Unknown schema")
    return Response(p.read_text(), media_type="application/schema+json")


@router.get("/cloud-ontology/turtle")
def ontology_turtle(db: Db) -> Response:
    return Response(cloud_ontology_turtle(db), media_type="text/turtle",
                    headers={"Content-Disposition": 'attachment; filename="it-atlas-cloud-ontology.ttl"'})


@router.get("/{contract_id}")
def get_contract(contract_id: str, db: Db, dataset: str | None = None, region: str | None = Query("US", max_length=8),
                 download: bool = False) -> Response:
    if contract_id not in CONTRACTS:
        raise HTTPException(404, "Unknown contract")
    params = {"dataset": dataset, "region": region} if contract_id == "observations" else {}
    doc = build(db, contract_id, **params)
    errors = validate(contract_id, doc)
    if errors:
        raise HTTPException(500, f"Contract document failed its own schema: {errors[:3]}")
    headers = {"Content-Disposition": f'attachment; filename="{contract_id}.json"'} if download else {}
    return Response(json.dumps(doc, ensure_ascii=False), media_type="application/json", headers=headers)
