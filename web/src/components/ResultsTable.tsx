// The products of the run: one row each, click a row for its details.
import type { ProductResult } from "../types";
import { Badge, Progress, imageTone } from "./ui";

export function ResultsTable({ results, selected, onSelect }: {
  results: ProductResult[];
  selected?: string;
  onSelect: (key: string) => void;
}) {
  if (results.length === 0) return <p className="muted empty-state">No products finished yet.</p>;
  return (
    <table className="results">
      <thead>
        <tr>
          <th>Product</th><th>Template</th><th>Compulsory cells</th><th>Image</th><th className="num">Time</th>
        </tr>
      </thead>
      <tbody>
        {results.map((r) => (
          <tr key={r.key} className={r.key === selected ? "selected" : ""} onClick={() => onSelect(r.key)}
            tabIndex={0} onKeyDown={(e) => e.key === "Enter" && onSelect(r.key)}>
            <td>
              <div className="product-name">{r.description}</div>
              <div className="muted small">{r.barcode}</div>
            </td>
            <td>{r.template}</td>
            <td className="fill-cell">
              <Progress value={r.filled} max={r.required} />
              <span className="small">{r.filled}/{r.required}</span>
            </td>
            <td><Badge tone={imageTone(r.image_status)}>{r.image_status}</Badge></td>
            <td className="num muted">{Math.round(r.seconds)} s</td>
          </tr>
        ))}
      </tbody>
    </table>
  );
}
