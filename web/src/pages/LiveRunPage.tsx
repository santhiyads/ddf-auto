// Live run: progress, the latest log lines, and each product as it finishes.
import { useEffect, useRef, useState } from "react";
import { api } from "../api";
import { Alert, Badge, Card, Progress, Stat, formatSeconds } from "../components/ui";
import { ResultsTable } from "../components/ResultsTable";
import type { RunState } from "../types";

const STATUS_TONE = { idle: "neutral", running: "info", finished: "good", stopped: "warn", error: "bad" } as const;

export function LiveRunPage({ state, onOpenResult, onNewRun }: {
  state: RunState | null;
  onOpenResult: (key: string) => void;
  onNewRun: () => void;
}) {
  const [stopping, setStopping] = useState(false);
  const [error, setError] = useState("");
  const logBox = useRef<HTMLPreElement>(null);

  useEffect(() => {                                   // keep the newest log line in view
    logBox.current?.scrollTo({ top: logBox.current.scrollHeight });
  }, [state?.log.length]);

  useEffect(() => {
    if (state?.status !== "running") setStopping(false);
  }, [state?.status]);

  if (!state || state.status === "idle") {
    return (
      <div className="page">
        <header className="page-head"><h1>Live run</h1></header>
        <Card>
          <p className="muted empty-state">No run yet in this session of the server.</p>
          <button className="primary" onClick={onNewRun}>Prepare a new run</button>
        </Card>
      </div>
    );
  }

  async function stop() {
    if (!window.confirm("Stop the run? Products finished so far are kept.")) return;
    setStopping(true);
    try {
      await api.stopRun();
    } catch (e) {
      setError((e as Error).message);
      setStopping(false);
    }
  }

  const running = state.status === "running";
  return (
    <div className="page">
      <header className="page-head">
        <div>
          <h1>Live run <Badge tone={STATUS_TONE[state.status]}>{state.status}</Badge></h1>
          <p className="muted">{state.label}</p>
          {state.spend && (
            <p className="muted">
              Paid Google key: ₹{state.spend.spent_inr.toFixed(2)} of ₹{state.spend.limit_inr.toFixed(0)} spent
              {" "}(₹{(state.spend.limit_inr - state.spend.spent_inr).toFixed(2)} left)
            </p>
          )}
        </div>
        {running && <button className="danger" onClick={stop} disabled={stopping}>
          {stopping ? "Stopping ..." : "■ Stop run"}</button>}
      </header>

      {error && <Alert tone="bad">{error}</Alert>}
      {state.error && <Alert tone="bad">{state.error}</Alert>}

      <Card>
        <div className="stats">
          <Stat label="Products in this run" value={state.picked} />
          <Stat label="Image search done" value={state.searched} />
          <Stat label="Templates filled" value={state.filled} tone="good" />
          <Stat label="Time" value={formatSeconds(state.elapsed)} />
        </div>
        <Progress value={state.filled} max={state.picked} />
      </Card>

      <Card title="Log" actions={<span className="muted small">latest lines · the server window shows everything</span>}>
        <pre className="log" ref={logBox}>{state.log.join("\n") || "Waiting for the first lines ..."}</pre>
      </Card>

      <Card title="Finished products" actions={<span className="muted small">click a product for its cells</span>}>
        <ResultsTable results={[...state.results].reverse()} onSelect={onOpenResult} />
      </Card>
    </div>
  );
}
