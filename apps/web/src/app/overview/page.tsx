import Link from "next/link";
import type { Metadata } from "next";
import type { Kpi, Observation } from "@atlas/types";
import { Badge, Callout, Card, CardTitle, NotAvailableCard, SourceList, StatCard, formatValue } from "@atlas/ui";
import { BarChart, LineChart, TreemapChart } from "@/components/charts";
import { PageHeader, crumbsFor } from "@/components/PageHeader";
import { Tour } from "@/components/Tour";
import { api } from "@/lib/api";
import { getObs, sourceLine, toSeries } from "@/lib/series";

export const metadata: Metadata = { title: "National Overview", description: "Executive dashboard for the U.S. Information Technology Sector: establishments, employment, payroll, producer prices and the IT workforce, each with its source." };

/** KPI groups in the order the API assigns them (see /api/v1/overview). Unknown groups are appended. */
const GROUPS = ["Hardware and semiconductors", "Software and cloud", "IT services", "Employment trends", "Prices", "Workforce"];
/** Short chart labels for the NAICS entities the overview datasets publish. */
const SHORT: Record<string, string> = {
  "naics:334": "Computer and electronic products", "naics:3341": "Computers and peripherals", "naics:3342": "Communications equipment",
  "naics:3344": "Semiconductors and components", "naics:334111": "Electronic computers", "naics:334413": "Semiconductor devices",
  "naics:51": "Information sector", "naics:511210": "Software publishers (2017 basis)", "naics:5132": "Software publishers", "naics:513210": "Software publishers",
  "naics:518": "Computing infrastructure and data processing", "naics:518210": "Computing infrastructure and hosting", "naics:519130": "Internet publishing and web search",
  "naics:5415": "Computer systems design", "naics:541511": "Custom programming", "naics:541512": "Systems design", "naics:541513": "Facilities management", "naics:541519": "Other computer services",
};
const HEADLINE = ["naics:334", "naics:511210", "naics:518210", "naics:519130", "naics:5415"];

export default async function Overview() {
  const [o, estab, ppi, ces, oews] = await Promise.all([
    api<{ sector: any; kpis: Kpi[]; comparison: Observation[]; not_available: { label: string; reason: string }[]; coverage: any; datasets: any[] }>("/overview"),
    getObs("metric=establishments&region=US&dataset=census-cbp-it&limit=500"),
    getObs("metric=producer-price-index&region=US&dataset=bls-it-series&limit=5000"),
    getObs("metric=employment&region=US&dataset=bls-it-series&limit=5000"),
    getObs("metric=occupational-employment&region=US&dataset=bls-oews-it-occupations&limit=500"),
  ]);
  const groups = [...GROUPS, ...Array.from(new Set(o.kpis.map((k) => k.group))).filter((g) => !GROUPS.includes(g))];

  // Same program (CBP), two periods, one metric: employment by headline industry.
  const cmpPeriods = Array.from(new Set(o.comparison.map((c) => c.period))).sort();
  const cmpEntities = HEADLINE.filter((e) => o.comparison.some((c) => c.entity.key === e));
  const estabPeriod = estab.rows.map((r) => r.period).sort().at(-1);
  const estabRows = estab.rows.filter((r) => r.period === estabPeriod && HEADLINE.includes(r.entity_key) && r.value != null);
  const ppiSeries = toSeries(ppi.rows, "entity_key", SHORT, ["naics:334111", "naics:334413", "naics:513210", "naics:518210"]);
  const cesSeries = toSeries(ces.rows, "entity_key", SHORT, ["naics:334", "naics:5132", "naics:518", "naics:5415"]);
  const occ = oews.rows.filter((r) => r.value != null).sort((a, b) => (b.value ?? 0) - (a.value ?? 0));
  const occPeriod = occ[0]?.period;

  return (
    <div className="space-y-6">
      <PageHeader title="National Overview" crumbs={crumbsFor("/overview")}
        description={<>The U.S. Information Technology Sector at a glance. Every figure is a dated observation from a named public source; open <em>Definition and source</em> on any card to see how it was measured and what it does not cover.</>}
        badges={<><Badge tone="accent">Public statistics</Badge><Badge>{o.coverage.observations.toLocaleString()} observations{o.coverage.first_year ? ` · ${o.coverage.first_year}–${o.coverage.last_year}` : ""}</Badge><Badge>{o.coverage.datasets_loaded} of {o.coverage.datasets_registered} registered datasets loaded</Badge></>} />
      <Tour />

      <Card id="tour-sector">
        <div className="grid gap-4 lg:grid-cols-[1fr_auto]">
          <div>
            <h2 className="text-base font-semibold">What is the Information Technology Sector?</h2>
            <p className="mt-1 max-w-[80ch] text-[0.95rem]">{o.sector.description}</p>
            <p className="mt-2 text-sm text-muted">Sector Risk Management Agency: {o.sector.srma}</p>
          </div>
          <dl className="grid grid-cols-3 gap-4 self-start text-center lg:w-96">
            {[[o.coverage.industry_categories, "NAICS categories"], [o.coverage.components_catalogued, "components catalogued"], [o.coverage.occupations_profiled, "occupations profiled"]].map(([v, l]) => (
              <div key={l as string} className="rounded-md bg-surface-2 px-2 py-3"><dd className="num text-xl font-semibold">{formatValue(v as number | null, undefined, { compact: false })}</dd><dt className="text-xs text-muted">{l}</dt></div>
            ))}
          </dl>
        </div>
      </Card>

      {groups.map((g, gi) => {
        const ks = o.kpis.filter((k) => k.group === g);
        if (!ks.length) return null;
        return (
          <section key={g} aria-labelledby={`g-${gi}`} id={gi === 0 ? "tour-kpis" : undefined}>
            <h2 id={`g-${gi}`} className="mb-2 text-lg font-semibold">{g}</h2>
            <div className="grid gap-3 sm:grid-cols-2 xl:grid-cols-4">{ks.map((k) => <StatCard key={k.id} kpi={k} />)}</div>
          </section>
        );
      })}

      <Callout tone="caution" title="Two employment counts, two programs">
        County Business Patterns (annual, mid-March, establishments with paid employees) and Current Employment Statistics (monthly survey estimate) both measure employment in IT industries but differ in scope and method, so their figures do not match. The Atlas shows both, labelled, and never mixes them in one series.
      </Callout>

      <div className="grid gap-5 xl:grid-cols-2" id="tour-charts">
        {cmpEntities.length > 0 && (
          <Card>
            <CardTitle sub={`Paid employment by industry, ${cmpPeriods.join(" and ")} (County Business Patterns)`}>Employment in the main IT industries</CardTitle>
            <BarChart title={`Employment in IT industries, ${cmpPeriods.join(" and ")}`} description="County Business Patterns employment for the headline IT industries." unit="employees" horizontal
              categories={cmpEntities.map((e) => SHORT[e] ?? e)}
              series={cmpPeriods.map((p, i) => ({ name: p, slot: i, data: cmpEntities.map((e) => o.comparison.find((c) => c.entity.key === e && c.period === p)?.value ?? null) }))}
              links={cmpEntities.map((e) => e === "naics:334" || e === "naics:5415" ? `/industries/${e.split(":")[1]}` : null)} source={sourceLine(o.comparison[0])} />
          </Card>
        )}
        {estabRows.length > 0 && (
          <Card>
            <CardTitle sub={`Establishments with paid employees, ${estabPeriod} (County Business Patterns). Industries as published in the files (NAICS 2017 basis).`}>Where the establishments are</CardTitle>
            <TreemapChart title={`IT industry establishments, ${estabPeriod}`} unit="establishments" height={300}
              data={estabRows.map((r, n) => ({ name: SHORT[r.entity_key] ?? r.entity_label ?? r.entity_key, value: r.value as number, slot: n }))} source={sourceLine(estab.provenance["census-cbp-it"])} />
          </Card>
        )}
        {ppiSeries.length > 0 && (
          <Card>
            <CardTitle sub="Producer Price Index by industry (index, not seasonally adjusted). Prices, not volumes.">Producer prices since 2017</CardTitle>
            <LineChart title="Producer price index for IT industries" description="Monthly index values by industry." unit="index" series={ppiSeries} source={sourceLine(ppi.provenance["bls-it-series"])} />
          </Card>
        )}
        {cesSeries.length > 0 && (
          <Card>
            <CardTitle sub="All employees, monthly (Current Employment Statistics)">Employment since 2017</CardTitle>
            <LineChart title="Employment in IT industries" description="Monthly employment estimates by industry." unit="employees" series={cesSeries} source={sourceLine(ces.provenance["bls-it-series"])} />
          </Card>
        )}
        {occ.length > 0 && (
          <Card className="xl:col-span-2">
            <CardTitle sub={`Employment across all industries, national estimates, ${occPeriod} (Occupational Employment and Wage Statistics)`} action={<Link className="link text-sm" href="/workforce">Workforce Intelligence</Link>}>The IT workforce by occupation</CardTitle>
            <BarChart title={`Employment by IT occupation, ${occPeriod}`} unit="employees" horizontal labels
              categories={occ.map((r) => r.entity_label ?? r.entity_key)} series={[{ name: "Employment", data: occ.map((r) => r.value) }]} source={sourceLine(oews.provenance["bls-oews-it-occupations"])} />
          </Card>
        )}
      </div>

      <section aria-labelledby="na">
        <h2 id="na" className="mb-1 text-lg font-semibold">Not yet available</h2>
        <p className="mb-3 text-sm text-muted">These indicators are part of the dashboard design but have no verified data loaded. They are shown as missing, never as zero.</p>
        <div className="grid gap-3 sm:grid-cols-2 xl:grid-cols-3">{o.not_available.map((n) => <NotAvailableCard key={n.label} label={n.label} reason={n.reason} />)}</div>
      </section>

      <Card>
        <CardTitle sub="Which datasets feed this dashboard" action={<Link className="link text-sm" href="/data">Data and methodology</Link>}>Data coverage</CardTitle>
        <ul className="grid grid-cols-1 gap-x-6 gap-y-1.5 text-sm sm:grid-cols-2">
          {o.datasets.map((d) => (
            <li key={d.slug} className="flex min-w-0 flex-wrap items-baseline justify-between gap-x-3 gap-y-1 border-b border-line/60 py-1">
              <span className="min-w-0 truncate">{d.name}</span>
              {d.loaded ? <Badge tone="positive">{formatValue(d.row_count, undefined, { compact: false })} rows · {d.retrieved_at}</Badge> : <Badge tone="caution">Not loaded</Badge>}
            </li>
          ))}
        </ul>
        <div className="mt-4"><SourceList sources={o.sector.sources} title="Sector definition sources" /></div>
      </Card>
    </div>
  );
}
