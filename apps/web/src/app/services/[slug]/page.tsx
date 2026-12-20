import { Suspense } from "react";
import { Badge, Callout, Card, CardTitle, Loading } from "@atlas/ui";
import { notFound } from "next/navigation";
import { ContentDetailPage, detailMetadata, getDetail } from "@/components/content";
import { ServiceDiagram } from "../ServiceDiagram";

type P = { params: Promise<{ slug: string }> };
export async function generateMetadata({ params }: P) { return detailMetadata("service_blueprints", (await params).slug); }

export default async function Page({ params }: P) {
  const { slug } = await params;
  const d = await getDetail("service_blueprints", slug);
  if (!d) notFound();
  return <ContentDetailPage table="service_blueprints" slug={slug} moduleHref="/services"
    order={["purpose", "how_it_works", "failure_modes", "resilience_patterns", "security_controls", "learning_points"]}
    notice={<div className="space-y-4">
      <Callout tone="caution" title="Fictional reference architecture">A simplified, vendor-neutral teaching model. It does not describe any real organisation's systems and contains no real hostnames, addresses or configurations.</Callout>
      <Card>
        <CardTitle sub="Components are grouped by tier from left to right. Choose a flow to light up its steps in order."
          action={<Badge tone="caution">Fictional</Badge>}>Architecture diagram</CardTitle>
        <Suspense fallback={<Loading label="Loading diagram" />}><ServiceDiagram diagram={d.diagram ?? { nodes: [], edges: [], flows: [] }} name={d.name} /></Suspense>
      </Card>
    </div>} />;
}
