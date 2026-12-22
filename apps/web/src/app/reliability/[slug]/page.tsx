import { ContentDetailPage, detailMetadata } from "@/components/content";

type P = { params: Promise<{ slug: string }> };
export async function generateMetadata({ params }: P) { return detailMetadata("reliability_practices", (await params).slug); }
export default async function Page({ params }: P) {
  const { slug } = await params;
  return <ContentDetailPage table="reliability_practices" slug={slug} moduleHref="/reliability" order={["what_it_is", "why_it_matters", "key_elements", "common_pitfalls", "related_requirements"]} />;
}
