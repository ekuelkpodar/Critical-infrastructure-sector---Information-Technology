import type { Metadata } from "next";
import { Badge, Callout } from "@atlas/ui";
import { Library } from "@/components/Library";

export const metadata: Metadata = { title: "Service Visualizations", description: "Interactive, fictional reference architectures of common IT services - a web request, a cloud-native platform and more - showing tiers, dependencies, request flows, failure modes and resilience patterns." };
export default function Page() {
  return <Library href="/services" table="service_blueprints" title="Service Visualizations" noun="blueprints"
    badges={<Badge tone="caution">Fictional reference architectures</Badge>}
    metaKeys={[{ key: "nodes", label: "Components", tone: "neutral" }, { key: "flows", label: "Flows", tone: "neutral" }]}
    description="How everyday IT services are put together. Each blueprint is an interactive diagram of a simplified, vendor-neutral architecture: follow a request through its components, see what depends on what, and learn where failures and attacks are contained."
    notice={<Callout tone="caution" title="Fictional reference architectures">These diagrams are simplified teaching models. They do not describe any real organisation's systems and contain no real hostnames, addresses, configurations or security details.</Callout>} />;
}
