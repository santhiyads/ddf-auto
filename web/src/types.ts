// The data the backend (src/web_api.py) sends. Keep in step with run_service.py.

export interface Options {
  models: string[];
  default_models: string[];
  online: string[];
  default_online: string;
  local_model: string;
  ollama_url: string;
  default_file: string;
}

export interface TemplateCount {
  name: string;
  count: number;
}

export interface FileSummary {
  file: string; // upload name, or "default"
  file_name: string;
  products: number;
  with_template: number;
  no_template: number;
  templates: TemplateCount[];
}

export interface RunSettings {
  file: string;
  templates: string[];
  mode: "sample" | "per_template";
  total: number;
  per: number;
  models: string[];
  online: string;
  local_model: string;
  ollama_url: string;
  search: boolean;
  new_first: boolean;
  redo: boolean;
}

export interface Cell {
  column: string;
  value: string;
  written: string;
  method: string; // EMPTY when not filled
  source: string;
  note: string;
}

export interface ProductResult {
  key: string;
  item: string;
  barcode: string;
  description: string;
  template: string;
  required: number;
  filled: number;
  image_status: string;
  has_image: boolean;
  pages: number;
  seconds: number;
  cells: Cell[];
  notes: string[];
}

export type RunStatus = "idle" | "running" | "finished" | "stopped" | "error";

export interface RunState {
  status: RunStatus;
  label: string;
  picked: number;
  searched: number;
  filled: number;
  log: string[];
  results: ProductResult[];
  outputs: string[];
  started: number | null;
  finished: number | null;
  elapsed: number;
  error: string;
  spend?: { spent_inr: number; limit_inr: number }; // the paid Google key, since the last reset
}
