// All calls to the backend in one place. Errors carry the backend's own message ("detail").
import type { FileSummary, Options, RunSettings, RunState } from "./types";

async function request<T>(url: string, init?: RequestInit): Promise<T> {
  const response = await fetch(url, init);
  if (!response.ok) {
    let message = `${response.status} ${response.statusText}`;
    try {
      const body = await response.json();
      if (body?.detail) message = typeof body.detail === "string" ? body.detail : JSON.stringify(body.detail);
    } catch {
      /* not JSON: keep the status text */
    }
    throw new Error(message);
  }
  return response.json() as Promise<T>;
}

const json = (body: unknown): RequestInit => ({
  method: "POST",
  headers: { "Content-Type": "application/json" },
  body: JSON.stringify(body),
});

export const api = {
  options: () => request<Options>("/api/options"),
  defaultFile: () => request<FileSummary>("/api/default-file"),
  upload: (file: File) => {
    const form = new FormData();
    form.append("file", file);
    return request<FileSummary>("/api/upload", { method: "POST", body: form });
  },
  startRun: (settings: RunSettings) => request<RunState>("/api/run", json(settings)),
  runState: () => request<RunState>("/api/run"),
  stopRun: () => request<{ stopping: boolean }>("/api/run/stop", { method: "POST" }),
  imageUrl: (key: string) => `/api/image/${encodeURIComponent(key)}`,
  zipUrl: () => "/api/download/zip",
  fileUrl: (name: string) => `/api/download/file?name=${encodeURIComponent(name)}`,
};
