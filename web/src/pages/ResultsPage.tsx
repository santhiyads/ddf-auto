// Results: summary, downloads, every product with its cells.
import { useMemo, useState } from "react";
import { api } from "../api";
import { Card, Stat } from "../components/ui";
import { ProductDetail } from "../components/ProductDetail";
import { ResultsTable } from "../components/ResultsTable";
import type { RunState } from "../types";

export function ResultsPage({ state, selected, onSelect }: {
  state: RunState | null;
  selected: string;
  onSelect: (key: string) => void;
}) {
  const [query, setQuery] = useState("");
  const results = state?.results ?? [];
  const shown = useMemo(() => {
    const q = query.toLowerCase();
    return results.filter((r) => !q || `${r.description} ${r.barcode} ${r.template}`.toLowerCase().includes(q));
  }, [results, query]);
  const product = results.find((r) => r.key === selected);

  const cells = results.reduce((n, r) => n + r.required, 0);
  const filled = results.reduce((n, r) => n + r.filled, 0);
  const verified = results.filter((r) => r.image_status === "VERIFIED").length;

  return (
    <div className="page">
      <header className="page-head">
        <div>
          <h1>Results</h1>
          <p className="muted">The products of the last run. Values come with their source and how they were found.</p>
        </div>
        {(state?.outputs.length ?? 0) > 0 && (
          <a className="button primary" href={api.zipUrl()}>⬇ Download all (ZIP)</a>
        )}
      </header>

      <Card>
        <div className="stats">
          <Stat label="Products" value={results.length} />
          <Stat label="Compulsory cells filled" value={cells ? `${Math.round((filled / cells) * 100)}%` : "-"}
            tone="good" />
          <Stat label="Verified images" value={`${verified} / ${results.length}`} />
          <Stat label="Output files" value={state?.outputs.length ?? 0} />
        </div>
        {(state?.outputs.length ?? 0) > 0 && (
          <div className="files">
            {state!.outputs.map((f) => <a key={f} className="file-link" href={api.fileUrl(f)}>📄 {f}</a>)}
          </div>
        )}
      </Card>

      <div className={`results-layout ${product ? "with-detail" : ""}`}>
        <Card title="Products" actions={
          <input className="search small" placeholder="Search ..." value={query} onChange={(e) => setQuery(e.target.value)} />
        }>
          <ResultsTable results={shown} selected={selected} onSelect={onSelect} />
        </Card>
        {product && <ProductDetail product={product} onClose={() => onSelect("")} />}
      </div>
    </div>
  );
}
