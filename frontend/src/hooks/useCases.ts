import { useCallback, useEffect, useState } from "react";
import { listCases } from "../api/cases";
import { extractErrorMessage } from "../api/client";
import type { CaseItem } from "../types/case";

export function useCases() {
  const [cases, setCases] = useState<CaseItem[]>([]);
  const [loading, setLoading] = useState(true);
  const [error, setError] = useState<string | null>(null);

  const refresh = useCallback(async () => {
    setLoading(true);
    setError(null);
    try {
      const res = await listCases(1, 50);
      setCases(res.items);
    } catch (err) {
      setError(extractErrorMessage(err));
    } finally {
      setLoading(false);
    }
  }, []);

  useEffect(() => { refresh(); }, [refresh]);
  return { cases, loading, error, refresh };
}
