// Shared data contracts between the API (Pydantic / SQLAlchemy) and the web application.
// Request bodies and paths are generated from OpenAPI into ./openapi.d.ts (`pnpm types:generate`);
// the response shapes below mirror the JSON the API returns.

export type Classification = "public_educational" | "public_statistical" | "synthetic" | "private_organizational" | "restricted" | "rejected";
export type SuppressionStatus = "none" | "suppressed_by_source" | "suppressed_by_platform" | "not_available";

export interface SourceRef { slug: string; name: string; publisher: string | null; url: string | null; license?: string | null }

export interface MetricInfo { slug: string; name: string; definition: string; unit: string; domain: string; methodology: string | null; limitations: string | null }

export interface Provenance {
  metric: MetricInfo;
  source: SourceRef;
  dataset: { slug: string; name: string; methodology: string | null; limitations: string | null; coverage: string | null; update_frequency: string | null };
  version: { id: number; label: string; retrieved_at: string; last_verified: string | null };
}

/** One statistical observation with complete provenance. `value: null` means missing, never zero. */
export interface Observation extends Provenance {
  id: number;
  value: number | null;
  unit: string;
  period: string;
  period_type: "year" | "month" | "interval" | "cycle";
  entity: { type: string; key: string; label: string | null };
  region: { code: string; name: string; level: "nation" | "region" | "state" | null };
  suppression_status: SuppressionStatus;
  quality_flag: string | null;
  coverage: string | null;
  note: string | null;
  verification_status: string;
}

export interface ObservationRow {
  metric: string; entity_key: string; entity_label: string | null; region: string; region_name: string; period: string;
  value: number | null; unit: string; suppression_status: SuppressionStatus; quality_flag: string | null; dataset: string; version: string;
}

export interface Kpi { id: string; label: string; group: string; note: string | null; observation: Observation }

export interface ContentListItem {
  slug: string; name: string; category: string | null; summary: string | null; route: string; classification: Classification; last_verified: string | null;
  [extra: string]: unknown;
}
export interface ContentList { type: string; label: string; count: number; categories: { name: string; count: number }[]; items: ContentListItem[] }

export interface RelatedEntity { key: string; label: string; type: string; route: string | null; rel: string; direction: "in" | "out"; confidence: string }

export interface ContentDetail extends ContentListItem {
  key: string; type: string; type_label: string;
  details: Record<string, string | string[] | unknown>;
  sources: SourceRef[];
  related: RelatedEntity[];
}

export interface GraphNode { key: string; type: string; label: string; route: string | null; classification: Classification }
export interface GraphEdge { id: number; source: string; target: string; rel: string; confidence: string; verification_status: string }
export interface GraphPayload {
  nodes: GraphNode[]; edges: GraphEdge[]; truncated: boolean; highlight: string[];
  meta: { types: Record<string, number>; rels: Record<string, number>; total_nodes: number; total_edges: number; guided_paths: { slug: string; title: string; description: string }[] };
  path: { slug: string; title: string; description: string; keys: string[] } | null;
}

export interface AtlasRow { code: string; abbrev: string; name: string; value: number | null; suppression_status: SuppressionStatus; quality_flag: string | null; detail: string | null }

export interface SimulationParam { name: string; title: string; type: "integer" | "number"; default: number; min: number; max: number; step: number; lever: boolean }
export interface Band { mean: number[]; p5?: number[]; p50?: number[]; p95?: number[] }
export interface SimulationResult {
  model: string; seed: number; params: Record<string, number>; synthetic: true; notice: string;
  time: number[]; time_label?: string; series: Record<string, Band>; summary: Record<string, unknown>;
  headline: { label: string; value: number | null; unit: string }; units: string;
  network?: { nodes: { id: string; label: string; layer: number }[]; edges: { source: string; target: string; added: boolean }[] };
}

// ----------------------------------------------------------------------------- Information Technology content shapes

/** Fictional reference architecture stored on a service blueprint (`/content/service_blueprints/{slug}`). */
export interface ServiceDiagramNode { id: string; label: string; tier: string }
export interface ServiceDiagramEdge { from: string; to: string; label?: string | null }
export interface ServiceDiagramFlow { name: string; description?: string | null; steps: string[] }
export interface ServiceDiagram { nodes: ServiceDiagramNode[]; edges: ServiceDiagramEdge[]; flows: ServiceDiagramFlow[] }
export interface ServiceBlueprintDetail extends ContentDetail { diagram: ServiceDiagram }

/** Ontology class detail: the record plus its parent and direct children (all published). */
export interface OntologyRef { slug: string; name: string; iri: string | null }
export interface OntologyClassDetail extends Omit<ContentDetail, "parent"> {
  iri: string | null; ontology: string | null; parent: OntologyRef | null; children: OntologyRef[];
}

/** Occupation detail with BLS OEWS observations for its SOC code (national). */
export interface WorkforceRoleDetail extends ContentDetail { soc_code: string | null; soc_title: string | null; statistics?: Observation[] }

/** Sector-level flow on the cross-sector page; `direction` is relative to the IT Sector. */
export interface CrossSectorFlow {
  from: string; to: string; from_label: string; to_label: string; type: string; exchanged: string | null; description: string | null;
  direction: "to_sector" | "from_sector";
}

/** A versioned data contract (`/contracts`). `verification` is null until a check against the counterpart has been recorded. */
export interface ContractVerification { status?: string; checked_on?: string; repository?: string; commit?: string; notes?: string; [k: string]: unknown }
export interface DataContract {
  id: string; version: string; title: string; description: string; enveloped: boolean; schema: string | null; counterpart: string | null; path: string;
  verification: ContractVerification | null;
}
export interface ContractList { contracts: DataContract[]; schemas: string[]; verified_on: string | null; note: string }
