import type { DataContract } from "@atlas/types";

/** A contract counts as verified only when its recorded check says it passed. Anything else - including no record - is unverified. */
export function verificationState(v: DataContract["verification"]): "passed" | "failed" | "unverified" {
  if (!v) return "unverified";
  // A passing check of our own output does not verify an absent counterpart (e.g. the empty Cloud-Ontologies repository).
  if ((v as Record<string, unknown>).counterpart_status === "not_verified") return "unverified";
  const s = String(v.status ?? (v as Record<string, unknown>).result ?? "").toLowerCase();
  if (["passed", "pass", "verified", "ok", "success"].includes(s) || (v as Record<string, unknown>).passed === true) return "passed";
  if (["failed", "fail", "error"].includes(s) || (v as Record<string, unknown>).passed === false) return "failed";
  return "unverified";
}

