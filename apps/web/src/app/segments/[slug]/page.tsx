import Link from "next/link";
import { Badge, Card } from "@atlas/ui";
import { ContentDetailPage, detailMetadata, getList } from "@/components/content";
import { SegmentStats } from "@/components/SegmentStats";

type P = { params: Promise<{ slug: string }> };
export async function generateMetadata({ params }: P) { return detailMetadata("segments", (await params).slug); }
const ORDER = ["what_it_is", "why_it_matters", "major_components", "value_chain", "key_uses", "trends", "resilience"];

export default async function Segment({ params }: P) {
  const { slug } = await params;
  return <ContentDetailPage table="segments" slug={slug} moduleHref={`/segments/${slug}`} order={ORDER}
    before={(d) => <SegmentStats codes={d.naics ?? []} />}
    after={(d) => <SegmentComponents slug={d.slug} />} />;
}

/** Catalog components whose `domain` is this segment. */
async function SegmentComponents({ slug }: { slug: string }) {
  const list = await getList("it_components", `?domain=${encodeURIComponent(slug)}`).catch(() => null);
  if (!list?.items.length) return null;
  return (
    <Card>
      <div className="mb-2 flex flex-wrap items-baseline justify-between gap-2">
        <h2 className="text-base font-semibold">Components in the Technology Catalog</h2>
        <Link className="link text-sm" href={`/catalog?domain=${encodeURIComponent(slug)}`}>Open in the catalog</Link>
      </div>
      <ul className="flex flex-wrap gap-1.5">
        {list.items.map((c) => <li key={c.slug}><Link href={c.route} className="rounded-full border border-line px-2.5 py-0.5 text-sm hover:border-accent">{c.name}</Link></li>)}
      </ul>
      <p className="mt-2 text-xs text-muted"><Badge>{list.items.length}</Badge> educational profiles, not product endorsements.</p>
    </Card>
  );
}
