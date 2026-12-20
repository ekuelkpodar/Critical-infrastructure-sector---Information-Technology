# Information Technology Intelligence Atlas

**Understanding, visualizing and protecting America's Information Technology critical infrastructure** · Applied Insight · Sector 13 of the 16 U.S. critical infrastructure sectors

A working web application for learning about the U.S. Information Technology Sector: the hardware and semiconductors it is built on, the cloud, software, data and AI platforms that run on it, the digital infrastructure that connects it, the people who build and defend it, and how organisations keep it secure, reliable and resilient. It is built for students, engineers, defenders, researchers and policymakers.

It is a fork of the [Chemical Intelligence Atlas](https://github.com/ekuelkpodar/Critical-infrastructure-sector---Chemical) and keeps its architecture, design system and rules. It is deliberately **not** a reconnaissance tool: there are no facility locations, hostnames, IP addresses, network details or security assessments of real organisations anywhere in it. See [DISCLOSURE_POLICY.md](DISCLOSURE_POLICY.md).

![National overview: KPI cards with period, scope, source and verification date](docs/screenshots/overview.png)

| | |
|---|---|
| **Service blueprints**: fictional architectures by tier, with step-through request flows.<br>![Service blueprint](docs/screenshots/services.png) | **Integrations**: versioned contracts; compatibility shown only where verified.<br>![Integrations](docs/screenshots/integrations.png) |
| **Cloud ontology**: 36 classes, JSON and OWL Turtle export.<br>![Cloud ontology](docs/screenshots/ontology.png) | **Workforce**: BLS OEWS employment and wages for 17 occupations.<br>![Workforce](docs/screenshots/workforce.png) |
| **Geographic atlas**: state-level only.<br>![Geographic atlas](docs/screenshots/atlas.png) | **Knowledge graph**: every relationship carries its source.<br>![Knowledge graph](docs/screenshots/graph.png) |

Screenshots are of the running application with the committed data (`ATLAS_E2E_CHROMIUM=… node scripts/capture-screenshots.mjs`); more in `docs/screenshots/` and on the project page (`docs/index.html`).

## What is in it

| Area | Modules |
|---|---|
| Explore | National overview (KPIs with full provenance), technology ecosystem, state-level geographic atlas, knowledge graph, cross-sector dependencies with all 15 other sectors |
| Industry | NAICS taxonomy (334, 513, 518, 519, 5415 families), eight segments (hardware, semiconductors, cloud computing, software engineering, digital infrastructure, databases, AI infrastructure, enterprise architecture), a technology catalog of 64 components, generic facility types, organisations |
| Intelligence | Category-level supply chain from raw materials to services, critical inputs, statistics explorer, technology economics, workforce intelligence (17 occupations with BLS OEWS employment and wages) |
| Architecture | Interactive service blueprints (eight fictional reference architectures with step-through request flows) and a 36-class cloud ontology (OWL/Turtle export) |
| Security and resilience | Threat categories, 48 defensive controls by NIST CSF 2.0 function, reliability engineering, physical security, incident case studies, 29 regulations with legal status and verification date, emergency preparedness, resilience, a private maturity self-assessment |
| Research and simulation | Six seeded simulations of fictional systems (cascading failure, patch backlog, supply disruption, component inventory, network redundancy, recovery queue) with sensitivity analysis of defensive levers; OpenAlex research index; emerging technologies |
| Learn | 16 courses with quizzes and progress tracking, reports and shareable collections, a cited assistant that works without an API key |
| Data and integration | Source registry, datasets, review queue, roles, audit log; versioned data contracts and verified integrations |

Real data loaded today, all retrieved on 2026-12-20 and committed as dated snapshots: Census County Business Patterns (2017, 2022, 2023; national and state), BLS Current Employment Statistics and Producer Price Indexes, BLS Occupational Employment and Wage Statistics, and OpenAlex publications. What is **not** loaded (value added, trade, digital-economy accounts, data-center statistics) is listed in [IMPLEMENTATION_PLAN.md](IMPLEMENTATION_PLAN.md) and shown in the app as "not available" rather than estimated.

## Data contracts and integrations

`contracts/` holds versioned JSON Schemas and `services/contracts` builds and validates the documents:

- **Platform contracts** for the unified 16-sector Critical Infrastructure Intelligence platform: `sector-manifest`, `observations` and `knowledge-graph`, in one envelope that names the sector by CISA slug and number.
- **IT contracts**: `cloud-ontology` (JSON and OWL Turtle) and `service-networks`.
- **Counterpart adapters**, each checked against that repository's own code ([contracts/VERIFICATION.md](contracts/VERIFICATION.md)): Autonomous-Cyber-Defense (`ci-intelligence-indicators` 0.1, read by its own validator), AEGIS-T2A (framework catalog, accepted by `npm run catalog:validate`) and Network-Dynamics-Engine (upload bodies, accepted by its upload endpoint). Cloud-Ontologies could not be verified: that repository contains only a README.

```bash
curl localhost:8000/api/v1/contracts                  # list, with verification status
uv run atlas contracts export                         # write every contract to contracts/examples/
```

## Quick start

Requirements: [uv](https://docs.astral.sh/uv/) (it installs Python for you), Node 22 and pnpm.

```bash
pnpm setup        # uv sync, pnpm install, create the database, load seeds and data snapshots
pnpm dev:api      # terminal 1 - API on http://127.0.0.1:8000  (docs at /api/docs)
pnpm dev:web      # terminal 2 - web app on http://localhost:3000
```

No configuration is needed: the default database is a SQLite file at `data/atlas.db` and all data comes from snapshots committed under `data/seeds/`. To use PostgreSQL or an AI model for the assistant, copy `.env.example` to `.env`. To get an administrator account, set `ATLAS_BOOTSTRAP_ADMIN_EMAIL` before registering with that address, or run `uv run atlas set-role <email> administrator`.

## Tests

```bash
pnpm test:api     # pytest: rules, parsers, API, contracts, auth, privacy isolation
pnpm test:web     # Vitest unit tests
pnpm test:e2e     # Playwright: every route, key flows, axe accessibility (light and dark), mobile
pnpm typecheck && uv run ruff check .
```

Current results are recorded in [IMPLEMENTATION_PLAN.md](IMPLEMENTATION_PLAN.md).

## Repository layout

```
apps/api            FastAPI application, CLI (`atlas`), seed loader
apps/web            Next.js application (App Router)
packages/sector-core   settings, models, publication workflow, disclosure rules, sector registry, module list
packages/ui, types, visualizations   shared React primitives, TypeScript contracts, chart/map/graph components
services/ingestion  source adapters (cbp, bls, oews, openalex)   services/analytics   observation queries, assessment scoring
services/knowledge-graph  graph builder                         services/simulation  simulation models
services/research   search index and assistant                  services/contracts   data contracts and counterpart adapters
contracts           JSON Schemas, registry, examples, counterpart verification record
data/seeds          registry, content (YAML) and dated data snapshots      data/synthetic  fictional examples
database/migrations Alembic migrations     tests/api, tests/e2e  automated tests     infrastructure  Dockerfiles
```

## Documentation

[ARCHITECTURE.md](ARCHITECTURE.md) · [IMPLEMENTATION_PLAN.md](IMPLEMENTATION_PLAN.md) (status of everything, including what is unfinished) · [METHODOLOGY.md](METHODOLOGY.md) · [DATA_SOURCES.md](DATA_SOURCES.md) · [DATA_DICTIONARY.md](DATA_DICTIONARY.md) · [contracts/README.md](contracts/README.md) · [DISCLOSURE_POLICY.md](DISCLOSURE_POLICY.md) · [SECURITY.md](SECURITY.md) · [PRIVACY.md](PRIVACY.md) · [CONTRIBUTING.md](CONTRIBUTING.md) · [CHANGELOG.md](CHANGELOG.md) · [docs/DESIGN_SYSTEM.md](docs/DESIGN_SYSTEM.md)

## Important notices

Educational and research use. Not legal, security or compliance advice. Statistics are dated observations from the cited sources with the limitations stated beside them; verify against the source before relying on a figure. Service blueprints and simulations describe fictional systems. The maturity self-assessment is an educational tool, not a NIST certification or a regulatory determination.
