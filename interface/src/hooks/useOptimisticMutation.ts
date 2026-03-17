import { useState } from "react";

export type MutationStatus = "idle" | "pending" | "error";

interface UseOptimisticMutationArgs<T> {
  applyLocal: () => void;
  rollback: () => void;
  callApi: () => Promise<T>;
}

export function useOptimisticMutation<T>({ applyLocal, rollback, callApi }: UseOptimisticMutationArgs<T>) {
  const [status, setStatus] = useState<MutationStatus>("idle");
  const [error, setError] = useState<string | null>(null);

  const mutate = async () => {
    setStatus("pending");
    setError(null);
    applyLocal();
    try {
      const result = await callApi();
      setStatus("idle");
      return result;
    } catch (e: any) {
      rollback();
      setStatus("error");
      setError(e?.message ?? "Request failed");
      throw e;
    }
  };

  return { mutate, status, error };
}

