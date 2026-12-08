// The run's progress, read from the backend every 2 s while a run is active (every 10 s when idle).
// The run itself lives on the server, so a refreshed or reopened page picks it up again.
import { useCallback, useEffect, useState } from "react";
import { api } from "./api";
import type { RunState } from "./types";

export function useRunState() {
  const [state, setState] = useState<RunState | null>(null);
  const [offline, setOffline] = useState(false);

  const refresh = useCallback(async () => {
    try {
      setState(await api.runState());
      setOffline(false);
    } catch {
      setOffline(true);
    }
  }, []);

  useEffect(() => {
    refresh();
    const every = state?.status === "running" ? 2000 : 10000;
    const timer = window.setInterval(refresh, every);
    return () => window.clearInterval(timer);
  }, [refresh, state?.status]);

  return { state, offline, refresh };
}
