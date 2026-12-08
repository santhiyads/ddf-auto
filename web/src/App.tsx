// The app frame: sidebar navigation + the three pages. The run lives on the server (useRunState).
import { useState } from "react";
import { Badge } from "./components/ui";
import { LiveRunPage } from "./pages/LiveRunPage";
import { NewRunPage } from "./pages/NewRunPage";
import { ResultsPage } from "./pages/ResultsPage";
import { useRunState } from "./useRunState";

type Page = "new" | "live" | "results";

export default function App() {
  const { state, offline, refresh } = useRunState();
  const running = state?.status === "running";
  const [page, setPage] = useState<Page>(running ? "live" : "new");
  const [selected, setSelected] = useState("");

  const nav: { id: Page; label: string; icon: string; extra?: JSX.Element }[] = [
    { id: "new", label: "New run", icon: "＋" },
    { id: "live", label: "Live run", icon: "◉", extra: running ? <Badge tone="info">running</Badge> : undefined },
    { id: "results", label: "Results", icon: "▦",
      extra: state?.results.length ? <span className="count">{state.results.length}</span> : undefined },
  ];

  return (
    <div className="app">
      <aside className="sidebar">
        <div className="brand">
          <div className="brand-mark" aria-hidden>D</div>
          <div>
            <div className="brand-name">Catalogue Studio</div>
            <div className="brand-sub">Dubai Duty Free · templates</div>
          </div>
        </div>
        <nav>
          {nav.map((item) => (
            <button key={item.id} className={`nav-item ${page === item.id ? "active" : ""}`}
              onClick={() => setPage(item.id)}>
              <span className="nav-icon" aria-hidden>{item.icon}</span>
              <span>{item.label}</span>
              {item.extra}
            </button>
          ))}
        </nav>
        <div className="sidebar-foot">
          {offline
            ? <Badge tone="bad">server not reachable</Badge>
            : <Badge tone="good">server connected</Badge>}
        </div>
      </aside>

      <main className="main">
        {page === "new" && (
          <NewRunPage running={running} onStarted={() => { refresh(); setPage("live"); }} />
        )}
        {page === "live" && (
          <LiveRunPage state={state} onNewRun={() => setPage("new")}
            onOpenResult={(key) => { setSelected(key); setPage("results"); }} />
        )}
        {page === "results" && <ResultsPage state={state} selected={selected} onSelect={setSelected} />}
      </main>
    </div>
  );
}
