import type { Metadata } from "next";
import { Callout } from "@atlas/ui";
import { Library } from "@/components/Library";

export const metadata: Metadata = { title: "Regulatory Intelligence", description: "Laws, regulations, programs, standards and guidance relevant to the Information Technology Sector, each with its current status, issuing authority and official source." };
const TYPES = [["law", "Law"], ["regulation", "Regulation"], ["proposed_rule", "Proposed rule"], ["program", "Program"], ["voluntary_standard", "Voluntary standard"], ["guidance", "Guidance"]];
export default function Page() {
  return <Library href="/regulations" table="regulatory_documents" title="Regulatory Intelligence" noun="documents" metaKeys={[{ key: "issuing_authority", tone: "neutral" }]}
    facets={[{ key: "doc_type", label: "Type", values: TYPES.map(([value, label]) => ({ value, label })) }, { key: "category", label: "Area" }]}
    description="The laws, regulations, programs, voluntary standards and guidance that shape cybersecurity, reliability, supply chain security and data protection in information technology. Every entry records its current status and when that status was last verified."
    notice={<>
      <Callout tone="caution" title="Not legal advice">Summaries are educational. Standards are described, not reproduced. Nothing in the Atlas determines whether an organisation complies with any requirement.</Callout>
    </>} />;
}
