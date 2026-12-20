import type { Metadata } from "next";
import { Badge, Callout, Card, CardTitle } from "@atlas/ui";
import { ContentBrowser } from "@/components/ContentBrowser";
import { getList } from "@/components/content";
import { PageHeader, crumbsFor } from "@/components/PageHeader";
import { getObs, sourceLine } from "@/lib/series";
import { WorkforceTable, type WorkforceRow } from "./WorkforceTable";

export const metadata: Metadata = { title: "Workforce Intelligence", description: "The occupations that design, build, run and secure information technology - what each does, core skills and career paths - with official BLS employment and wage estimates where loaded." };

export default async function Page() {
  const [list, oews] = await Promise.all([getList("workforce_roles"), getObs("dataset=bls-oews-it-occupations&region=US&limit=2000").catch(() => null)]);
  const rows = oews?.rows ?? [];
  const period = rows.map((r) => r.period).sort().at(-1) ?? null;
  // Latest period only, one program: never mixed across years or datasets.
  const val = (soc: string | null, metric: string) => soc ? rows.find((r) => r.entity_key === `soc:${soc}` && r.metric === metric && r.period === period)?.value ?? null : null;
  const table: WorkforceRow[] = list.items.map((i) => {
    const soc = (i.soc_code as string | null) ?? null;
    return { slug: i.slug, route: i.route, name: i.name, soc_code: soc, employment: val(soc, "occupational-employment"), mean: val(soc, "annual-mean-wage"), median: val(soc, "annual-median-wage") };
  });
  const prov = oews?.provenance["bls-oews-it-occupations"];
  return (
    <div className="space-y-5">
      <PageHeader title="Workforce Intelligence" crumbs={crumbsFor("/workforce")} badges={<><Badge>{list.count} occupations</Badge><Badge tone="accent">SOC 2018</Badge>{period && <Badge>OEWS {period}</Badge>}</>}
        description="The occupations that design, build, run and secure information technology: what each does, the skills and tools involved and how careers progress, with official employment and wage estimates where they are loaded." />
      <Callout title="About the numbers">Employment and wages are national Occupational Employment and Wage Statistics (OEWS) estimates for each SOC occupation across all industries, not only IT companies. A dash means the estimate is not loaded or not published - never zero. Mappings to NICE Framework work roles in the profiles are editorial and approximate.</Callout>
      <Card>
        <CardTitle sub={prov ? `Source: ${sourceLine(prov)}` : "No OEWS estimates are loaded; profiles are still available below."}>Occupations at a glance</CardTitle>
        <WorkforceTable rows={table} period={period} />
      </Card>
      <section aria-label="All occupations"><ContentBrowser items={list.items} noun="occupations" metaKeys={[{ key: "soc_code", label: "SOC", tone: "neutral" }]} /></section>
    </div>
  );
}
