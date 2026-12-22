import type { Metadata } from "next";
import { Download } from "lucide-react";
import { Badge, Callout, Card, CardTitle, buttonClass } from "@atlas/ui";
import { ContentBrowser } from "@/components/ContentBrowser";
import { getList } from "@/components/content";
import { PageHeader, crumbsFor } from "@/components/PageHeader";
import { OntologyTree, buildForest } from "./tree";

export const metadata: Metadata = { title: "Cloud Ontologies", description: "The classes of the Atlas cloud ontology - service models, deployment models, actors, characteristics and resilience concepts - as a browsable hierarchy with stable IRIs and a Turtle download." };

export default async function Page() {
  const list = await getList("ontology_classes");
  const forest = buildForest(list.items);
  const vocabularies = Array.from(new Set(list.items.map((i) => i.ontology as string | null).filter(Boolean)));
  return (
    <div className="space-y-5">
      <PageHeader title="Cloud Ontologies" crumbs={crumbsFor("/ontologies")} badges={<><Badge>{list.count} classes</Badge>{vocabularies.map((v) => <Badge key={v} tone="accent">{v}</Badge>)}</>}
        description="An ontology names the kinds of things in a domain and how they relate. These classes describe cloud computing - service and deployment models, actors, characteristics and resilience concepts - so systems and people can use the same vocabulary." />
      <Callout title="How to use it">Each class has a stable IRI, a definition, examples and mappings to published definitions such as NIST SP 800-145. Download the whole ontology as Turtle (RDF) for use in graph tools, or as JSON through the data contracts on the Integrations page.</Callout>
      <div className="grid gap-5 xl:grid-cols-[minmax(0,1fr)_minmax(0,1.4fr)]">
        <Card>
          <CardTitle sub="Parent and child classes. Expand a branch to see its subclasses." action={list.count > 0 ? <a className={buttonClass("secondary", "sm")} href="/api/v1/contracts/cloud-ontology/turtle" download><Download size={14} aria-hidden />Turtle</a> : undefined}>Class hierarchy</CardTitle>
          {forest.length ? <OntologyTree nodes={forest} /> : <p className="text-sm text-muted">No ontology classes are published yet.</p>}
        </Card>
        <section aria-label="All classes"><ContentBrowser items={list.items} noun="classes" columns={2} facets={[{ key: "category", label: "Category" }]} /></section>
      </div>
    </div>
  );
}
