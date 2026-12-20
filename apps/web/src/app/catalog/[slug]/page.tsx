import Link from "next/link";
import { Card, DefinitionList } from "@atlas/ui";
import { ContentDetailPage, detailMetadata, getDetail } from "@/components/content";

type P = { params: Promise<{ slug: string }> };
export async function generateMetadata({ params }: P) { return detailMetadata("it_components", (await params).slug); }
const ORDER = ["what_it_is", "how_it_works", "where_it_is_used", "dependencies", "resilience_considerations", "security_considerations", "standards"];

export default async function Page({ params }: P) {
  const { slug } = await params;
  const probe = await getDetail("it_components", slug);
  const seg = probe?.domain ? await getDetail("segments", String(probe.domain)).catch(() => null) : null;
  return <ContentDetailPage table="it_components" slug={slug} moduleHref="/catalog" order={ORDER}
    aside={(d) => (
      <Card>
        <h2 className="mb-2 text-base font-semibold">At a glance</h2>
        <DefinitionList items={[
          ["Segment", d.domain ? <Link key="s" className="link" href={`/segments/${d.domain}`}>{seg?.name ?? String(d.domain).replace(/-/g, " ")}</Link> : null],
          ["Category", d.category],
          ["Related NAICS industries", (d.details.industries ?? []).length ? <span key="n" className="flex flex-wrap gap-1">{(d.details.industries as string[]).map((c) => <Link key={c} href={`/industries/${c}`} className="rounded-full border border-line px-2 py-0.5 font-mono text-xs hover:border-accent">{c}</Link>)}</span> : null],
        ]} />
        {d.domain && <p className="mt-3 text-sm"><Link className="link" href={`/catalog?domain=${d.domain}`}>More components in this segment</Link></p>}
        <p className="mt-2 text-xs text-muted">Industry codes are an editorial association for learning; a code is not a statement about any company.</p>
      </Card>
    )} />;
}
