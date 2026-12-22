import Link from "next/link";
import { Callout, Card } from "@atlas/ui";
import { ContentDetailPage, detailMetadata, getList } from "@/components/content";

type P = { params: Promise<{ slug: string }> };
export async function generateMetadata({ params }: P) { return detailMetadata("facility_types", (await params).slug); }
export default async function Page({ params }: P) {
  const { slug } = await params;
  return <ContentDetailPage table="facility_types" slug={slug} moduleHref="/facilities" order={["purpose", "economic_role", "service_categories", "resource_requirements", "workforce_roles", "operational_functions", "environmental_considerations", "reliability_practices", "cybersecurity_requirements", "sustainability_opportunities"]} skip={["regulations"]}
    after={(d) => <RegulationLinks slugs={(d.details.regulations as string[] | undefined) ?? []} />} notice={<Callout title="A generic facility type">This profile is a teaching model. It does not describe any real site, its location, layout, network or security, and any example is fictional.</Callout>} />;
}

/** Regulation slugs listed on a facility type, shown by name; slugs without a published record are left out. */
async function RegulationLinks({ slugs }: { slugs: string[] }) {
  if (!slugs.length) return null;
  const list = await getList("regulatory_documents").catch(() => null);
  const items = slugs.map((s) => list?.items.find((i) => i.slug === s)).filter(Boolean) as { slug: string; name: string; route: string }[];
  if (!items.length) return null;
  return (
    <Card>
      <h2 className="mb-2 text-base font-semibold">Relevant laws, standards and guidance</h2>
      <ul className="flex flex-wrap gap-1.5">{items.map((r) => <li key={r.slug}><Link href={r.route} className="rounded-full border border-line px-2.5 py-0.5 text-sm hover:border-accent">{r.name}</Link></li>)}</ul>
      <p className="mt-2 text-xs text-muted">Which requirements apply depends on the organisation, its customers and its jurisdiction.</p>
    </Card>
  );
}
