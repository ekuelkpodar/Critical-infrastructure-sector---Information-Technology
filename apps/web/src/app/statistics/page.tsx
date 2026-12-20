import type { Metadata } from "next";
import { Suspense } from "react";
import { Badge, Callout, Loading } from "@atlas/ui";
import { PageHeader, crumbsFor } from "@/components/PageHeader";
import { StatExplorer } from "@/components/StatExplorer";

export const metadata: Metadata = { title: "Statistics Explorer", description: "Every statistic loaded in the Atlas for the IT Sector - industry establishments, employment, payroll and prices, and IT occupation employment and wages - each as a dated observation with its source." };

export default function Page() {
  return (
    <div>
      <PageHeader title="Statistics Explorer" crumbs={crumbsFor("/statistics")} badges={<Badge tone="accent">Public statistics</Badge>} description="Every statistic loaded in the Atlas for the IT Sector - industry establishments, employment, payroll and prices, and IT occupation employment and wages - each as a dated observation with its source." />
      <div className="mb-5"><Callout title="What is and is not here">Loaded: County Business Patterns for the core IT industries, BLS employment and producer price series, and OEWS national estimates for computer and IT occupations. Not loaded: revenue and value added, international trade in IT goods and services, and data center capacity or energy use. Missing values are shown as missing, never as zero.</Callout></div>
      <Suspense fallback={<Loading />}><StatExplorer domains={["economic", "workforce"]} defaultMetric="establishments" /></Suspense>
    </div>
  );
}
