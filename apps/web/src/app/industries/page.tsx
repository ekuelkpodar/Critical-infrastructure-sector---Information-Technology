import type { Metadata } from "next";
import { Badge, Card, CardTitle, SourceList } from "@atlas/ui";
import { BarChart } from "@/components/charts";
import { PageHeader, crumbsFor } from "@/components/PageHeader";
import { IndustryTable } from "@/components/tables";
import { api } from "@/lib/api";
import { sourceLine } from "@/lib/series";

export const metadata: Metadata = { title: "Industries (NAICS)", description: "The NAICS industries at the core of the Information Technology Sector - computer and electronic products, software publishing, computing infrastructure and hosting, information services and computer systems design - with establishment counts." };

export default async function Industries() {
  const d = await api<any>("/industries");
  const groups = d.industries.filter((i: any) => i.level === 4 && i.establishments != null);
  return (
    <div className="space-y-6">
      <PageHeader title="Industries (NAICS)" crumbs={crumbsFor("/industries")} badges={<><Badge tone="accent">{d.classification_system ?? "NAICS"}</Badge><Badge>{d.industries.length} categories</Badge></>}
        description="The official industry codes closest to the IT Sector: hardware and semiconductor manufacturing, software publishing, computing infrastructure and hosting, information services and computer systems design. The sector is a set of functions and is broader than these codes." />
      <Card>
        <CardTitle sub={`Establishments with paid employees, ${d.establishments_period}. Select a bar to open the industry group. Only groups with a published count are drawn.`}>Industry groups compared</CardTitle>
        <BarChart title={`Establishments by IT industry group, ${d.establishments_period}`} unit="establishments" horizontal labels categories={groups.map((g: any) => `${g.code} ${g.title.replace(/ Manufacturing$/, "")}`)}
          series={[{ name: "Establishments", data: groups.map((g: any) => g.establishments) }]} links={groups.map((g: any) => `/industries/${g.code}`)} source={sourceLine(d.establishments_provenance)} />
      </Card>
      <Card>
        <CardTitle sub="Sortable. A dash means the count is not in the loaded extract — it does not mean zero.">Full taxonomy</CardTitle>
        <IndustryTable rows={d.industries} period={d.establishments_period} />
      </Card>
      <Card><p className="mb-3 text-sm text-muted">{d.note}</p><SourceList sources={d.sources} /></Card>
    </div>
  );
}
