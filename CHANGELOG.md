# Changelog

## 0.2.0 — 2026-12-20 (unreleased): Information Technology Intelligence Atlas

Forked from the Chemical Intelligence Atlas 0.1.0 (below) and converted to CISA sector 13, Information Technology.
See IMPLEMENTATION_PLAN.md for the honest status of every item.

### Added
- IT sector identity (`information-technology`, number 13 of 16) and IT module set: eight segments (hardware, semiconductors, cloud computing, software engineering, digital infrastructure, databases, AI infrastructure, enterprise architecture), technology catalog, cloud ontology, workforce intelligence, interactive service blueprints, reliability engineering, critical inputs, integrations.
- New tables: `it_components`, `ontology_classes`, `workforce_roles`, `service_blueprints`, `reliability_practices` (replacing chemicals, products, hazard categories and process-safety controls); `workforce_statistics` view.
- Live data snapshots retrieved 2026-12-20: Census CBP (NAICS 334/511210/518210/519130/5415 families, 2017/2022/2023), BLS CES and PPI series, BLS OEWS for 17 computing occupations (new adapter), OpenAlex IT research.
- Two simulation models: cascading service failure and vulnerability patch backlog.
- Versioned data contracts (`contracts/`, `services/contracts`, `/api/v1/contracts`, `atlas contracts export`) for the 16-sector platform, plus adapters verified against Autonomous-Cyber-Defense, AEGIS-T2A and Network-Dynamics-Engine (`contracts/VERIFICATION.md`).

### Removed
- Chemical content, FAOSTAT, EPA TRI, PubChem and Census-API adapters, and the chemical-only pages.

### Fixed
- CBP vintage labelling: the 2022 and 2023 CBP files publish information industries on the NAICS 2017 basis; observations now say so.

## 0.1.0 — 2026-12-15 (Chemical Intelligence Atlas)

First working version of the upstream Chemical Atlas.

### Added
- FastAPI backend with a 49-table schema, Alembic migration, SQLite and PostgreSQL support, and the `atlas` CLI (migrate, seed, ingest, review, set-role, serve).
- Publication workflow, data classifications, role-based access and a server-side disclosure layer.
- Ingestion adapters for Census County Business Patterns, BLS, FAOSTAT, EPA TRI, PubChem, OpenAlex and Census international trade (the last not yet run), with validation, versioned snapshots and a review queue.
- Seed content: 55 industries, 54 chemicals, 49 security controls, 29 technologies, 13 threat categories, 15 process-safety topics, 38 guidance topics, 12 incident case studies, 20 regulatory documents, 69 organisations, 24 courses; knowledge graph of 546 nodes and 2,625 edges.
- Next.js application with 36 modules: dashboard, taxonomy, encyclopedia with 3D structures, state atlas, knowledge graph, supply chain, cross-sector explorer, statistics explorers, security and safety libraries, simulation laboratory, research index, academy, reports and sharing, assistant, private self-assessment, data registry, administration.
- Accounts with sessions, CSRF protection, rate limiting, audit log and account deletion.
- Test suites: 68 API tests, 12 unit tests, 84 end-to-end, accessibility and mobile tests.
- Documentation set, CI workflow (passing on GitHub Actions) and a Docker Compose stack (not yet run).
- README screenshots (`scripts/capture-screenshots.mjs`) and a static project page for GitHub Pages (`docs/index.html`).

### Fixed during verification
- Region code columns were too narrow for census-region codes on PostgreSQL.
- Charts could take their first paint with light-theme colours in dark mode.
- The assistant's request screen missed some instruction-override phrasings.
- Small touch targets in related-link lists; horizontal overflow on the overview page at phone width.
- Uvicorn's access log recorded query strings; it is now disabled in favour of the path-only structured log.
- Deleting an account now also deletes that user's published collections.
- A fresh clone could not build the web app because `apps/web/public/` did not exist (found by the first CI run).
- Radar chart axis labels were clipped in narrow cards; long names now wrap.
