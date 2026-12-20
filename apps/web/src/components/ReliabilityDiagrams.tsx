import { Card } from "@atlas/ui";

/* Conceptual teaching diagrams. They illustrate general reliability-engineering ideas, contain no measurements and describe no real system. */
const T = "fill-[var(--fg)] text-[11px]";
const M = "fill-[var(--muted)] text-[10px]";

/** Defence in depth for changes: every safeguard has gaps; an outage needs the gaps in several layers to line up. */
export function DefenceInDepth() {
  const slices = ["Code review", "Automated tests", "Staged rollout", "Monitoring", "Rollback"];
  return (
    <Card>
      <h3 className="font-semibold">Defence in depth</h3>
      <p className="mt-1 text-sm text-muted">No single safeguard catches every bad change. A faulty change reaches users only when the gaps in several independent layers line up, which is why teams keep several layers and keep each one healthy.</p>
      <svg viewBox="0 0 560 210" role="img" aria-label="Defence in depth: five safeguard layers between a faulty change and a user-facing outage, each with gaps; the change gets through only if gaps align." className="mt-3 w-full">
        <line x1="10" y1="92" x2="550" y2="92" stroke="var(--danger)" strokeWidth="2" strokeDasharray="5 4" />
        <text x="10" y="80" className={M}>Faulty change</text><text x="500" y="80" className={M}>Outage</text>
        {slices.map((s, i) => {
          const x = 70 + i * 92;
          return (
            <g key={s}>
              <rect x={x} y="20" width="56" height="150" rx="8" fill={`var(--series-${[1, 3, 4, 7, 6][i]})`} opacity="0.85" />
              {[[18, 48, 9], [38, 92, 10], [20, 128, 8], [40, 150, 6]].map(([cx, cy, r], k) => <circle key={k} cx={x + cx + ((i * 7 + k * 5) % 9) - 4} cy={cy + (k === 1 ? 0 : ((i * 11) % 14) - 7)} r={r} fill="var(--surface)" />)}
              <text x={x + 28} y="190" textAnchor="middle" className={M}>{s}</text>
            </g>
          );
        })}
      </svg>
    </Card>
  );
}

/** Bow-tie: prevention on the left of an unwanted event, mitigation on the right. */
export function ServiceBowTie() {
  const left = ["Causes", "Faulty change", "Hardware failure", "Dependency outage"], right = ["Consequences", "Service unavailable", "Data loss", "Customer impact"];
  return (
    <Card>
      <h3 className="font-semibold">Prevention and mitigation</h3>
      <p className="mt-1 text-sm text-muted">A bow-tie puts one unwanted event in the middle. Barriers on the left (testing, capacity planning, redundancy) stop causes from reaching it; barriers on the right (failover, backups, incident response) limit the damage if it happens.</p>
      <svg viewBox="0 0 560 210" role="img" aria-label="Bow-tie diagram: causes on the left pass through prevention barriers to a central loss of service; mitigation barriers on the right limit consequences." className="mt-3 w-full">
        {[0, 1, 2].map((i) => (
          <g key={i}>
            <line x1="120" y1={60 + i * 50} x2="250" y2="110" stroke="var(--line)" strokeWidth="2" /><line x1="310" y1="110" x2="440" y2={60 + i * 50} stroke="var(--line)" strokeWidth="2" />
            <rect x="10" y={44 + i * 50} width="110" height="32" rx="6" fill="var(--surface-2)" stroke="var(--line)" /><text x="65" y={64 + i * 50} textAnchor="middle" className={T}>{left[i + 1]}</text>
            <rect x="440" y={44 + i * 50} width="110" height="32" rx="6" fill="var(--surface-2)" stroke="var(--line)" /><text x="495" y={64 + i * 50} textAnchor="middle" className={T}>{right[i + 1]}</text>
          </g>
        ))}
        <rect x="168" y="38" width="10" height="144" rx="3" fill="var(--series-3)" /><rect x="208" y="60" width="10" height="100" rx="3" fill="var(--series-3)" />
        <rect x="342" y="60" width="10" height="100" rx="3" fill="var(--series-1)" /><rect x="382" y="38" width="10" height="144" rx="3" fill="var(--series-1)" />
        <circle cx="280" cy="110" r="34" fill="var(--danger-soft)" stroke="var(--danger)" strokeWidth="2" /><text x="280" y="107" textAnchor="middle" className={T}>Loss of</text><text x="280" y="121" textAnchor="middle" className={T}>service</text>
        <text x="193" y="200" textAnchor="middle" className={M}>Prevention barriers</text><text x="367" y="200" textAnchor="middle" className={M}>Mitigation barriers</text>
        <text x="65" y="26" textAnchor="middle" className={M}>{left[0]}</text><text x="495" y="26" textAnchor="middle" className={M}>{right[0]}</text>
      </svg>
    </Card>
  );
}

/** Redundancy patterns: a single component, N+1 and 2N, drawn as boxes with a failed unit. */
export function RedundancyPatterns() {
  const rows: { name: string; what: string; units: number; spare: number }[] = [
    { name: "Single instance", what: "One failure stops the service", units: 1, spare: 0 },
    { name: "N+1", what: "One spare absorbs one failure", units: 3, spare: 1 },
    { name: "2N", what: "A full duplicate can take over", units: 3, spare: 3 },
  ];
  return (
    <Card>
      <h3 className="font-semibold">Redundancy</h3>
      <p className="mt-1 text-sm text-muted">Redundancy adds spare capacity so that a failed component does not stop the service. It only helps if failover is tested and the copies do not share a hidden common dependency such as one power feed, one region or one configuration change.</p>
      <svg viewBox="0 0 560 210" role="img" aria-label="Redundancy patterns: a single instance, N plus one with one spare unit, and 2N with a full duplicate set. In each, one unit is shown as failed." className="mt-3 w-full">
        {rows.map((r, i) => (
          <g key={r.name} transform={`translate(0 ${12 + i * 66})`}>
            <text x="10" y="18" className={T}>{r.name}</text><text x="10" y="34" className={M}>{r.what}</text>
            {Array.from({ length: r.units + r.spare }).map((_, k) => {
              const failed = k === 0, spare = k >= r.units;
              return <g key={k}><rect x={200 + k * 52} y="4" width="42" height="36" rx="5" fill={failed ? "var(--danger-soft)" : spare ? "var(--surface-2)" : `var(--series-${spare ? 3 : 1})`} stroke={failed ? "var(--danger)" : "var(--line)"} strokeDasharray={spare ? "4 3" : undefined} />
                {failed && <text x={221 + k * 52} y="27" textAnchor="middle" className={T}>✕</text>}</g>;
            })}
          </g>
        ))}
        <text x="200" y="206" className={M}>Solid: serving · dashed: spare · ✕: failed unit</text>
      </svg>
    </Card>
  );
}

/** Blast radius: the same fault contained to one cell instead of the whole service. */
export function BlastRadius() {
  const cells = Array.from({ length: 12 });
  return (
    <Card>
      <h3 className="font-semibold">Limiting the blast radius</h3>
      <p className="mt-1 text-sm text-muted">Splitting a service into independent cells, zones or regions - and rolling changes out to one at a time - means a fault affects a small share of users instead of everyone. The trade-off is more to operate and keep consistent.</p>
      <svg viewBox="0 0 560 210" role="img" aria-label="Blast radius: on the left one shared system fails entirely; on the right the service is split into twelve cells and only one fails." className="mt-3 w-full">
        <rect x="20" y="30" width="220" height="140" rx="10" fill="var(--danger-soft)" stroke="var(--danger)" strokeWidth="2" />
        <text x="130" y="105" textAnchor="middle" className={T}>One shared system</text>
        <text x="130" y="190" textAnchor="middle" className={M}>A fault affects every user</text>
        {cells.map((_, k) => {
          const x = 300 + (k % 4) * 60, y = 30 + Math.floor(k / 4) * 48, bad = k === 5;
          return <rect key={k} x={x} y={y} width="50" height="40" rx="6" fill={bad ? "var(--danger-soft)" : "var(--series-1)"} stroke={bad ? "var(--danger)" : "var(--line)"} strokeWidth={bad ? 2 : 1} opacity={bad ? 1 : 0.85} />;
        })}
        <text x="415" y="190" textAnchor="middle" className={M}>Independent cells: a fault stays in one</text>
      </svg>
    </Card>
  );
}
