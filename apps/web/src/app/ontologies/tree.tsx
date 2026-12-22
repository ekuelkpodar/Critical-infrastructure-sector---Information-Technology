import Link from "next/link";
import type { ContentListItem } from "@atlas/types";

export type OntologyNode = { slug: string; name: string; route: string; iri: string | null; parent: string | null; children: OntologyNode[] };

/** Build a forest from ontology list items (each carries its parent slug). Items whose parent is not published become roots. */
export function buildForest(items: ContentListItem[]): OntologyNode[] {
  const nodes = new Map<string, OntologyNode>(items.map((i) => [i.slug, { slug: i.slug, name: i.name, route: i.route, iri: (i.iri as string | null) ?? null, parent: (i.parent as string | null) ?? null, children: [] }]));
  const roots: OntologyNode[] = [];
  for (const n of nodes.values()) {
    const p = n.parent ? nodes.get(n.parent) : undefined;
    if (p && p !== n) p.children.push(n); else roots.push(n);
  }
  return roots;
}

/** Ancestors of a class from the root down (stops on a missing parent or a cycle). */
export function ancestorsOf(items: ContentListItem[], slug: string): { slug: string; name: string; route: string }[] {
  const by = new Map(items.map((i) => [i.slug, i]));
  const out: { slug: string; name: string; route: string }[] = [];
  const seen = new Set<string>([slug]);
  let cur = by.get(slug)?.parent as string | null | undefined;
  while (cur && by.has(cur) && !seen.has(cur)) { seen.add(cur); const i = by.get(cur)!; out.unshift({ slug: i.slug, name: i.name, route: i.route }); cur = i.parent as string | null | undefined; }
  return out;
}

export function findNode(forest: OntologyNode[], slug: string): OntologyNode | null {
  for (const n of forest) { if (n.slug === slug) return n; const f = findNode(n.children, slug); if (f) return f; }
  return null;
}

/** Nested list rendering of a class hierarchy. Native <details> keeps it keyboard-operable without client code. */
export function OntologyTree({ nodes, current, depth = 0, open = 2 }: { nodes: OntologyNode[]; current?: string; depth?: number; open?: number }) {
  return (
    <ul role={depth === 0 ? "tree" : "group"} className={depth === 0 ? "text-sm" : "ml-4 border-l border-line pl-3"}>
      {nodes.map((n) => (
        <li key={n.slug} role="treeitem" aria-selected={n.slug === current} className="py-0.5">
          {n.children.length ? (
            <details open={depth < open || containsSlug(n, current)}>
              <summary className="cursor-pointer">
                <NodeLink n={n} current={current} /><span className="ml-1 text-xs text-muted">({count(n)})</span>
              </summary>
              <OntologyTree nodes={n.children} current={current} depth={depth + 1} open={open} />
            </details>
          ) : <span className="pl-4"><NodeLink n={n} current={current} /></span>}
        </li>
      ))}
    </ul>
  );
}
function NodeLink({ n, current }: { n: OntologyNode; current?: string }) {
  return n.slug === current ? <span aria-current="page" className="font-semibold text-accent">{n.name}</span> : <Link href={n.route} className="link">{n.name}</Link>;
}
const count = (n: OntologyNode): number => n.children.reduce((a, c) => a + 1 + count(c), 0);
const containsSlug = (n: OntologyNode, slug?: string): boolean => !!slug && n.children.some((c) => c.slug === slug || containsSlug(c, slug));
