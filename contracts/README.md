# Data contracts

Versioned, schema-validated documents that let the IT Intelligence Atlas exchange data with the future unified
16-sector Critical Infrastructure Intelligence platform and with three existing repositories. Everything exported
is **published, public data** (`public_filter`): no private assessments, no facility-level data, nothing finer than a state.

| Contract | Version | Shape | Endpoint |
|---|---|---|---|
| `sector-manifest` | 1.0.0 | ci-platform envelope + `sector-manifest.v1` | `/api/v1/contracts/sector-manifest` |
| `observations` | 1.0.0 | envelope + `observation.v1` (`?dataset=`, `?region=`) | `/api/v1/contracts/observations` |
| `knowledge-graph` | 1.0.0 | envelope + `graph.v1` (node / edge records) | `/api/v1/contracts/knowledge-graph` |
| `cloud-ontology` | 1.0.0 | envelope + `cloud-ontology.v1`; OWL Turtle too | `/api/v1/contracts/cloud-ontology`, `…/cloud-ontology/turtle` |
| `service-networks` | 1.0.0 | envelope + `service-network.v1` (integer edge lists of fictional systems) | `/api/v1/contracts/service-networks` |
| `acip-ci-intelligence-indicators` | 0.1 | ACIP's own envelope | `/api/v1/contracts/acip-ci-intelligence-indicators` |
| `aegis-framework-catalog` | 1 | AEGIS-T2A framework catalog file | `/api/v1/contracts/aegis-framework-catalog` |
| `nde-network-upload` | 1.0.0 | list of Network-Dynamics-Engine upload bodies | `/api/v1/contracts/nde-network-upload` |

`GET /api/v1/contracts` lists them with their verification status. Every response is validated against its schema
before it is returned. `uv run atlas contracts export` writes all of them to `contracts/examples/`.

## The ci-platform envelope (for all 16 sectors)

`schemas/ci-platform/envelope.v1.schema.json`: `contract`, `contract_version` (semver), `producer`
{system, version, commit}, `sector` {slug, number, name} where `slug` is one of the 16 CISA sector slugs and `number`
is its position in alphabetical CISA order (Chemical = 1, Information Technology = 13), `generated_at` (time-zone aware),
`data_label` (`public` | `synthetic`) and `records`. Sector atlases join on shared keys: `sector:<slug>`,
`naics:<code>`, `soc:<code>`, `regulation:<slug>`, US state FIPS codes.

Rules a consumer can rely on: each observation keeps its own period, source, dataset and dataset version; programmes
and vintages are never merged; a missing value is `null` with a `suppression_status`, never 0.

## Versioning

Semantic versions. Additive, optional fields bump the minor version. Anything else bumps the major version and adds a
new `…v2.schema.json` beside the old one, which is kept. Counterpart adapters carry the counterpart's own version
string (ACIP `0.1`, AEGIS `schema_version` `1`) and change only when the counterpart's code changes.

## Counterparts

See [VERIFICATION.md](VERIFICATION.md) for exactly what was run against which commit. Summary:

- **Autonomous-Cyber-Defense (ACIP)**: national IT-industry counts in its `ci-intelligence-indicators` 0.1 envelope,
  read by ACIP's own `packages.aigov.integrations.read`. ACIP describes that contract as *proposed and unconfirmed*;
  this Atlas is the first producer of it. Only `count` units are exported (establishments, employees), because ACIP's
  unit vocabulary has no currency or index unit.
- **AEGIS-T2A**: the Cyber Defense Center control library as a framework catalog file (`it-atlas-controls-1.json`),
  grouped under the six NIST CSF 2.0 functions. The grouping is editorial, not an official NIST mapping.
- **Network-Dynamics-Engine**: each fictional service blueprint as an upload body (`source target` lines with node
  numbers 0..N-1, so the engine keeps the numbering and `service-networks` gives the node names).
- **Cloud-Ontologies**: the repository is empty (README only), so nothing could be verified. The `cloud-ontology`
  contract is offered as a proposal; its IRIs live under `https://applied-insight.example/ontology/cloud#`, a
  placeholder namespace that does not resolve.
