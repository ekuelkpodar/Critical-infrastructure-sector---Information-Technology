import Link from "next/link";
import type { Metadata } from "next";
import { Download, FileJson } from "lucide-react";
import type { ContractList, DataContract } from "@atlas/types";
import { Badge, Callout, Card, CardTitle, buttonClass } from "@atlas/ui";
import { PageHeader, crumbsFor } from "@/components/PageHeader";
import { api } from "@/lib/api";
import { verificationState } from "@/lib/contracts";

export const metadata: Metadata = { title: "Integrations and Contracts", description: "Versioned data contracts that let the unified critical infrastructure platform and other systems use the Atlas's published data, with schemas, downloads and recorded verification status." };

const VERIFICATION_FIELDS: [string, string][] = [["checked_on", "Checked"], ["date", "Checked"], ["repository", "Repository"], ["commit", "Commit"], ["counterpart_version", "Counterpart version"], ["method", "Method"], ["notes", "Notes"]];

function ContractCard({ c }: { c: DataContract }) {
  const state = verificationState(c.verification);
  const schemaHref = c.schema ? `/api/v1/contracts/schemas/${c.schema}` : null;
  return (
    <li className="flex flex-col rounded-lg border border-line bg-surface p-4">
      <div className="flex flex-wrap items-start justify-between gap-2">
        <div className="min-w-0">
          <h3 className="font-semibold">{c.title}</h3>
          <p className="font-mono text-xs text-muted">{c.id} · v{c.version}</p>
        </div>
        <div className="flex flex-wrap gap-1.5">
          {c.counterpart ? <Badge>For {c.counterpart}</Badge> : <Badge tone="accent">Platform contract</Badge>}
          {c.enveloped && <Badge>Enveloped</Badge>}
        </div>
      </div>
      <p className="mt-2 text-sm text-muted">{c.description}</p>
      {c.counterpart && (
        <div className="mt-3 rounded-md bg-surface-2 p-2.5 text-sm">
          <p className="flex flex-wrap items-center gap-2"><span className="font-medium">Compatibility:</span>
            {state === "passed" ? <Badge tone="positive">Verified against the counterpart</Badge> : state === "failed" ? <Badge tone="caution">Verification failed - not claimed</Badge> : <Badge tone="caution">Not verified - not claimed</Badge>}
          </p>
          {c.verification && (
            <dl className="mt-1.5 grid grid-cols-[auto_1fr] gap-x-3 gap-y-0.5 text-xs">
              {VERIFICATION_FIELDS.filter(([k]) => c.verification![k] != null && c.verification![k] !== "").map(([k, l]) => (
                <div key={k} className="contents"><dt className="text-muted">{l}</dt><dd className="min-w-0 break-words">{String(c.verification![k])}</dd></div>
              ))}
            </dl>
          )}
        </div>
      )}
      <div className="mt-auto flex flex-wrap gap-1.5 pt-3">
        <a className={buttonClass("primary", "sm")} href={`${c.path}?download=1`} download={`${c.id}.json`}><Download size={14} aria-hidden />Download JSON</a>
        <a className={buttonClass("secondary", "sm")} href={c.path} target="_blank" rel="noreferrer noopener"><FileJson size={14} aria-hidden />View</a>
        {schemaHref && <a className={buttonClass("secondary", "sm")} href={schemaHref} download><FileJson size={14} aria-hidden />Schema</a>}
        {c.id === "cloud-ontology" && <a className={buttonClass("secondary", "sm")} href="/api/v1/contracts/cloud-ontology/turtle" download><Download size={14} aria-hidden />Turtle</a>}
      </div>
    </li>
  );
}

export default async function Page() {
  const d = await api<ContractList>("/contracts");
  const platform = d.contracts.filter((c) => !c.counterpart), adapters = d.contracts.filter((c) => c.counterpart);
  const verified = adapters.filter((c) => verificationState(c.verification) === "passed").length;
  return (
    <div className="space-y-6">
      <PageHeader title="Integrations and Contracts" crumbs={crumbsFor("/integrations")}
        badges={<><Badge>{d.contracts.length} contracts</Badge><Badge>{d.schemas.length} JSON schemas</Badge><Badge tone={verified ? "positive" : "caution"}>{verified} of {adapters.length} counterpart adapters verified</Badge>{d.verified_on && <Badge>Verification recorded {d.verified_on}</Badge>}</>}
        description="Versioned, machine-readable exports of the Atlas's published data. Platform contracts let the unified 16-sector critical infrastructure platform federate this atlas; adapters reshape the same published data for specific counterpart systems." />
      <Callout title="What compatibility means here">{d.note} A counterpart adapter without a recorded passing check is offered as-is and makes no compatibility claim. Every contract contains only published, public records - the same data as the public pages - and each document is validated against its own schema before it is served.</Callout>

      <section aria-labelledby="platform">
        <h2 id="platform" className="mb-1 text-lg font-semibold">Platform contracts</h2>
        <p className="mb-3 text-sm text-muted">Sector-neutral formats every Applied Insight sector atlas publishes, plus the IT-specific ontology and service-network exports.</p>
        {platform.length ? <ul className="grid gap-3 md:grid-cols-2 xl:grid-cols-3">{platform.map((c) => <ContractCard key={c.id} c={c} />)}</ul> : <p className="text-sm text-muted">No platform contracts are registered.</p>}
      </section>

      <section aria-labelledby="adapters">
        <h2 id="adapters" className="mb-1 text-lg font-semibold">Counterpart adapters</h2>
        <p className="mb-3 text-sm text-muted">Each adapter is pinned to the counterpart format it targets. Compatibility is claimed only where verification passed.</p>
        {adapters.length ? <ul className="grid gap-3 md:grid-cols-2 xl:grid-cols-3">{adapters.map((c) => <ContractCard key={c.id} c={c} />)}</ul> : <p className="text-sm text-muted">No counterpart adapters are registered.</p>}
      </section>

      <Card>
        <CardTitle sub="JSON Schema documents for every contract format">Schemas</CardTitle>
        {d.schemas.length ? (
          <ul className="grid gap-1 text-sm sm:grid-cols-2">
            {d.schemas.map((p) => <li key={p}><a className="link inline-flex items-center gap-1 font-mono text-xs" href={`/api/v1/contracts/schemas/${p}`} download><Download size={12} aria-hidden />{p}</a></li>)}
          </ul>
        ) : <p className="text-sm text-muted">No schemas are published.</p>}
        <p className="mt-3 text-sm text-muted">The full API is described at <a className="link" href="/api/docs">/api/docs</a> (OpenAPI). For how the data behind these contracts is sourced and reviewed, see <Link className="link" href="/data">Data and methodology</Link>.</p>
      </Card>
    </div>
  );
}
