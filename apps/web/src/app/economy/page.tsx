import type { Metadata } from "next";
import { Suspense } from "react";
import { Badge, Callout, Loading } from "@atlas/ui";
import { PageHeader, crumbsFor } from "@/components/PageHeader";
import { StatExplorer } from "@/components/StatExplorer";

export const metadata: Metadata = { title: "Technology Economics", description: "Establishments, employment, payroll and producer prices for the core IT industries: hardware and semiconductors, software, computing infrastructure and hosting, and computer systems design." };

export default function Page() {
  return (
    <div>
      <PageHeader title="Technology Economics" crumbs={crumbsFor("/economy")} badges={<Badge tone="accent">Public statistics</Badge>} description="Establishments, employment, payroll and producer prices for the core IT industries: hardware and semiconductors, software, computing infrastructure and hosting, and computer systems design." />
      <div className="mb-5"><Callout title="Choose the right dataset">The same indicator can come from programs that measure differently - for example employment from County Business Patterns (mid-March, annual) and from Current Employment Statistics (monthly estimate). Pick one dataset at a time; the Atlas does not splice them. Revenue, value added and the digital economy satellite account are not loaded.</Callout></div>
      <Suspense fallback={<Loading />}><StatExplorer domains={["economic"]} defaultMetric="employment" /></Suspense>
    </div>
  );
}
