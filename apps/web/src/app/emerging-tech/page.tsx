import type { Metadata } from "next";
import { Callout } from "@atlas/ui";
import { Library } from "@/components/Library";

export const metadata: Metadata = { title: "Emerging Technologies", description: "Technologies shaping the future of the IT Sector, from quantum computing and post-quantum cryptography to new chip packaging, edge computing and AI systems, with what each could change and what still has to be proven." };
export default function Page() {
  return <Library href="/emerging-tech" table="technologies" title="Emerging Technologies" noun="technologies" facets={[{ key: "category", label: "Category" }]}
    description="Where information technology is heading: new computing, networking, security and AI technologies, with what each could change, the risks and open questions, and the defensive practices that apply."
    notice={<Callout title="Maturity varies">These technologies are at different stages, from commercial to experimental. Profiles describe potential and open questions and are not forecasts or investment advice.</Callout>} />;
}
