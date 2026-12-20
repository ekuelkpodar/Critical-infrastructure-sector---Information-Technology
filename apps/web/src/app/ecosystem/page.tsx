import Link from "next/link";
import type { Metadata } from "next";
import { Badge, Callout, Card, CardTitle, SourceList } from "@atlas/ui";
import { SunburstChart } from "@/components/charts";
import { LinkCard } from "@/components/content";
import { PageHeader, crumbsFor } from "@/components/PageHeader";
import { api } from "@/lib/api";
import { sourceLine } from "@/lib/series";

export const metadata: Metadata = { title: "Technology Ecosystem", description: "The structure of the Information Technology Sector: the core NAICS industries plus the wider ecosystem of distributors, service providers, open-source communities and users classified elsewhere." };

export default async function Ecosystem() {
  const d = await api<any>("/industries");
  const by = (parent: string | null) => d.industries.filter((i: any) => i.parent === parent);
  // Roots are the top-level IT codes in the taxonomy (3-digit subsectors, plus 5415 which sits under professional services).
  const roots = by(null);
  const tree = roots.map((g: any, n: number) => ({
    name: `${g.code} ${short(g.title)}`, slot: n, value: g.establishments ?? undefined,
    children: by(g.code).map((c: any) => ({ name: `${c.code} ${short(c.title)}`, value: c.establishments ?? undefined })).filter((c: any) => c.value),
  })).filter((g: any) => g.value || g.children.length);
  // A parent's value must equal the sum of its drawn children, or ECharts leaves a gap; let children define it when present.
  for (const g of tree) if (g.children.length) delete (g as any).value;
  return (
    <div className="space-y-6">
      <PageHeader title="Technology Ecosystem" crumbs={crumbsFor("/ecosystem")} badges={<><Badge tone="accent">{d.classification_system ?? "NAICS"}</Badge><Badge>{d.industries.length} industry categories</Badge><Badge>{d.ecosystem.length} wider ecosystem categories</Badge></>}
        description="A handful of NAICS industries - hardware and semiconductor manufacturing, software publishing, computing infrastructure and hosting, information services and computer systems design - form the statistical core of the IT Sector. The wider ecosystem also includes distributors, managed service providers, open-source communities and users that official statistics classify under other codes." />
      <Callout title="These codes are not the whole sector">{d.note}</Callout>
      <div className="grid gap-5 xl:grid-cols-[minmax(0,1fr)_minmax(0,1fr)]">
        <Card>
          <CardTitle sub={`Inner ring: industry groups. Outer ring: industries with published counts. Sized by establishments, ${d.establishments_period}. Select a segment to zoom.`}>Core IT industries by industry group</CardTitle>
          <SunburstChart title={`Core IT industries by establishments, ${d.establishments_period}`} unit="establishments" height={430} data={tree} source={sourceLine(d.establishments_provenance)} />
          <p className="mt-2 text-xs text-muted">Only categories with a published national count are drawn; some detailed industries are not in the loaded extract.</p>
        </Card>
        <Card>
          <CardTitle sub={`${roots.length} top-level categories in the taxonomy`} action={<Link className="link text-sm" href="/industries">Full taxonomy</Link>}>Core industries</CardTitle>
          <ul className="divide-y divide-line">
            {roots.map((g: any) => (
              <li key={g.code} className="py-2.5">
                <Link href={`/industries/${g.code}`} className="group flex items-baseline gap-3">
                  <span className="num w-12 shrink-0 font-mono text-sm text-muted">{g.code}</span>
                  <span className="min-w-0 flex-1"><span className="font-medium group-hover:text-accent">{g.title}</span><span className="line-clamp-2 block text-sm text-muted">{g.description}</span></span>
                  <span className="num shrink-0 text-sm text-muted">{g.establishments != null ? g.establishments.toLocaleString() : "—"}</span>
                </Link>
              </li>
            ))}
          </ul>
        </Card>
      </div>
      <section aria-labelledby="wider">
        <h2 id="wider" className="text-lg font-semibold">The wider technology ecosystem</h2>
        <p className="mb-3 mt-1 max-w-[80ch] text-sm text-muted">Categories that build on, distribute, operate or depend on IT but are counted under other NAICS codes. Each profile lists the codes it is cross-referenced to.</p>
        <ul className="grid gap-3 sm:grid-cols-2 xl:grid-cols-3">
          {d.ecosystem.map((e: any) => (
            <li key={e.slug}><LinkCard href={e.route} title={e.name} meta={e.crosswalk.slice(0, 4).map((c: any) => <Badge key={c.code} title={c.title}>NAICS {c.code}</Badge>)}>{e.summary}</LinkCard></li>
          ))}
        </ul>
      </section>
      <Card><SourceList sources={d.sources} /></Card>
    </div>
  );
}
const short = (t: string) => t.replace(/ Manufacturing$/, "").replace(/, and /g, " and ").replace(/^(.{34}).+$/, "$1…");
