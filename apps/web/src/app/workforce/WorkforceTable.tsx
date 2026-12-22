"use client";
import Link from "next/link";
import { DataTable, formatValue } from "@atlas/ui";

export type WorkforceRow = { slug: string; route: string; name: string; soc_code: string | null; employment: number | null; mean: number | null; median: number | null };

/** Occupations with their OEWS national estimates. A dash is a value that is not loaded or not published, never zero. */
export function WorkforceTable({ rows, period }: { rows: WorkforceRow[]; period: string | null }) {
  const p = period ? ` (${period})` : "";
  return <DataTable caption="IT occupations with OEWS national estimates" rows={rows} pageSize={30} dense initialSort={{ key: "employment", dir: "desc" }} columns={[
    { key: "name", header: "Occupation", cell: (r) => <Link className="link" href={r.route}>{r.name}</Link>, value: (r) => r.name },
    { key: "soc_code", header: "SOC", cell: (r) => <span className="font-mono">{r.soc_code ?? "—"}</span>, value: (r) => r.soc_code },
    { key: "employment", header: `Employment${p}`, align: "right", cell: (r) => formatValue(r.employment, "employees", { compact: false }), value: (r) => r.employment },
    { key: "median", header: `Median annual wage${p}`, align: "right", cell: (r) => formatValue(r.median, "USD", { compact: false }), value: (r) => r.median },
    { key: "mean", header: `Mean annual wage${p}`, align: "right", cell: (r) => formatValue(r.mean, "USD", { compact: false }), value: (r) => r.mean },
  ]} />;
}
