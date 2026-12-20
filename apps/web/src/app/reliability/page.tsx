import type { Metadata } from "next";
import { Callout } from "@atlas/ui";
import { Library } from "@/components/Library";
import { BlastRadius, DefenceInDepth, RedundancyPatterns, ServiceBowTie } from "@/components/ReliabilityDiagrams";

export const metadata: Metadata = { title: "Reliability Engineering", description: "How IT teams keep services available: service level objectives, error budgets, staged rollouts, redundancy, observability, incident management and learning from outages." };
export default function Page() {
  return <Library href="/reliability" table="reliability_practices" title="Reliability Engineering" noun="practices"
    description="Reliability engineering is about keeping the services people depend on available and correct - through measurable targets, careful change, redundancy, observability and learning from failure. Start with four ideas, then explore each practice."
    notice={<Callout title="Prevention-focused">This module explains how outages are prevented and contained. The diagrams are conceptual, contain no measurements and describe no real system.</Callout>}
    before={() => <section aria-label="Core concepts" className="grid gap-5 lg:grid-cols-2"><DefenceInDepth /><ServiceBowTie /><RedundancyPatterns /><BlastRadius /></section>} />;
}
