import type { Metadata } from "next";
import { Callout } from "@atlas/ui";
import { Library } from "@/components/Library";

export const metadata: Metadata = { title: "Critical Inputs", description: "The materials and resources information technology depends on - from silicon wafers, specialty gases and rare earths to electricity and cooling water - and why each matters for resilience." };
export default function Page() {
  return <Library href="/critical-inputs" table="materials" title="Critical Inputs" noun="critical inputs"
    description="The materials and resources the IT Sector depends on - from silicon wafers, specialty gases and critical minerals to electricity and water - what each is used for and why concentration or disruption matters."
    notice={<Callout title="Category level only">Profiles describe input categories and widely documented dependencies. Quantities, prices and trade flows are not loaded, and nothing here describes the suppliers of any named company or facility.</Callout>} />;
}
