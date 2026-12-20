# Implementation plan and status

Source of truth for what is **done and tested**, **done but not fully tested**, **pending** and **blocked**. Last updated 2026-12-20.

Legend: ✅ implemented and covered by automated tests · 🟡 implemented, checked by hand or only partly tested · ⬜ not implemented · ⛔ blocked on something external.

## Scope and starting point

The brief named a specification file, `Information-Technology-Atlas-Claude-Code.md`. **That file was not found**: it is not in this repository, in any of the five reference repositories, or in the connected Google Drive (searched 2026-12-20). The implementation therefore follows the user's request message and uses the Chemical Intelligence Atlas (`ekuelkpodar/Critical-infrastructure-sector---Chemical` @ `0e6da46a`) as the architectural, visual and functional blueprint. If the specification turns up, compare it against this plan; requirements it contains that are not listed here have not been implemented.

## Verification performed (2026-12-20)

| Check | Result |
|---|---|
| `uv run pytest` (SQLite) | 103 passed |
| `pnpm test:web` (Vitest) | 18 passed |
| `pnpm test:e2e` (Playwright, Chromium 1243 via `ATLAS_E2E_CHROMIUM`) | 98 passed: every module and detail route renders; flows (overview provenance, service-flow stepping kept in the URL, search, contract downloads, atlas URL state, assessment, auth); axe WCAG 2.2 AA on 10 pages in light and dark; mobile overflow and navigation drawer |
| `pnpm typecheck`, `uv run ruff check .` | clean |
| `atlas seed` | 0 warnings, 0 dangling references; knowledge graph 607 nodes, 3,973 edges |
| Counterpart verification (`contracts/VERIFICATION.md`) | ACIP, AEGIS-T2A and Network-Dynamics-Engine: **passed** against their own code at the recorded commits. Cloud-Ontologies: **not verified** (repository contains only a README) |
| Live source checks | CBP bulk files, BLS API v1 (CES, PPI, OEWS) and OpenAlex fetched on 2026-12-20 and committed as snapshots |
| Manual review | Screenshots of 16 pages (`docs/screenshots/`) inspected |

Not verified for this fork: the PostgreSQL test run, GitHub Actions CI, Docker images, Firefox and Safari, assistive-technology testing, the generative assistant path (no API key). The Chemical upstream verified PostgreSQL, CI and the accessibility scans on its own code; the schema and workflow code are unchanged in kind but have not been re-run here.

Known warning: during the end-to-end admin flow (signed in as administrator) the Next.js development server logs a React hydration mismatch on `/admin`. The page is unchanged from the upstream Chemical Atlas and renders correctly; the mismatch does not appear on a direct visit. Not yet diagnosed.

## Sector identity and platform compatibility

| Item | Status |
|---|---|
| Sector `information-technology`, number 13 of 16 (alphabetical CISA order, `SECTOR_NUMBERS`), SRMA CISA | ✅ |
| Module list as data (`sector_core/modules.py`), mirrored by `nav.ts`; every route has a page | ✅ (pytest and Vitest) |
| Platform contracts for the unified 16-sector platform: `sector-manifest`, `observations`, `knowledge-graph` in a shared envelope (JSON Schema 2020-12, semver) | ✅ |
| Unified platform itself (aggregating several sector atlases) | ⬜ outside this repository; the contracts are its proposed interface |

## Modules

| Area | Item | Status |
|---|---|---|
| Explore | National overview: 15 KPIs (CBP, CES, PPI, OEWS) with full provenance; 5 indicators listed as not available with reasons; CBP 2017 → 2023 comparison within one program | ✅ |
| | Technology ecosystem (14 categories with NAICS 2022 crosswalks) | ✅ |
| | Geographic atlas (state-level CBP layers) | ✅ |
| | Knowledge graph with guided paths (sand to cloud, software supply chain, learning from outages, how the internet holds together) | ✅ |
| | Cross-sector dependencies with all 15 other sectors (category level, evidence status) | ✅ |
| Industry | NAICS taxonomy (31 codes in the 334, 513, 518, 519, 5415 families) with statistics | ✅ |
| | Eight segments: hardware, semiconductors, cloud computing, software engineering, digital infrastructure, databases, AI infrastructure, enterprise architecture | ✅ |
| | Technology catalog (64 components), emerging technologies (16), facility types (12, generic), organisations (22) | ✅ |
| Intelligence | Supply chain (28 categories, 40 links, 6 strategies), critical inputs (12), statistics explorer, technology economics | ✅ |
| | Workforce intelligence: 17 SOC occupations with OEWS employment, mean and median wage, NICE work-role mapping (editorial) | ✅ |
| Architecture | Service blueprints: 8 fictional architectures, tiered SVG, flow stepping in the URL, accessible connection table | ✅ |
| | Cloud ontology: 36 classes, hierarchy browser, JSON and OWL Turtle export (parsed by rdflib in verification) | ✅ |
| Security and resilience | 16 threat categories, 48 controls by CSF 2.0 function, 14 reliability practices with concept diagrams, 18 guidance topics (resilience, emergency, physical security), 14 incident case studies with lessons and evidence status | ✅ |
| | 29 regulations and standards with legal status and verification date | ✅ (statuses verified 2026-12-20; some dates are from secondary sources and say so) |
| | Private maturity self-assessment (13 IT domains, 52 practices) | ✅ |
| Research and simulation | Six seeded models of fictional systems (cascading failure and patch backlog new; supply disruption, inventory, network redundancy and recovery queue relabelled for IT), sensitivity on defensive levers | ✅ |
| | Research index (116 OpenAlex works) | ✅; 🟡 relevance is query-based |
| Learn | 16 courses, 53 lessons, 75 quiz questions; reports and collections; assistant (retrieval mode, IT screening rules) | ✅; 🟡 generative assistant never exercised |
| Data and integration | Data registry, review queue, roles, audit log; `/integrations` page with working downloads | ✅ |

## Data

| Dataset | Status |
|---|---|
| Census CBP 2017, 2022, 2023, national and state, 13 IT industries (`census-cbp-it`, 6,084 observations) | ✅ All three files publish information industries on the **NAICS 2017** basis (511210 and 519130 present; 513210 and 519290 absent), so observations are labelled NAICS 2017 |
| BLS CES employment and PPI for IT industries (`bls-it-series`, 1,189) | ✅ |
| BLS OEWS national estimates for 17 occupations (`bls-oews-it-occupations`, 51) — new adapter | ✅ |
| OpenAlex IT research (116 works) | ✅ |
| Value added / revenue (Economic Census, AIES) | ⛔ Census Data API key required; shown as not available |
| IT trade (Census international trade) | ⛔ key required; no adapter for this fork |
| BEA digital economy satellite account | ⛔ BEA API key required |
| Data-center counts, capacity, energy | ⬜ no consistent public national series loaded; not estimated |
| CBP years other than 2017, 2022, 2023; CES/OEWS by state | ⬜ |

## Data contracts and integrations

| Item | Status |
|---|---|
| JSON Schemas (`contracts/schemas`), registry, README, examples, `/api/v1/contracts*`, `atlas contracts export`, validation before serving | ✅ |
| ACIP (`Autonomous-Cyber-Defense` @ `21fe5d59`): `ci-intelligence-indicators` 0.1 document read by ACIP's own `integrations.read` — 49/49 records accepted, wrong tenant refused | ✅ verified. ACIP calls its contract *proposed, unconfirmed*; only count units are exported |
| AEGIS-T2A (@ `65491f9a`): `it-atlas-controls-1` framework (54 controls) passes AEGIS's schema and `npm run catalog:validate` | ✅ verified |
| Network-Dynamics-Engine (@ `1588dfdc`): 8 upload bodies parsed by `parse_edgelist` and accepted by `POST /api/networks/upload`; node and edge counts match | ✅ verified |
| Cloud-Ontologies (@ `28b722fa`) | ⛔ upstream contains only a README; nothing to verify. The cloud-ontology contract is a proposal |
| ACIP `cloud-ontology-resources` and `network-dynamics-measures` contracts | ⬜ deliberately not produced (tenant resource inventory; a contract between two other systems) |
| Automated re-verification in CI | ⬜ `scripts/verify_contracts.py` needs local clones and their environments; run by hand |

## Known limitations

- Content is original educational text checked against public sources by the authoring process, **not** reviewed by subject-matter experts or counsel. Regulatory statuses will go stale; each page shows its verification date.
- Ontology IRIs use the placeholder namespace `https://applied-insight.example/ontology/cloud#`; they do not resolve.
- The `/atlas/region/{code}` history now carries entity keys, but the per-state history charts removed during the frontend conversion have not been restored.
- Unused tables inherited from the upstream schema: `organization_categories`, `reports`, `bookmarks`.
- The snapshots are dated 2026-12-20; nothing refreshes them automatically. BLS keyless quotas are small.

## Next steps, in priority order

1. Locate the original specification file and reconcile it with this plan.
2. Run the suite on PostgreSQL and in GitHub Actions; run `docker compose up --build`.
3. Census and BEA API keys: value added, trade and digital-economy data.
4. Subject-matter and legal review of security and regulatory content.
5. Agree the proposed contracts with the counterpart owners (ACIP marks its side as unconfirmed; Cloud-Ontologies is empty) and add contract re-verification to CI.
6. Diagnose the `/admin` hydration warning; restore per-state history charts.
