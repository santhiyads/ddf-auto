// One product: photo, filled share, and every compulsory cell with where its value came from.
import { api } from "../api";
import type { ProductResult } from "../types";
import { Badge, Progress, imageTone } from "./ui";

function methodTone(method: string): "good" | "info" | "warn" | "neutral" | "bad" {
  if (method === "EMPTY") return "bad";
  if (method.startsWith("llm") || method.startsWith("written") || method.startsWith("online")) return "info";
  if (method === "page" || method === "desc" || method === "rule" || method === "fixed") return "good";
  return "neutral";
}

function hostOf(url: string): string {
  try {
    return new URL(url).hostname.replace(/^www\./, "");
  } catch {
    return url;
  }
}

export function ProductDetail({ product, onClose }: { product: ProductResult; onClose: () => void }) {
  return (
    <aside className="detail" aria-label={`Details of ${product.description}`}>
      <header className="detail-head">
        <div>
          <h2>{product.description}</h2>
          <p className="muted">Barcode {product.barcode || "-"} · Item {product.item || "-"} · {product.template}</p>
        </div>
        <button className="ghost" onClick={onClose} aria-label="Close">✕</button>
      </header>

      <div className="detail-top">
        <div className="photo">
          {product.has_image
            ? <img src={api.imageUrl(product.key)} alt={`Product photo of ${product.description}`} />
            : <div className="no-photo">No image saved</div>}
        </div>
        <div className="detail-facts">
          <div className="big-number">{product.filled} / {product.required}</div>
          <div className="muted">compulsory cells filled</div>
          <Progress value={product.filled} max={product.required} />
          <div className="facts-row">
            <Badge tone={imageTone(product.image_status)}>{product.image_status}</Badge>
            <span className="muted">{product.pages} information page(s) · {product.seconds} s</span>
          </div>
        </div>
      </div>

      <table className="cells">
        <thead>
          <tr><th>Column</th><th>Value</th><th>From</th><th>Source</th></tr>
        </thead>
        <tbody>
          {product.cells.map((c) => (
            <tr key={c.column} className={c.method === "EMPTY" ? "empty" : ""}>
              <td>{c.column}</td>
              <td title={c.note || undefined}>{c.value || <span className="muted">—</span>}</td>
              <td><Badge tone={methodTone(c.method)}>{c.method}</Badge></td>
              <td className="source">
                {c.source.startsWith("http")
                  ? <a href={c.source} target="_blank" rel="noreferrer">{hostOf(c.source)}</a>
                  : <span className="muted">{c.source}</span>}
              </td>
            </tr>
          ))}
        </tbody>
      </table>

      {product.notes.length > 0 && (
        <details className="notes">
          <summary>Notes ({product.notes.length}): pages not used, answers not kept</summary>
          <ul>{product.notes.map((n, i) => <li key={i}>{n}</li>)}</ul>
        </details>
      )}
    </aside>
  );
}
