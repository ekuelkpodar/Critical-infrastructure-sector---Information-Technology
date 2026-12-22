"use client";
import { useId, useMemo, useState } from "react";
import type { ServiceDiagram as Diagram } from "@atlas/types";
import { Badge, Button, cx } from "@atlas/ui";
import { useUrlState } from "@/lib/urlstate";

/** Canonical left-to-right tier order (data/seeds/content/services.yaml). Tiers not listed are appended in order of appearance. */
const TIER_ORDER = ["client", "edge", "network", "identity", "application", "platform", "data", "external"];
const COL_W = 176, NODE_W = 146, NODE_H = 46, ROW_H = 66, TOP = 44, PAD = 14;

export function tierColumns(nodes: Diagram["nodes"]): string[] {
  const present = Array.from(new Set(nodes.map((n) => n.tier || "other")));
  return [...TIER_ORDER.filter((t) => present.includes(t)), ...present.filter((t) => !TIER_ORDER.includes(t))];
}

/** Interactive drawing of a FICTIONAL reference architecture: nodes by tier, labelled edges, and flows that light up their steps in order. */
export function ServiceDiagram({ diagram, name }: { diagram: Diagram; name: string }) {
  const uid = useId().replace(/:/g, "");
  const [s, set] = useUrlState({ flow: "", step: "", node: "" });
  const [hoverEdge, setHoverEdge] = useState<number | null>(null);
  const nodes = diagram.nodes ?? [], edges = diagram.edges ?? [], flows = diagram.flows ?? [];

  const layout = useMemo(() => {
    const tiers = tierColumns(nodes);
    const pos = new Map<string, { x: number; y: number; col: number }>();
    const rows: number[] = tiers.map(() => 0);
    for (const n of nodes) {
      const col = tiers.indexOf(n.tier || "other");
      pos.set(n.id, { x: PAD + col * COL_W, y: TOP + rows[col] * ROW_H, col });
      rows[col] += 1;
    }
    const maxRows = Math.max(1, ...rows);
    return { tiers, pos, width: PAD * 2 + tiers.length * COL_W - (COL_W - NODE_W), height: TOP + maxRows * ROW_H + 8 };
  }, [nodes]);

  const flowIdx = flows.findIndex((f) => f.name === s.flow);
  const flow = flowIdx >= 0 ? flows[flowIdx] : null;
  const steps = (flow?.steps ?? []).filter((id) => layout.pos.has(id));
  const step = flow ? Math.min(Math.max(0, Number.parseInt(s.step || "0", 10) || 0), Math.max(0, steps.length - 1)) : -1;
  const label = (id: string) => nodes.find((n) => n.id === id)?.label ?? id;

  // Consecutive step pairs; each maps to a drawn edge (either direction) or is drawn as a dashed hop.
  const hops = steps.slice(1).map((to, i) => ({ from: steps[i], to, i }));
  const edgeIndex = (a: string, b: string) => edges.findIndex((e) => (e.from === a && e.to === b) || (e.from === b && e.to === a));
  const activeEdges = new Map<number, number>(); // edge index -> hop index
  const extraHops: { from: string; to: string; i: number }[] = [];
  for (const h of hops) { const k = edgeIndex(h.from, h.to); if (k >= 0) { if (!activeEdges.has(k)) activeEdges.set(k, h.i); } else extraHops.push(h); }
  const stepNumbers = new Map<string, number[]>();
  steps.forEach((id, i) => stepNumbers.set(id, [...(stepNumbers.get(id) ?? []), i + 1]));

  const selNode = s.node && layout.pos.has(s.node) ? s.node : "";
  const nodeEdges = selNode ? edges.map((e, k) => ({ e, k })).filter(({ e }) => e.from === selNode || e.to === selNode) : [];

  const path = (a: string, b: string) => {
    const p = layout.pos.get(a)!, q = layout.pos.get(b)!;
    const ay = p.y + NODE_H / 2, by = q.y + NODE_H / 2;
    if (p.col === q.col) { const x = p.x + NODE_W; return `M${x},${ay} C${x + 34},${ay} ${x + 34},${by} ${x},${by}`; }
    const fwd = q.col > p.col;
    const x1 = fwd ? p.x + NODE_W : p.x, x2 = fwd ? q.x : q.x + NODE_W, dx = (x2 - x1) / 2;
    return `M${x1},${ay} C${x1 + dx},${ay} ${x2 - dx},${by} ${x2},${by}`;
  };
  const tierColor = (t: string) => `var(--series-${(layout.tiers.indexOf(t) % 8) + 1})`;

  if (!nodes.length) return <p className="text-sm text-muted">This blueprint has no diagram.</p>;
  return (
    <div className="space-y-4">
      <div role="group" aria-label="Choose a flow" className="no-print flex flex-wrap items-center gap-1.5">
        <span className="mr-1 text-xs font-medium text-muted">Flow</span>
        <button type="button" aria-pressed={!flow} onClick={() => set({ flow: "", step: "" })} className={chip(!flow)}>Whole architecture</button>
        {flows.map((f) => <button key={f.name} type="button" aria-pressed={flow?.name === f.name} onClick={() => set({ flow: flow?.name === f.name ? "" : f.name, step: "" })} className={chip(flow?.name === f.name)}>{f.name}</button>)}
      </div>

      {flow && (
        <div className="rounded-lg border border-line bg-surface-2 p-3">
          <div className="flex flex-wrap items-start justify-between gap-2">
            <div className="min-w-0">
              <h3 className="text-sm font-semibold">{flow.name}</h3>
              {flow.description && <p className="mt-0.5 max-w-[80ch] text-sm text-muted">{flow.description}</p>}
            </div>
            {steps.length > 1 && (
              <div className="no-print flex items-center gap-1.5">
                <Button size="sm" disabled={step <= 0} onClick={() => set({ step: String(step - 1) })}>Previous step</Button>
                <Button size="sm" disabled={step >= steps.length - 1} onClick={() => set({ step: String(step + 1) })}>Next step</Button>
              </div>
            )}
          </div>
          {steps.length > 0 && <p role="status" aria-live="polite" className="mt-2 text-sm"><Badge tone="accent">Step {step + 1} of {steps.length}</Badge> <span className="ml-1 font-medium">{label(steps[step])}</span>{step > 0 && <span className="text-muted"> · from {label(steps[step - 1])}{(() => { const k = edgeIndex(steps[step - 1], steps[step]); return k >= 0 && edges[k].label ? ` (${edges[k].label})` : ""; })()}</span>}</p>}
        </div>
      )}

      <div className="overflow-x-auto rounded-lg border border-line bg-surface">
        <svg viewBox={`0 0 ${layout.width} ${layout.height}`} style={{ minWidth: Math.min(layout.width, 900) }} className="block w-full" role="group"
          aria-label={`${name}: fictional reference architecture with ${nodes.length} components in ${layout.tiers.length} tiers and ${edges.length} connections${flow ? `. Highlighted flow: ${flow.name}, ${steps.length} steps.` : "."} The same information is listed in the tables below.`}>
          <defs>
            <marker id={`${uid}-a`} viewBox="0 0 10 10" refX="9" refY="5" markerWidth="7" markerHeight="7" orient="auto-start-reverse"><path d="M0,0 L10,5 L0,10 z" fill="var(--muted)" /></marker>
            <marker id={`${uid}-h`} viewBox="0 0 10 10" refX="9" refY="5" markerWidth="7" markerHeight="7" orient="auto-start-reverse"><path d="M0,0 L10,5 L0,10 z" fill="var(--accent)" /></marker>
          </defs>
          {layout.tiers.map((t, c) => (
            <g key={t}>
              <rect x={PAD + c * COL_W - 6} y={6} width={NODE_W + 12} height={layout.height - 12} rx="8" fill="var(--surface-2)" opacity="0.55" />
              <text x={PAD + c * COL_W + NODE_W / 2} y={26} textAnchor="middle" className="fill-[var(--muted)] text-[11px] font-semibold uppercase tracking-wide">{t}</text>
            </g>
          ))}
          {edges.map((e, k) => {
            if (!layout.pos.has(e.from) || !layout.pos.has(e.to)) return null;
            const on = activeEdges.has(k) || (selNode && (e.from === selNode || e.to === selNode)) || hoverEdge === k;
            const dim = (flow || selNode) && !on;
            return (
              <path key={k} d={path(e.from, e.to)} fill="none" stroke={on ? "var(--accent)" : "var(--muted)"} strokeWidth={on ? 2.6 : 1.3} opacity={dim ? 0.25 : 0.9}
                markerEnd={`url(#${uid}-${on ? "h" : "a"})`} onMouseEnter={() => setHoverEdge(k)} onMouseLeave={() => setHoverEdge(null)}>
                <title>{`${label(e.from)} → ${label(e.to)}${e.label ? `: ${e.label}` : ""}`}</title>
              </path>
            );
          })}
          {extraHops.map((h) => <path key={`hop-${h.i}`} d={path(h.from, h.to)} fill="none" stroke="var(--accent)" strokeWidth="2" strokeDasharray="5 4" markerEnd={`url(#${uid}-h)`}><title>{`Flow step ${h.i + 1} → ${h.i + 2}: ${label(h.from)} → ${label(h.to)}`}</title></path>)}
          {nodes.map((n) => {
            const p = layout.pos.get(n.id)!;
            const nums = stepNumbers.get(n.id);
            const current = flow && steps[step] === n.id;
            const inFlow = !!nums, picked = selNode === n.id;
            const dim = (flow && !inFlow) || (selNode && !picked && !nodeEdges.some(({ e }) => e.from === n.id || e.to === n.id));
            return (
              <g key={n.id} role="button" tabIndex={0} aria-pressed={picked} aria-label={`${n.label}, ${n.tier} tier${nums ? `, flow step ${nums.join(" and ")}` : ""}`}
                onClick={() => set({ node: picked ? "" : n.id })} onKeyDown={(ev) => { if (ev.key === "Enter" || ev.key === " ") { ev.preventDefault(); set({ node: picked ? "" : n.id }); } }}
                className="cursor-pointer outline-none [&:focus-visible>rect:first-of-type]:stroke-[var(--accent)]" opacity={dim ? 0.35 : 1}>
                <rect x={p.x} y={p.y} width={NODE_W} height={NODE_H} rx="7" fill="var(--surface)" stroke={current || picked ? "var(--accent)" : "var(--line)"} strokeWidth={current || picked ? 2.5 : 1} />
                <rect x={p.x} y={p.y} width="5" height={NODE_H} rx="2" fill={tierColor(n.tier || "other")} />
                <foreignObject x={p.x + 9} y={p.y + 3} width={NODE_W - (nums ? 34 : 14)} height={NODE_H - 6}>
                  <div className="flex h-full items-center text-[11px] leading-tight text-fg">{n.label}</div>
                </foreignObject>
                {nums && <g><circle cx={p.x + NODE_W - 14} cy={p.y + NODE_H / 2} r="10" fill={current ? "var(--accent)" : "var(--accent-soft)"} stroke="var(--accent)" />
                  <text x={p.x + NODE_W - 14} y={p.y + NODE_H / 2 + 3.5} textAnchor="middle" className={cx("text-[10px] font-semibold", current ? "fill-[var(--accent-fg)]" : "fill-[var(--fg)]")}>{nums[0]}</text></g>}
              </g>
            );
          })}
        </svg>
      </div>
      <p className="text-xs text-muted">Select a component to highlight its connections, or choose a flow and step through it. Hover a connection to see what it carries. Dashed accent lines are flow steps between components that are not directly connected in the diagram.</p>

      <div className="grid gap-4 lg:grid-cols-2">
        <div>
          <h3 className="text-sm font-semibold">{selNode ? `Connections of ${label(selNode)}` : "All connections"}</h3>
          <table className="mt-1.5 w-full border-collapse text-sm">
            <caption className="sr-only">{selNode ? `Connections of ${label(selNode)}` : "All connections in the diagram"}</caption>
            <thead><tr className="text-left text-xs text-muted"><th scope="col" className="py-1 pr-2 font-semibold">From</th><th scope="col" className="py-1 pr-2 font-semibold">To</th><th scope="col" className="py-1 font-semibold">What it carries</th></tr></thead>
            <tbody>{(selNode ? nodeEdges : edges.map((e, k) => ({ e, k }))).map(({ e, k }) => (
              <tr key={k} className={cx("border-t border-line align-top", activeEdges.has(k) && "bg-accent-soft")} onMouseEnter={() => setHoverEdge(k)} onMouseLeave={() => setHoverEdge(null)}>
                <td className="py-1.5 pr-2">{label(e.from)}</td><td className="py-1.5 pr-2">{label(e.to)}</td><td className="py-1.5 text-muted">{e.label ?? "—"}</td>
              </tr>
            ))}</tbody>
          </table>
          {selNode && <button type="button" className="link mt-2 text-sm" onClick={() => set({ node: "" })}>Show all connections</button>}
        </div>
        {flow && (
          <div>
            <h3 className="text-sm font-semibold">Steps in “{flow.name}”</h3>
            <ol className="mt-1.5 space-y-1 text-sm">
              {steps.map((id, i) => (
                <li key={`${id}-${i}`}><button type="button" onClick={() => set({ step: String(i) })} aria-current={i === step ? "step" : undefined}
                  className={cx("flex w-full items-center gap-2 rounded-md border px-2.5 py-1.5 text-left", i === step ? "border-accent bg-accent-soft" : "border-line hover:border-accent")}>
                  <span className="num grid h-5 w-5 shrink-0 place-items-center rounded-full bg-surface-2 text-[11px] font-semibold">{i + 1}</span>{label(id)}
                </button></li>
              ))}
            </ol>
          </div>
        )}
      </div>
    </div>
  );
}
const chip = (on: boolean) => cx("rounded-full border px-2.5 py-1 text-xs font-medium", on ? "border-transparent bg-accent text-accent-fg" : "border-line bg-surface text-muted hover:text-fg");
