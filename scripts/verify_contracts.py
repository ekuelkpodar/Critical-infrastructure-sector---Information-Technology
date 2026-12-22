"""Verify the Atlas's contract documents against the counterpart repositories' own code.

Nothing here is simulated: each check imports or runs the counterpart's validator on a document this Atlas built.
Usage (counterparts cloned side by side, each with its own environment prepared as described in contracts/VERIFICATION.md):

    uv run atlas contracts export --out contracts/examples
    uv run python scripts/verify_contracts.py --refs /path/to/clones \\
        --acip-python /path/to/acip-venv/bin/python --nde-python /path/to/nde-venv/bin/python --aegis-dir /path/to/aegis-copy-with-node_modules

Writes contracts/verification.json. A counterpart that cannot be run is recorded as "not_verified" with the reason.
"""
from __future__ import annotations

import argparse
import json
import shutil
import subprocess
import tempfile
from datetime import UTC, datetime
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
EXAMPLES = ROOT / "contracts" / "examples"


def _git(repo: Path) -> dict:
    def run(*a: str) -> str:
        return subprocess.run(["git", "-C", str(repo), *a], capture_output=True, text=True, check=True).stdout.strip()
    return {"commit": run("rev-parse", "HEAD"), "commit_date": run("log", "-1", "--format=%cs"), "remote": run("remote", "get-url", "origin")}


def _py(python: str, cwd: Path, code: str, env_path: str | None = None) -> tuple[int, str, str]:
    p = subprocess.run([python, "-I", "-c", code] if env_path is None else [python, "-c", code], cwd=cwd, capture_output=True, text=True,
                       timeout=600, env={"PYTHONPATH": env_path or "", "PATH": "/usr/bin:/bin"})
    return p.returncode, p.stdout, p.stderr


ACIP_CODE = r"""
import json, sys
from packages.aigov.integrations import CONTRACTS, INTEGRATIONS_VERSION, read
from packages.aigov.sectors import BY_ID
doc = json.load(open(sys.argv[1] if len(sys.argv) > 1 else %r))
out = read(doc, "TENANT")
print(json.dumps({"integrations_version": INTEGRATIONS_VERSION, "contract_version": CONTRACTS["ci-intelligence-indicators"]["version"],
                  "sector_known": "information-technology" in BY_ID, "received": out["received"], "accepted": len(out["accepted"]),
                  "rejected": out["rejected"][:5], "stored": out["stored"]}))
try:
    read(dict(doc, tenant_ref="ANOTHER"), "TENANT"); print(json.dumps({"tenant_guard": False}))
except Exception as e:
    print(json.dumps({"tenant_guard": True, "error": type(e).__name__}))
"""

TURTLE_CODE = r"""
import json, rdflib
from rdflib.namespace import OWL, RDF, RDFS
g = rdflib.Graph(); g.parse(%r, format="turtle")
print(json.dumps({"triples": len(g), "classes": len(set(g.subjects(RDF.type, OWL.Class))),
                  "subclass_links": len(list(g.triples((None, RDFS.subClassOf, None)))), "ontologies": len(set(g.subjects(RDF.type, OWL.Ontology)))}))
"""

NDE_CODE = r"""
import json
from fastapi.testclient import TestClient
from unde.api.app import create_app
from unde.api.networks import parse_edgelist
bodies = json.load(open(%r))
import tempfile
client = TestClient(create_app(data_dir=tempfile.mkdtemp()))
res = []
for b in bodies:
    g, names = parse_edgelist(b["text"], b["directed"], b["weighted"])
    r = client.post("/api/networks/upload", json=b)
    j = r.json() if r.headers.get("content-type", "").startswith("application/json") else {}
    res.append({"name": b["name"], "parse_nodes": g.n_nodes, "parse_edges": g.n_edges, "kept_own_numbers": names == [str(i) for i in range(len(names))],
                "http_status": r.status_code, "network_id": bool(j.get("id") or j.get("network_id")), "detail": None if r.status_code == 200 else r.text[:200]})
print(json.dumps(res))
"""


def verify_acip(refs: Path, python: str | None) -> dict:
    repo = refs / "Autonomous-Cyber-Defense"
    if not python or not repo.exists():
        return {"status": "not_verified", "reason": "ACIP clone or its Python environment not supplied"}
    doc = EXAMPLES / "acip-ci-intelligence-indicators.json"
    rc, out, err = _py(python, repo, ACIP_CODE % str(doc), env_path=str(repo))
    if rc != 0:
        return {"status": "failed", "repo": _git(repo), "stderr": err[-800:]}
    lines = [json.loads(x) for x in out.strip().splitlines()]
    r = lines[0] | lines[1]
    ok = r["sector_known"] and r["accepted"] == r["received"] > 0 and not r["rejected"] and r["tenant_guard"]
    return {"status": "passed" if ok else "failed", "repo": _git(repo), "check": "packages.aigov.integrations.read(document, tenant)", "result": r}


def verify_turtle(refs: Path, python: str | None) -> dict:
    """The ontology Turtle is parsed with rdflib (taken from the ACIP environment, which pins it)."""
    if not python:
        return {"status": "not_verified", "reason": "no Python environment with rdflib supplied"}
    rc, out, err = _py(python, ROOT, TURTLE_CODE % str(EXAMPLES / "cloud-ontology.ttl"))
    if rc != 0:
        return {"status": "failed", "stderr": err[-800:]}
    r = json.loads(out)
    classes = len(json.loads((EXAMPLES / "cloud-ontology.json").read_text())["records"])
    return {"status": "passed" if r["classes"] == classes and r["ontologies"] == 1 else "failed", "check": "rdflib Turtle parse", "result": r,
            "expected_classes": classes}


def verify_nde(refs: Path, python: str | None) -> dict:
    repo = refs / "Network-Dynamics-Engine"
    if not python or not repo.exists():
        return {"status": "not_verified", "reason": "Network-Dynamics-Engine clone or its Python environment not supplied"}
    rc, out, err = _py(python, repo, NDE_CODE % str(EXAMPLES / "nde-network-upload.json"))
    if rc != 0:
        return {"status": "failed", "repo": _git(repo), "stderr": err[-800:]}
    res = json.loads(out)
    nets = {n["name"]: n for n in (json.loads((EXAMPLES / "service-networks.json").read_text())["records"])}
    ok = bool(res) and all(r["http_status"] == 200 for r in res)
    for r in res:
        n = nets[r["name"].removeprefix("IT Atlas fictional blueprint: ")]
        used = {e["source"] for e in n["edges"]} | {e["target"] for e in n["edges"]}
        r["expected_nodes"], r["expected_edges"] = len(used), len(n["edges"])
        ok &= r["parse_edges"] == len(n["edges"]) and r["parse_nodes"] == len(used)
    return {"status": "passed" if ok else "failed", "repo": _git(repo), "check": "unde.api.networks.parse_edgelist and POST /api/networks/upload (TestClient)",
            "result": res}


def verify_aegis(refs: Path, aegis_dir: Path | None) -> dict:
    repo = refs / "AEGIS-T2A"
    if not aegis_dir or not (aegis_dir / "node_modules").exists():
        return {"status": "not_verified", "reason": "AEGIS-T2A copy with node_modules not supplied"}
    doc = json.loads((EXAMPLES / "it-atlas-controls-1.json").read_text())
    with tempfile.TemporaryDirectory() as tmp:
        work = Path(tmp) / "aegis"
        shutil.copytree(aegis_dir, work, symlinks=True, ignore=shutil.ignore_patterns(".git"))
        (work / "compliance" / "catalog" / "frameworks" / f"{doc['id']}.json").write_text(json.dumps(doc, indent=2))
        p = subprocess.run(["npm", "run", "-s", "catalog:validate"], cwd=work, capture_output=True, text=True, timeout=600)
    # Schema check with the counterpart's own JSON Schema, independent of the CLI.
    from jsonschema import Draft202012Validator
    schema = json.loads((repo / "compliance" / "catalog" / "schema" / "framework.schema.json").read_text())
    schema_errors = [e.message for e in Draft202012Validator(schema).iter_errors(doc)]
    out = (p.stdout + p.stderr).strip()
    ok = p.returncode == 0 and not schema_errors and doc["id"] in out
    return {"status": "passed" if ok else "failed", "repo": _git(repo), "check": "framework.schema.json + `npm run catalog:validate` with the framework added",
            "result": {"exit_code": p.returncode, "schema_errors": schema_errors[:5], "controls": len(doc["controls"]), "output": out[-1500:]}}


def main() -> None:
    ap = argparse.ArgumentParser()
    ap.add_argument("--refs", type=Path, required=True)
    ap.add_argument("--acip-python")
    ap.add_argument("--nde-python")
    ap.add_argument("--aegis-dir", type=Path)
    a = ap.parse_args()
    co = a.refs / "Cloud-Ontologies"
    co_files = sorted(p.name for p in co.iterdir() if p.name != ".git") if co.exists() else []
    report = {
        "_verified_on": datetime.now(UTC).date().isoformat(),
        "acip-ci-intelligence-indicators": verify_acip(a.refs, a.acip_python),
        "aegis-framework-catalog": verify_aegis(a.refs, a.aegis_dir),
        "nde-network-upload": verify_nde(a.refs, a.nde_python),
        "cloud-ontology": verify_turtle(a.refs, a.acip_python) | {
            "counterpart": "ekuelkpodar/Cloud-Ontologies",
            "counterpart_status": "not_verified",
            "counterpart_reason": f"The repository holds only {', '.join(co_files) or 'nothing'}: there is no schema, ontology or code to verify against.",
            **({"counterpart_repo": _git(co)} if co.exists() else {})},
    }
    out = ROOT / "contracts" / "verification.json"
    out.write_text(json.dumps(report, indent=1) + "\n")
    for k, v in report.items():
        if not k.startswith("_"):
            print(f"{k}: {v['status']}")


if __name__ == "__main__":
    main()
