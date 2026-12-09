// New run: 1. product file -> 2. templates -> 3. settings -> Run.
import { useEffect, useMemo, useRef, useState } from "react";
import { api } from "../api";
import { Alert, Card, Stat, Toggle } from "../components/ui";
import type { FileSummary, Options, RunSettings } from "../types";

const MODEL_INFO: Record<string, string> = {
  local: "Ollama on this PC (slow without a GPU)",
  gemini: "Gemini reads all cached pages (free keys)",
  groq: "Groq reads all cached pages",
  "gemini-batch": "One Gemini call per group",
  online: "Web search with evidence",
};

export function NewRunPage({ running, onStarted }: { running: boolean; onStarted: () => void }) {
  const [options, setOptions] = useState<Options | null>(null);
  const [summary, setSummary] = useState<FileSummary | null>(null);
  const [loadingFile, setLoadingFile] = useState(false);
  const [error, setError] = useState("");
  const [starting, setStarting] = useState(false);

  const [templates, setTemplates] = useState<string[]>([]);
  const [filter, setFilter] = useState("");
  const [mode, setMode] = useState<RunSettings["mode"]>("sample");
  const [total, setTotal] = useState(10);
  const [per, setPer] = useState(2);
  const [models, setModels] = useState<string[]>([]);
  const [online, setOnline] = useState("groq");
  const [localModel, setLocalModel] = useState("");
  const [ollamaUrl, setOllamaUrl] = useState("");
  const [search, setSearch] = useState(true);
  const [newFirst, setNewFirst] = useState(true);
  const [redo, setRedo] = useState(false);
  const [dragging, setDragging] = useState(false);
  const fileInput = useRef<HTMLInputElement>(null);

  useEffect(() => {
    api.options().then((o) => {
      setOptions(o);
      setModels(o.default_models);
      setOnline(o.default_online);
      setLocalModel(o.local_model);
      setOllamaUrl(o.ollama_url);
    }).catch((e) => setError(`The server does not answer: ${e.message}`));
  }, []);

  async function loadFile(load: () => Promise<FileSummary>) {
    setLoadingFile(true);
    setError("");
    try {
      const s = await load();
      setSummary(s);
      setTemplates(s.templates.map((t) => t.name));
    } catch (e) {
      setError((e as Error).message);
    } finally {
      setLoadingFile(false);
    }
  }

  function onFile(file: File | undefined) {
    if (file) loadFile(() => api.upload(file));
  }

  const shown = useMemo(
    () => (summary?.templates ?? []).filter((t) => t.name.toLowerCase().includes(filter.toLowerCase())),
    [summary, filter],
  );
  const chosenCount = useMemo(
    () => (summary?.templates ?? []).filter((t) => templates.includes(t.name)).reduce((n, t) => n + t.count, 0),
    [summary, templates],
  );
  const runSize = mode === "sample" ? Math.min(total, chosenCount) : templates.length * per;

  async function start() {
    if (!summary) return;
    setStarting(true);
    setError("");
    try {
      await api.startRun({
        file: summary.file, templates, mode, total, per, models, online,
        local_model: localModel, ollama_url: ollamaUrl, search, new_first: newFirst, redo,
      });
      onStarted();
    } catch (e) {
      setError((e as Error).message);
    } finally {
      setStarting(false);
    }
  }

  const toggleTemplate = (name: string) =>
    setTemplates((now) => (now.includes(name) ? now.filter((t) => t !== name) : [...now, name]));
  const toggleModel = (name: string) =>
    setModels((now) => (now.includes(name) ? now.filter((m) => m !== name) : [...now, name]));

  return (
    <div className="page">
      <header className="page-head">
        <div>
          <h1>New run</h1>
          <p className="muted">Upload a product list, choose the templates and start: image search, information pages,
            then the template cells with their sources.</p>
        </div>
      </header>

      {error && <Alert tone="bad">{error}</Alert>}
      {running && <Alert tone="warn">A run is active. You can prepare the next one, but start it when this one ends.</Alert>}

      <Card step={1} title="Product file">
        <div
          className={`dropzone ${dragging ? "dragging" : ""}`}
          onDragOver={(e) => { e.preventDefault(); setDragging(true); }}
          onDragLeave={() => setDragging(false)}
          onDrop={(e) => { e.preventDefault(); setDragging(false); onFile(e.dataTransfer.files[0]); }}
          onClick={() => fileInput.current?.click()}
          role="button"
          tabIndex={0}
          onKeyDown={(e) => e.key === "Enter" && fileInput.current?.click()}
        >
          <input ref={fileInput} type="file" accept=".xlsx" hidden onChange={(e) => onFile(e.target.files?.[0])} />
          <div className="dropzone-icon" aria-hidden>⬆</div>
          <div><strong>Drop an Excel file here</strong> or click to choose</div>
          <div className="hint">Columns: INPUT DATE, ITEM, BARCODE, ITEM_DESC, Template</div>
        </div>
        {options?.default_file && (
          <button className="link-button" onClick={() => loadFile(api.defaultFile)} disabled={loadingFile}>
            or use the standard input file ({options.default_file})
          </button>
        )}
        {loadingFile && <p className="muted">Reading the file ...</p>}
        {summary && !loadingFile && (
          <>
            <p className="file-name">📄 {summary.file_name}</p>
            <div className="stats">
              <Stat label="Products" value={summary.products.toLocaleString()} />
              <Stat label="With a template" value={summary.with_template.toLocaleString()} tone="good" />
              <Stat label="Templates" value={summary.templates.length} />
              <Stat label="No template (skipped)" value={summary.no_template.toLocaleString()}
                tone={summary.no_template ? "warn" : undefined} />
            </div>
          </>
        )}
      </Card>

      {summary && (
        <Card step={2} title="Templates" actions={
          <>
            <button className="ghost" onClick={() => setTemplates(summary.templates.map((t) => t.name))}>Select all</button>
            <button className="ghost" onClick={() => setTemplates([])}>Clear</button>
          </>
        }>
          <input className="search" placeholder="Search templates ..." value={filter}
            onChange={(e) => setFilter(e.target.value)} />
          <div className="template-grid">
            {shown.map((t) => (
              <label key={t.name} className={`template-item ${templates.includes(t.name) ? "on" : ""}`}>
                <input type="checkbox" checked={templates.includes(t.name)} onChange={() => toggleTemplate(t.name)} />
                <span className="template-name">{t.name}</span>
                <span className="count">{t.count.toLocaleString()}</span>
              </label>
            ))}
          </div>
          <p className="muted">{templates.length} of {summary.templates.length} templates chosen ·{" "}
            {chosenCount.toLocaleString()} products</p>
        </Card>
      )}

      {summary && options && (
        <Card step={3} title="Settings">
          <div className="form-grid">
            <div className="field">
              <span className="field-label">Which products</span>
              <div className="segmented">
                <button className={mode === "sample" ? "on" : ""} onClick={() => setMode("sample")}>Test sample</button>
                <button className={mode === "per_template" ? "on" : ""} onClick={() => setMode("per_template")}>
                  Per template</button>
              </div>
              {mode === "sample" ? (
                <label className="inline">Total products
                  <input type="number" min={1} max={5000} value={total}
                    onChange={(e) => setTotal(Math.max(1, Number(e.target.value)))} />
                </label>
              ) : (
                <label className="inline">Products from each template
                  <input type="number" min={1} max={50} value={per}
                    onChange={(e) => setPer(Math.max(1, Number(e.target.value)))} />
                </label>
              )}
              <span className="hint">{mode === "sample"
                ? "Spread over the chosen templates: each gets one before any gets a second."
                : "The same number from every chosen template."}</span>
            </div>

            <div className="field">
              <span className="field-label">Models for empty cells</span>
              <div className="chips">
                {options.models.map((m) => (
                  <button key={m} className={`chip ${models.includes(m) ? "on" : ""}`} onClick={() => toggleModel(m)}
                    title={MODEL_INFO[m]}>{m}</button>
                ))}
              </div>
              <span className="hint">{models.map((m) => MODEL_INFO[m]).filter(Boolean).join(" · ") || "Rules only"}</span>
            </div>

            <div className="field">
              <span className="field-label">Online answers (with evidence)</span>
              <select value={online} onChange={(e) => setOnline(e.target.value)}>
                {options.online.map((o) => <option key={o} value={o}>{o}</option>)}
              </select>
              <span className="hint">groq = Groq web search (free keys) · gemini needs a paid key · off</span>
            </div>
          </div>

          <div className="toggles">
            <Toggle label="Run the image search first" hint="Off: fill only from saved pages (fast, no browser)"
              checked={search} onChange={setSearch} />
            <Toggle label="Products not searched yet first" checked={newFirst} onChange={setNewFirst} />
            <Toggle label="Search again if already done" hint="Ignores saved results of these products"
              checked={redo} onChange={setRedo} />
          </div>

          <details className="advanced">
            <summary>Ollama (local model) settings</summary>
            <div className="form-grid">
              <label className="field">
                <span className="field-label">Ollama model</span>
                <input value={localModel} onChange={(e) => setLocalModel(e.target.value)} placeholder="qwen2.5:3b" />
              </label>
              <label className="field">
                <span className="field-label">Ollama server</span>
                <input value={ollamaUrl} onChange={(e) => setOllamaUrl(e.target.value)}
                  placeholder="http://localhost:11434" />
              </label>
            </div>
          </details>

          <footer className="run-bar">
            <div>
              <strong>{runSize.toLocaleString()} product(s)</strong>
              <span className="muted"> · {search
                ? "about 2-6 minutes each with the image search"
                : "seconds to a minute each, from saved pages"}</span>
            </div>
            <button className="primary" onClick={start} disabled={running || starting || templates.length === 0}>
              {starting ? "Starting ..." : "▶ Start run"}
            </button>
          </footer>
        </Card>
      )}
    </div>
  );
}
