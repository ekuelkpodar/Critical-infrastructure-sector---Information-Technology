"""Ingestion parsers (pure functions), simulations and assessment scoring."""
from atlas_analytics.assessment import score
from atlas_ingestion.bls import SERIES, parse_bls
from atlas_ingestion.cbp import parse_cbp
from atlas_ingestion.oews import DATATYPES, OCCUPATIONS, parse_oews, series_id
from atlas_simulation.models import MODELS, parameter_schema, run_model, sensitivity

CBP = """fipstate,naics,lfo,emp_nf,emp,qp1_nf,qp1,ap_nf,ap,est
48,334///,-,G,74000,G,1,G,9000000,1277
48,334413,-,D,0,D,0,D,0,40
48,334///,C,G,100,G,1,G,1,5
48,311///,-,G,5,G,1,G,1,9
48,5415//,-,G,90000,G,1,G,8000000,9000
"""


def test_cbp_parser_keeps_it_totals_and_marks_withheld_cells_missing():
    rows = parse_cbp(CBP, 2023, national=False)
    assert rows and all(r.entity_key.split(":")[1].startswith(("334", "511", "518", "519", "5415")) for r in rows)   # food manufacturing (311) is ignored
    tx = [r for r in rows if r.region_code == "48"]
    est = [r for r in tx if r.metric == "establishments" and r.entity_key == "naics:334"]
    assert len(est) == 1 and est[0].value == 1277          # the legal-form sub-row (lfo=C) is not double counted
    assert [r.value for r in tx if r.metric == "establishments" and r.entity_key == "naics:5415"] == [9000]
    assert "NAICS 2017" in est[0].coverage                  # the CBP 2023 file publishes information industries on the NAICS 2017 basis
    emp = [r for r in tx if r.metric == "employment" and r.entity_key == "naics:334413"]
    assert emp and emp[0].value is None and emp[0].suppression_status == "suppressed_by_source"   # withheld is missing, never zero
    # states the source file omits are recorded as withheld-by-source, not silently dropped and not zero
    absent = [r for r in rows if r.region_code == "01"]
    assert absent and all(r.value is None and r.suppression_status == "suppressed_by_source" for r in absent)


def test_bls_parser_ignores_unknown_series_and_missing_values():
    sid = next(iter(SERIES))
    payload = {"status": "REQUEST_SUCCEEDED", "message": [], "Results": {"series": [
        {"seriesID": sid, "data": [{"year": "2026", "period": "M10", "value": "377.385", "footnotes": [{}]}, {"year": "2026", "period": "M09", "value": "-", "footnotes": [{}]},
                                   {"year": "2026", "period": "M13", "value": "370.0", "footnotes": [{}]}]},
        {"seriesID": "UNKNOWN", "data": [{"year": "2026", "period": "M10", "value": "1", "footnotes": [{}]}]}]}}
    records, _ = parse_bls(payload)
    assert {r.period for r in records if r.value is not None} == {"2026-10"}
    assert all(r.value is None or r.value > 0 for r in records)


def test_oews_series_ids_and_parser():
    soc = next(iter(OCCUPATIONS))
    sid = series_id(soc, "01")
    assert sid == f"OEUN0000000000000{soc.replace('-', '')}01" and len(sid) == 25
    payload = {"status": "REQUEST_SUCCEEDED", "message": [], "Results": {"series": [
        {"seriesID": sid, "data": [{"year": "2025", "period": "A01", "value": "1687890", "footnotes": [{}]},
                                   {"year": "2024", "period": "A01", "value": "-", "footnotes": [{"code": "5"}]}]},
        {"seriesID": "OEUN000000000000099999901", "data": [{"year": "2025", "period": "A01", "value": "1", "footnotes": [{}]}]}]}}
    records, _ = parse_oews(payload)
    assert {r.entity_key for r in records} == {f"soc:{soc}"}
    by = {r.period: r for r in records}
    assert by["2025"].value == 1687890 and by["2025"].metric == DATATYPES["01"][0]
    assert "2024" not in by or (by["2024"].value is None and by["2024"].suppression_status != "none")   # missing, never zero


def test_every_simulation_is_reproducible_and_labelled_synthetic():
    for slug in MODELS:
        a, b, c = run_model(slug, {}, 7), run_model(slug, {}, 7), run_model(slug, {}, 8)
        assert a["series"] == b["series"] and a["summary"] == b["summary"], slug
        assert a["synthetic"] is True and "synthetic" in a["notice"].lower()
        assert a["seed"] == 7 and a["headline"]["label"]
        if slug != "inventory-dynamics":                    # the system-dynamics model is deterministic
            assert a["series"] != c["series"], slug


def test_simulation_parameters_are_bounded_and_levers_are_defensive():
    import pytest
    for slug in MODELS:
        schema = parameter_schema(slug)
        assert schema and all(p["min"] <= p["default"] <= p["max"] for p in schema)
        with pytest.raises(Exception):
            run_model(slug, {schema[0]["name"]: schema[0]["max"] * 1000 + 1e9}, 1)
        s = sensitivity(slug, {}, 3)
        levers = {p["name"] for p in schema if p["lever"]}
        assert {r["parameter"] for r in s["rows"]} <= levers and s["rows"]


def test_more_reserve_inventory_does_not_reduce_service_level():
    low = run_model("supply-disruption", {"reserve_days": 0}, 11)["headline"]["value"]
    high = run_model("supply-disruption", {"reserve_days": 20}, 11)["headline"]["value"]
    assert high >= low


TEMPLATE = {"scale": [{"level": i, "name": n} for i, n in enumerate(["Not assessed", "Initial", "Developing", "Defined", "Managed", "Continuously improving"])],
            "disclaimer": "educational", "domains": [
                {"key": "a", "name": "A", "practices": [{"key": "a1", "text": "A1", "evidence": "doc"}, {"key": "a2", "text": "A2"}]},
                {"key": "b", "name": "B", "practices": [{"key": "b1", "text": "B1"}]}]}


def test_assessment_scoring_treats_unrated_as_missing_not_zero():
    r = score(TEMPLATE, {"a1": {"level": 4, "evidence_checked": True}, "ghost": {"level": 5}})
    a, b = r["domains"]
    assert a["average"] == 4 and a["assessed"] == 1          # a2 is unrated and excluded, not averaged in as 0
    assert b["average"] is None and b["level_name"] == "Not assessed"
    assert r["overall"] == 4 and r["completion"]["assessed"] == 1 and r["completion"]["practices"] == 3
    empty = score(TEMPLATE, {})
    assert empty["overall"] is None and all(not v for v in empty["roadmap"].values())


def test_assessment_roadmap_prioritises_lowest_practices():
    r = score(TEMPLATE, {"a1": {"level": 1}, "a2": {"level": 2}, "b1": {"level": 3}})
    assert [x["practice"] for x in r["roadmap"]["Now"]] == ["A1"]
    assert [x["practice"] for x in r["roadmap"]["Next"]] == ["A2"]
    assert [x["practice"] for x in r["roadmap"]["Later"]] == ["B1"]
