import type { CaseItem } from "../../types/case";
import { CaseCard } from "./CaseCard";
export function CaseList({ items }: { items: CaseItem[] }) {
  return <div className="grid gap-4 md:grid-cols-2 lg:grid-cols-3">{items.map((item) => <CaseCard key={item.id} item={item} />)}</div>;
}
