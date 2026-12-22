import Link from "next/link";
import { Download } from "lucide-react";
import { Card, DefinitionList } from "@atlas/ui";
import { ContentDetailPage, detailMetadata, getList } from "@/components/content";
import { OntologyTree, ancestorsOf, buildForest, findNode } from "../tree";

type P = { params: Promise<{ slug: string }> };
export async function generateMetadata({ params }: P) { return detailMetadata("ontology_classes", (await params).slug); }

export default async function Page({ params }: P) {
  const { slug } = await params;
  const list = await getList("ontology_classes").catch(() => null);
  const items = list?.items ?? [];
  const path = ancestorsOf(items, slug);
  const node = findNode(buildForest(items), slug);
  return <ContentDetailPage table="ontology_classes" slug={slug} moduleHref="/ontologies" order={["definition", "examples", "properties", "equivalent_terms", "mappings"]}
    before={() => path.length ? (
      <nav aria-label="Position in the hierarchy" className="text-sm text-muted">
        {path.map((a) => <span key={a.slug}><Link className="link" href={a.route}>{a.name}</Link> › </span>)}<span className="text-fg">{node?.name}</span>
      </nav>
    ) : null}
    aside={(d) => (
      <>
        <Card>
          <h2 className="mb-2 text-base font-semibold">Identifier</h2>
          <DefinitionList items={[
            ["IRI", d.iri ? <span key="i" className="break-all font-mono text-xs">{d.iri}</span> : "—"],
            ["Vocabulary", d.ontology ?? "—"],
            ["Parent class", d.parent ? <Link key="p" className="link" href={`/ontologies/${d.parent.slug}`}>{d.parent.name}</Link> : "None (root class)"],
          ]} />
          <p className="mt-3"><a className="link inline-flex items-center gap-1 text-sm" href="/api/v1/contracts/cloud-ontology/turtle" download><Download size={13} aria-hidden />Download the ontology (Turtle)</a></p>
        </Card>
        <Card>
          <h2 className="mb-2 text-base font-semibold">Subclasses</h2>
          {node && node.children.length ? <OntologyTree nodes={node.children} open={1} />
            : (d.children ?? []).length ? <ul className="space-y-1 text-sm">{d.children.map((c: any) => <li key={c.slug}><Link className="link" href={`/ontologies/${c.slug}`}>{c.name}</Link></li>)}</ul>
            : <p className="text-sm text-muted">This class has no published subclasses.</p>}
        </Card>
      </>
    )} />;
}
