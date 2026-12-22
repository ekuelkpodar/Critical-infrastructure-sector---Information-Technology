"""Builders for every contract the Atlas publishes. Each returns a JSON-serialisable document."""
from __future__ import annotations

import json
from collections.abc import Callable
from dataclasses import dataclass
from datetime import UTC, datetime
from functools import lru_cache
from pathlib import Path
from typing import Any

from jsonschema import Draft202012Validator, FormatChecker
from sqlalchemy import select
from sqlalchemy.orm import Session

from atlas_analytics import observations as obs
from sector_core import models as m
from sector_core.disclosure import public_filter, scrub
from sector_core.modules import MODULES
from sector_core.publication import PUBLIC_CLASSIFICATIONS
from sector_core.sectors import SECTOR_CONFIGS, SECTOR_NUMBERS
from sector_core.settings import REPO_ROOT, get_settings

SCHEMA_DIR = REPO_ROOT / "contracts" / "schemas"
APP_VERSION = "0.1.0"
PRODUCER = "applied-insight/it-intelligence-atlas"


@dataclass(frozen=True)
class Contract:
    id: str
    version: str
    title: str
    description: str
    builder: Callable[..., Any]
    schema: str | None = None          # record schema (inside the ci-platform envelope) or document schema
    enveloped: bool = True             # wrapped in the ci-platform envelope
    counterpart: str | None = None     # external system this adapter targets
    media_type: str = "application/json"


def _now() -> str:
    return datetime.now(UTC).replace(microsecond=0).isoformat()


def _sector(session: Session) -> m.Sector:
    return session.scalar(select(m.Sector).where(m.Sector.is_primary.is_(True)))


def _envelope(session: Session, contract: Contract, records: list[dict], data_label: str = "public", notice: str | None = None) -> dict:
    s = _sector(session)
    doc = {"contract": contract.id, "contract_version": contract.version,
           "producer": {"system": PRODUCER, "version": APP_VERSION, "commit": None},
           "sector": {"slug": s.slug, "number": SECTOR_NUMBERS[s.slug], "name": s.name},
           "generated_at": _now(), "data_label": data_label, "records": records}
    if notice:
        doc["notice"] = notice
    return doc


# --------------------------------------------------------------------------- ci-platform contracts
def sector_manifest(session: Session) -> list[dict]:
    s = _sector(session)
    cfg = SECTOR_CONFIGS[get_settings().sector]
    datasets = []
    for ds in session.scalars(select(m.Dataset).order_by(m.Dataset.slug)):
        pub = [v for v in ds.versions if v.status == "published"]
        datasets.append({"slug": ds.slug, "name": ds.name, "source": ds.source.slug, "loaded": bool(pub),
                         "latest_version": pub[-1].version_label if pub else None})
    return [{
        "sector": {"slug": s.slug, "number": SECTOR_NUMBERS[s.slug], "name": s.name, "srma": s.srma, "description": s.description,
                   "classification_roots": list(cfg.classification_roots)},
        "application": {"name": "Information Technology Intelligence Atlas", "publisher": "Applied Insight", "version": APP_VERSION},
        "api": {"base_path": "/api/v1", "openapi": "/api/openapi.json", "contracts": "/api/v1/contracts"},
        "modules": [{"route": r, "title": t, "group": g} for g, r, t in MODULES],
        "datasets": datasets,
        "metrics": [{"slug": x.slug, "name": x.name, "unit": x.unit, "domain": x.domain} for x in session.scalars(select(m.Metric).order_by(m.Metric.slug))],
        "contracts": [{"id": c.id, "version": c.version, "path": f"/api/v1/contracts/{c.id}"} for c in CONTRACTS.values()],
        "shared_views": list(m.STATISTIC_VIEWS),
        "disclosure": {"finest_geography": "state", "public_statuses": ["published"], "public_classifications": sorted(PUBLIC_CLASSIFICATIONS)},
    }]


def observations(session: Session, dataset: str | None = None, region: str | None = "US", limit: int = 5000) -> list[dict]:
    rows = obs.fetch(session, dataset=dataset, region=region, limit=limit)
    regions = obs.region_names(session)
    out = []
    for o in rows:
        f = obs.full(o, regions)
        out.append({"metric": f["metric"]["slug"], "unit": o.unit, "entity": f["entity"],
                    "region": {"code": o.region_code, "level": f["region"]["level"]}, "period": o.period, "period_type": o.period_type,
                    "value": o.value, "suppression_status": o.suppression_status, "quality_flag": o.quality_flag, "coverage": o.coverage,
                    "source": {"slug": f["source"]["slug"], "name": f["source"]["name"], "url": f["source"]["url"] or None},
                    "dataset": f["dataset"]["slug"], "version": {"label": f["version"]["label"], "retrieved_at": f["version"]["retrieved_at"]}})
    return out


def graph(session: Session) -> list[dict]:
    nodes = list(session.scalars(select(m.KnowledgeGraphNode).where(public_filter(m.KnowledgeGraphNode)).order_by(m.KnowledgeGraphNode.key)))
    keys = {n.key for n in nodes}
    recs: list[dict] = [{"kind": "node", "key": n.key, "type": n.type, "label": n.label, "summary": n.summary, "route": n.route} for n in nodes]
    for e in session.scalars(select(m.KnowledgeGraphEdge).where(public_filter(m.KnowledgeGraphEdge)).order_by(m.KnowledgeGraphEdge.id)):
        if e.source_key in keys and e.target_key in keys:
            recs.append({"kind": "edge", "source": e.source_key, "target": e.target_key, "rel": e.rel_type, "confidence": e.confidence,
                         "verification_status": e.verification_status, "source_identifier": e.source_slug, "citation_url": e.citation_url,
                         "evidence": e.evidence})
    return scrub(recs)


# --------------------------------------------------------------------------- IT Atlas contracts
def _classes(session: Session) -> list[m.OntologyClass]:
    return list(session.scalars(select(m.OntologyClass).where(public_filter(m.OntologyClass)).order_by(m.OntologyClass.id)))


def cloud_ontology(session: Session) -> list[dict]:
    classes = _classes(session)
    iri = {c.slug: c.iri for c in classes}
    return [{"iri": c.iri, "slug": c.slug, "label": c.name, "definition": (c.details or {}).get("definition"),
             "parent_iri": iri.get(c.parent_slug) if c.parent_slug else None, "ontology": c.ontology or "",
             "equivalent_terms": list((c.details or {}).get("equivalent_terms") or []), "mappings": list((c.details or {}).get("mappings") or []),
             "sources": list(c.source_refs or [])} for c in classes]


def _ttl_str(v: str) -> str:
    return '"' + v.replace("\\", "\\\\").replace('"', '\\"').replace("\n", " ") + '"@en'


def cloud_ontology_turtle(session: Session) -> str:
    """Serialise the ontology as OWL in Turtle. Hand-written serializer: no RDF library dependency."""
    classes = _classes(session)
    iri = {c.slug: c.iri for c in classes}
    ns = sorted({c.iri.rsplit("#", 1)[0] for c in classes if c.iri and "#" in c.iri})
    base = ns[0] if ns else "https://applied-insight.example/ontology/cloud"
    lines = ["@prefix owl: <http://www.w3.org/2002/07/owl#> .", "@prefix rdfs: <http://www.w3.org/2000/01/rdf-schema#> .",
             "@prefix skos: <http://www.w3.org/2004/02/skos/core#> .", "@prefix dct: <http://purl.org/dc/terms/> .", "",
             f"<{base}> a owl:Ontology ;", f"    owl:versionInfo \"{CONTRACTS['cloud-ontology'].version}\" ;",
             f"    owl:versionIRI <{base}/{CONTRACTS['cloud-ontology'].version}> ;",
             "    rdfs:label \"Applied Insight Cloud Ontology\"@en ;",
             "    dct:publisher \"Applied Insight\" .", ""]
    for c in classes:
        if not c.iri:
            continue
        d = c.details or {}
        parts = [f"<{c.iri}> a owl:Class", f"rdfs:label {_ttl_str(c.name)}"]
        if c.parent_slug and iri.get(c.parent_slug):
            parts.append(f"rdfs:subClassOf <{iri[c.parent_slug]}>")
        if d.get("definition"):
            parts.append(f"skos:definition {_ttl_str(str(d['definition']))}")
        for t in d.get("equivalent_terms") or []:
            parts.append(f"skos:altLabel {_ttl_str(str(t))}")
        for mp in d.get("mappings") or []:
            parts.append(f"skos:note {_ttl_str('Mapping: ' + str(mp))}")
        parts.append(f"rdfs:isDefinedBy <{base}>")
        lines.append(" ;\n    ".join(parts) + " .")
        lines.append("")
    return "\n".join(lines)


def service_networks(session: Session) -> list[dict]:
    out = []
    for b in session.scalars(select(m.ServiceBlueprint).where(public_filter(m.ServiceBlueprint)).order_by(m.ServiceBlueprint.id)):
        dg = b.diagram or {}
        nodes = dg.get("nodes") or []
        index = {n["id"]: i for i, n in enumerate(nodes)}
        edges = [{"source": index[e["from"]], "target": index[e["to"]], "label": e.get("label")}
                 for e in dg.get("edges") or [] if e.get("from") in index and e.get("to") in index and e["from"] != e["to"]]
        out.append({"network": b.slug, "name": b.name, "directed": True, "classification": "fictional",
                    "nodes": [{"index": i, "id": n["id"], "label": n.get("label", n["id"]), "tier": n.get("tier", "")} for i, n in enumerate(nodes)],
                    "edges": edges, "edgelist": "".join(f"{e['source']} {e['target']}\n" for e in edges)})
    return out


# --------------------------------------------------------------------------- counterpart adapters
# ACIP (ekuelkpodar/Autonomous-Cyber-Defense) "ci-intelligence-indicators" contract, version 0.1
# (packages/aigov/integrations.py, INTEGRATIONS_VERSION integration-contracts-2026.12.1).
ACIP_UNITS = {"establishments": "count", "employees": "count"}
ACIP_MAX_RECORDS = 1000


def _acip_as_of(o: m.StatisticalObservation) -> str | None:
    """Reference date of the statistic, timezone-aware as ACIP requires."""
    p = o.period
    ds = o.dataset_version.dataset.slug
    if len(p) == 4 and p.isdigit():
        # CBP employment refers to the pay period including 12 March; OEWS estimates refer to May.
        month_day = "05-12" if ds.startswith("bls-oews") else "03-12"
        return f"{p}-{month_day}T00:00:00+00:00"
    if len(p) == 7 and p[4] == "-":
        return f"{p}-12T00:00:00+00:00"  # CES reference pay period includes the 12th
    return None


def acip_indicators(session: Session, tenant_ref: str = "TENANT") -> dict:
    rows = [o for o in obs.fetch(session, region="US") if o.value is not None and o.unit in ACIP_UNITS]
    # Latest period per (dataset, metric, entity) keeps the document within ACIP's 1000-record limit.
    latest: dict[tuple, m.StatisticalObservation] = {}
    for o in rows:
        k = (o.dataset_version.dataset.slug, o.metric.slug, o.entity_key)
        if k not in latest or o.period > latest[k].period:
            latest[k] = o
    records = []
    for (ds, metric, entity), o in sorted(latest.items()):
        as_of = _acip_as_of(o)
        if as_of is None:
            continue
        records.append({"sector_id": "information-technology", "indicator": f"{ds}.{metric}.{entity.replace(':', '-')}"[:100],
                        "value": float(o.value), "unit": ACIP_UNITS[o.unit], "as_of": as_of,
                        "source_ref": f"{o.source.name} ({o.source.url}) dataset {ds} version {o.dataset_version.version_label}"[:300],
                        "evidence_status": "observed"})
    return {"contract": "ci-intelligence-indicators", "contract_version": "0.1", "source_system": "it-intelligence-atlas",
            "tenant_ref": tenant_ref, "generated_at": _now(), "data_label": "imported", "records": records[:ACIP_MAX_RECORDS]}


# AEGIS-T2A (ekuelkpodar/AEGIS-T2A) framework catalog, compliance/catalog/schema/framework.schema.json, schema_version "1".
CSF_FUNCTIONS = [("GV", "Govern"), ("ID", "Identify"), ("PR", "Protect"), ("DE", "Detect"), ("RS", "Respond"), ("RC", "Recover")]
AEGIS_FRAMEWORK_ID = "it-atlas-controls-1"


def aegis_framework(session: Session) -> dict:
    fn_id = {name: code for code, name in CSF_FUNCTIONS}
    controls: list[dict] = [{"id": f"ITA-{code}", "title": name, "kind": "function"} for code, name in CSF_FUNCTIONS]
    counters: dict[str, int] = {}
    for c in session.scalars(select(m.SecurityControl).where(public_filter(m.SecurityControl)).order_by(m.SecurityControl.id)):
        fn = fn_id.get(str((c.details or {}).get("csf_function")))
        if fn is None:
            continue
        counters[fn] = counters.get(fn, 0) + 1
        item = {"id": f"ITA-{fn}-{counters[fn]:02d}", "title": c.name, "kind": "requirement", "parent": f"ITA-{fn}"}
        if c.category:
            item["family"] = c.category
        controls.append(item)
    return {"schema_version": "1", "id": AEGIS_FRAMEWORK_ID, "name": "Information Technology Intelligence Atlas defensive control library",
            "version": "1.0.0", "publisher": "Applied Insight",
            "source": {"title": "IT Intelligence Atlas - Cyber Defense Center control library", "url": "https://github.com/ekuelkpodar/Critical-infrastructure-sector---Information-Technology",
                       "published": "2026-12-20", "retrieved": datetime.now(UTC).date().isoformat(),
                       "notes": "Educational control library grouped by NIST CSF 2.0 function. The grouping is editorial, not an official NIST mapping. Control ids are assigned in library order and are stable within version 1."},
            "controls": controls}


# Network-Dynamics-Engine (ekuelkpodar/Network-Dynamics-Engine): POST /api/networks/upload body.
def nde_upload(session: Session, network: str | None = None) -> list[dict]:
    nets = service_networks(session)
    return [{"text": n["edgelist"], "name": f"IT Atlas fictional blueprint: {n['name']}", "directed": True, "weighted": False}
            for n in nets if network is None or n["network"] == network]


CONTRACTS: dict[str, Contract] = {c.id: c for c in [
    Contract("sector-manifest", "1.0.0", "Sector manifest", "Identity, modules, datasets, metrics and contracts of this sector atlas for the unified platform.",
             sector_manifest, "ci-platform/sector-manifest.v1.schema.json"),
    Contract("observations", "1.0.0", "Statistical observations", "Published national statistics with full provenance (add ?dataset= and ?region=).",
             observations, "ci-platform/observation.v1.schema.json"),
    Contract("knowledge-graph", "1.0.0", "Knowledge graph", "Published nodes and edges with edge provenance; joins across sector atlases on sector, industry and regulation keys.",
             graph, "ci-platform/graph.v1.schema.json"),
    Contract("cloud-ontology", "1.0.0", "Cloud ontology", "Classes of the Atlas cloud ontology (JSON); Turtle at /api/v1/contracts/cloud-ontology/turtle.",
             cloud_ontology, "it-atlas/cloud-ontology.v1.schema.json"),
    Contract("service-networks", "1.0.0", "Service dependency networks", "Fictional service blueprints as integer-indexed edge lists with node maps.",
             service_networks, "it-atlas/service-network.v1.schema.json"),
    Contract("acip-ci-intelligence-indicators", "0.1", "ACIP sector indicators", "National counts in the Autonomous-Cyber-Defense `ci-intelligence-indicators` envelope (contract 0.1).",
             acip_indicators, None, enveloped=False, counterpart="ekuelkpodar/Autonomous-Cyber-Defense"),
    Contract("aegis-framework-catalog", "1", "AEGIS framework catalog", "The control library as an AEGIS-T2A framework catalog (schema_version 1).",
             aegis_framework, None, enveloped=False, counterpart="ekuelkpodar/AEGIS-T2A"),
    Contract("nde-network-upload", "1.0.0", "Network-Dynamics-Engine upload bodies", "Request bodies for Network-Dynamics-Engine POST /api/networks/upload, one per fictional blueprint.",
             nde_upload, None, enveloped=False, counterpart="ekuelkpodar/Network-Dynamics-Engine"),
]}


def build(session: Session, contract_id: str, **params: Any) -> Any:
    c = CONTRACTS[contract_id]
    data = c.builder(session, **params)
    if not c.enveloped:
        return data
    return _envelope(session, c, data)


@lru_cache
def _validator(rel: str) -> Draft202012Validator:
    return Draft202012Validator(json.loads((SCHEMA_DIR / rel).read_text()), format_checker=FormatChecker())


def validate(contract_id: str, document: Any) -> list[str]:
    """Validate a built document against its own schemas. Returns error messages (empty when valid)."""
    c = CONTRACTS[contract_id]
    errors: list[str] = []
    if c.enveloped:
        errors += [f"envelope: {e.message}" for e in _validator("ci-platform/envelope.v1.schema.json").iter_errors(document)]
        records = document.get("records", []) if isinstance(document, dict) else []
    else:
        records = []
    if c.schema:
        v = _validator(c.schema)
        for i, r in enumerate(records):
            errors += [f"records[{i}]: {e.message}" for e in v.iter_errors(r)]
    return errors


def write_examples(session: Session, out_dir: Path) -> list[Path]:
    """Write every contract document (and the ontology as Turtle) to out_dir."""
    out_dir.mkdir(parents=True, exist_ok=True)
    paths = []
    for cid in CONTRACTS:
        p = out_dir / (f"{AEGIS_FRAMEWORK_ID}.json" if cid == "aegis-framework-catalog" else f"{cid}.json")
        p.write_text(json.dumps(build(session, cid), indent=1, ensure_ascii=False) + "\n")
        paths.append(p)
    ttl = out_dir / "cloud-ontology.ttl"
    ttl.write_text(cloud_ontology_turtle(session))
    paths.append(ttl)
    for n in service_networks(session):
        e = out_dir / "edgelists" / f"{n['network']}.edgelist"
        e.parent.mkdir(exist_ok=True)
        e.write_text(n["edgelist"])
        paths.append(e)
    return paths
