import type { Observation } from "@atlas/types";
import { Card, CardTitle, DefinitionList, StatCard } from "@atlas/ui";
import { BarChart } from "@/components/charts";
import { ContentDetailPage, ExternalLinkRow, detailMetadata } from "@/components/content";
import { sourceLine } from "@/lib/series";

type P = { params: Promise<{ slug: string }> };
export async function generateMetadata({ params }: P) { return detailMetadata("workforce_roles", (await params).slug); }
const METRICS = ["occupational-employment", "annual-median-wage", "annual-mean-wage"];

function Statistics({ stats, soc }: { stats: Observation[]; soc: string | null }) {
  const latest = METRICS.map((m) => stats.filter((o) => o.metric.slug === m).sort((a, b) => a.period.localeCompare(b.period)).at(-1)).filter(Boolean) as Observation[];
  if (!latest.length) return <Card><p className="text-sm text-muted">No OEWS estimates are loaded for SOC {soc ?? "—"}. This is missing data, not zero.</p></Card>;
  const median = latest.find((o) => o.metric.slug === "annual-median-wage"), mean = latest.find((o) => o.metric.slug === "annual-mean-wage");
  return (
    <section aria-label="Official statistics" className="space-y-3">
      <div className="grid gap-3 sm:grid-cols-3">{latest.map((o) => <StatCard key={o.id} kpi={{ id: o.metric.slug, label: o.metric.name, group: "", note: null, observation: o }} />)}</div>
      {median && mean && median.period === mean.period && median.value != null && mean.value != null && (
        <Card>
          <CardTitle sub={`National estimates for SOC ${soc}, ${median.period}, all industries`}>Median and mean annual wage</CardTitle>
          <BarChart title={`Annual wage, SOC ${soc}, ${median.period}`} unit="USD" horizontal labels height={140} categories={["Median", "Mean"]}
            series={[{ name: "Annual wage", data: [median.value, mean.value] }]} source={sourceLine(median)} />
        </Card>
      )}
    </section>
  );
}

export default async function Page({ params }: P) {
  const { slug } = await params;
  return <ContentDetailPage table="workforce_roles" slug={slug} moduleHref="/workforce"
    order={["what_they_do", "core_skills", "typical_tools", "education_paths", "career_progression", "related_frameworks"]}
    before={(d) => <Statistics stats={d.statistics ?? []} soc={d.soc_code ?? null} />}
    aside={(d) => (
      <Card>
        <h2 className="mb-2 text-base font-semibold">Classification</h2>
        <DefinitionList items={[
          ["SOC 2018 code", d.soc_code ? <span key="c" className="font-mono">{d.soc_code}</span> : "—"],
          ["SOC title", d.soc_title ?? "—"],
          ["Category", d.category],
        ]} />
        {d.soc_code && <p className="mt-3"><ExternalLinkRow href={`https://www.bls.gov/oes/current/oes${String(d.soc_code).replace("-", "")}.htm`}>BLS OEWS profile</ExternalLinkRow></p>}
      </Card>
    )} />;
}
