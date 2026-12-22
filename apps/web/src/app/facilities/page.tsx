import type { Metadata } from "next";
import { Badge, Callout } from "@atlas/ui";
import { ContentBrowser } from "@/components/ContentBrowser";
import { getList } from "@/components/content";
import { PageHeader, crumbsFor } from "@/components/PageHeader";

export const metadata: Metadata = { title: "Facility Taxonomy", description: "Educational profiles of the kinds of facilities found across the IT Sector - data centers, exchange points, fabs, network operations centers and more: what each type is for and how reliability and security apply." };

export default async function Page() {
  const list = await getList("facility_types");
  return (
    <div>
      <PageHeader title="Facility Taxonomy" crumbs={crumbsFor("/facilities")} badges={<Badge>{list.count} facility types</Badge>} description="Educational profiles of the kinds of facilities found across the IT Sector - data centers, exchange points, fabs, network operations centers and more: what each type is for, what it needs and how reliability, cybersecurity and environmental considerations apply." />
      <div className="mb-4"><Callout title="Generic types, not real sites">Every profile describes a category of facility. The Atlas does not map, list or describe individual facilities, their locations, layouts, network details or security.</Callout></div>
      <ContentBrowser items={list.items} noun="facility types" />
    </div>
  );
}
