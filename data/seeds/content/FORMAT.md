# Seed content format (Information Technology Intelligence Atlas, Sector 13)

Each file in this directory is YAML with this shape:

```yaml
table: <table name>            # see list below
sources:                       # OPTIONAL extra sources not already in ../sources.yaml
  - {slug: some-slug, name: "...", publisher: "...", url: "https://...", license: "...", access_method: manual}
items:
  - slug: kebab-case-unique-within-table
    name: Display name
    category: Grouping label used for filters
    summary: One or two plain-language sentences a beginner can follow.
    details:                   # ordered mapping; values are a string or a list of strings
      some_field: text
      other_field: [item, item]
    sources: [source-slug, ...]          # at least one; slugs from ../sources.yaml or this file's `sources`
    related: ["control:network-segmentation", "GUIDED_BY regulation:nist-csf-2"]
    last_verified: 2026-12-20
    # plus table-specific top-level fields listed below
```

`related` entries are knowledge-graph keys `<prefix>:<slug>`, optionally preceded by a relationship
type (default `RELATED_TO`). Allowed types: BELONGS_TO, CLASSIFIED_AS, USED_IN, PRODUCES_CATEGORY,
DEPENDS_ON_CATEGORY, SUPPLIES_CATEGORY, RELATED_TO, REGULATED_BY, GUIDED_BY, PROTECTED_BY,
MITIGATED_BY, ASSOCIATED_WITH, REPORTED_BY, STUDIED_IN, DOCUMENTED_IN, LOCATED_IN_REGION.

The complete list of valid keys is in [SLUGS.md](SLUGS.md). A key that points at a slug that does not
exist is reported by the loader and dropped, and the test suite requires zero such warnings.

## Tables and their fields

| table | file | prefix | top-level extras | `details` keys (in order) |
|---|---|---|---|---|
| segments | segments.yaml | segment | naics[] (codes) | what_it_is, why_it_matters, major_components[], value_chain[], key_uses[], trends[], resilience, sections[] (optional `Heading :: paragraph` strings) |
| it_components | components.yaml | component | domain (one of the 8 segment slugs) | what_it_is, how_it_works, where_it_is_used[], dependencies[], resilience_considerations, security_considerations, standards[], industries[] (NAICS codes) |
| technologies | technologies.yaml | technology | — | layer (emerging), what_it_does, why_it_matters, role_in_it_sector, maturity, related_systems[], risks_and_open_questions[], defensive_practices[], standards_and_resources[] |
| ontology_classes | ontologies.yaml | ontology | iri, parent (ontology slug or null), ontology (vocabulary name) | definition, examples[], properties[], equivalent_terms[], mappings[] |
| workforce_roles | workforce.yaml | role | soc_code, soc_title | what_they_do, core_skills[], typical_tools[], education_paths[], career_progression[], related_frameworks[] |
| service_blueprints | services.yaml | service | diagram ({nodes: [{id, label, tier}], edges: [{from, to, label}], flows: [{name, description, steps: [node ids]}]}) | purpose, how_it_works, failure_modes[], resilience_patterns[], security_controls[], learning_points[] |
| threat_categories | threats.yaml | threat | — | business_consequences[], defensive_principles[], prevention[], detection[], incident_response[], recovery[], workforce_education[], guidance[] |
| security_controls | controls.yaml | control | — | csf_function (Govern/Identify/Protect/Detect/Respond/Recover), objective, threats_addressed[] (threat slugs), description, implementation_considerations[], roles[], evidence[], verification[], standards[], limitations, availability_note |
| reliability_practices | reliability.yaml | reliability | — | what_it_is, why_it_matters, key_elements[], common_pitfalls[], related_requirements[] |
| guidance_topics | guidance.yaml | guidance | module (physical-security / emergency-preparedness / resilience) | principles[], checklist[], training_points[] |
| facility_types | facility_types.yaml | facility | — | purpose, economic_role, service_categories[], resource_requirements[], workforce_roles[], operational_functions[], environmental_considerations, reliability_practices[], cybersecurity_requirements[], regulations[] (regulation slugs), sustainability_opportunities[] |
| regulatory_documents | regulations.yaml | regulation | issuing_authority, jurisdiction, doc_type (law / regulation / proposed_rule / voluntary_standard / guidance / program), publication_date, revision_date, effective_date, legal_status, official_url, versions[] ({label, date, change_summary}) | scope, applicability, relevant_controls[] |
| incidents | incidents.yaml | incident | date, incident_category, investigation_status, official_url, lessons[] ({lesson, kind: resilience_lesson / defensive_recommendation, evidence_status: verified / preliminary / unverified}) | documented_facts[], consequences, findings[], unknowns[], remediation |
| materials | materials.yaml | material | — | what_it_is, role_in_it_sector, typical_sources[], dependent_technologies[], resilience_considerations |
| organizations | organizations.yaml | org | website, hq_country, org_type, parent (org slug) | mission, industry_categories[], focus_areas[], public_resources[], role_in_sector_resilience |
| industry_categories | ecosystem.yaml | category | crosswalk[] ({system, code, title, note}) | role, examples[], relationship_to_core_naics |
| learning_courses | courses.yaml | course | level (beginner / intermediate / advanced), modules[] ({slug, title, body[] paragraphs, key_terms[] ({term, definition}), see_also[] (app routes)}), quiz[] ({q, options[], answer (0-based index), explain}) | objectives[], further_reading[] |
| assessment_templates | assessment_templates.yaml | assessment | — | domains[] |

Dates are ISO `YYYY-MM-DD` (or `YYYY` when only the year is certain); use `null` when unknown.
Never invent statistics, citations, identifiers or URLs. Omit what you cannot support. Quantitative
figures belong in `statistical_observations` (loaded from snapshots with provenance), not in prose.
