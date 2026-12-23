import type { EvidenceItem } from "../../types/evidence";
import { EvidenceCard } from "./EvidenceCard";
export function EvidenceList({ items }: { items: EvidenceItem[] }) {
  return <div className="grid gap-3 md:grid-cols-2">{items.map((item) => <EvidenceCard key={item.id} item={item} />)}</div>;
}
