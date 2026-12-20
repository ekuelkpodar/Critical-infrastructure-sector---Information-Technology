import type { Metadata } from "next";
import { Badge, Callout } from "@atlas/ui";
import { ContentBrowser } from "@/components/ContentBrowser";
import { getList } from "@/components/content";
import { PageHeader, crumbsFor } from "@/components/PageHeader";

export const metadata: Metadata = { title: "Technology Catalog", description: "Educational profiles of the building blocks of information technology - from processors and servers to DNS, Kubernetes and identity providers - with how each works, what it depends on and how it is secured." };

export default async function Catalog({ searchParams }: { searchParams: Promise<{ domain?: string }> }) {
  const [{ domain }, list, segs] = await Promise.all([searchParams, getList("it_components"), getList("segments")]);
  return (
    <div>
      <PageHeader title="Technology Catalog" crumbs={crumbsFor("/catalog")} badges={<><Badge>{list.count} components</Badge><Badge>{segs.count} segments</Badge></>}
        description="The building blocks of information technology - from processors and servers to DNS, Kubernetes and identity providers. Each profile explains how the component works, where it is used, what it depends on and how it is kept resilient and secure." />
      <div className="mb-4"><Callout title="Generic components, not products">Profiles describe categories of technology. They do not endorse vendors or describe how any real organisation has deployed or configured them.</Callout></div>
      <ContentBrowser items={list.items} noun="components" initial={domain ? { domain } : {}}
        facets={[{ key: "domain", label: "Segment", values: segs.items.map((s) => ({ value: s.slug, label: s.name })) }, { key: "category", label: "Category" }]} />
    </div>
  );
}
