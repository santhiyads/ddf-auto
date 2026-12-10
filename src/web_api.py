r"""The web app's backend (FastAPI): the API under /api and the built page (web/dist) at /.

Start it with START_WEB.bat, or from the project root:   .venv\Scripts\python.exe src\web_api.py
Then open http://127.0.0.1:<config.WEB_PORT>. One run at a time; it goes on when the browser is closed.

    GET  /api/options              models, online providers and their defaults
    POST /api/upload               an Excel file -> its summary (products per template)
    GET  /api/default-file         the summary of config.INPUT_FILE
    POST /api/run                  start a run          GET /api/run   its progress and results
    POST /api/run/stop             stop it
    GET  /api/image/{key}          a product's saved photo
    GET  /api/download/zip         every output file of the run      GET /api/download/file?name=..."""
import io
import sys
import time
import zipfile
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
sys.path[:0] = [str(ROOT), str(ROOT / "src")]

from fastapi import FastAPI, File, HTTPException, UploadFile  # noqa: E402
from fastapi.responses import FileResponse, StreamingResponse  # noqa: E402
from fastapi.staticfiles import StaticFiles  # noqa: E402
from pydantic import BaseModel, Field  # noqa: E402

import config  # noqa: E402
import run_service  # noqa: E402
from template_filling import usage_ledger  # noqa: E402

WEB_DIST = ROOT / "web" / "dist"
DEFAULT_FILE = "default"

app = FastAPI(title="DDF Catalogue Studio", docs_url="/api/docs", openapi_url="/api/openapi.json")
job = run_service.RunJob()


class RunOptions(BaseModel):
    file: str                                         # an uploaded file's name, or "default"
    templates: list[str] = Field(min_length=1)
    mode: str = Field("sample", pattern="^(sample|per_template)$")
    total: int = Field(100, ge=1, le=5000)
    per: int = Field(2, ge=1, le=50)
    models: list[str] = []
    online: str = Field("groq", pattern="^(groq|gemini|off)$")
    local_model: str = ""
    ollama_url: str = ""
    search: bool = True
    new_first: bool = True
    redo: bool = False


def input_path(name) -> Path:
    """The product file a run reads: config.INPUT_FILE, or an upload (only inside input/uploads)."""
    if name == DEFAULT_FILE:
        path = Path(config.INPUT_FILE)
    else:
        path = (run_service.UPLOAD_DIR / Path(name).name).resolve()
        if not path.is_relative_to(run_service.UPLOAD_DIR.resolve()):
            raise HTTPException(400, "Unknown file")
    if not path.is_file():
        raise HTTPException(404, f"File not found: {path.name}")
    return path


def summary_of(name) -> dict:
    path = input_path(name)
    try:
        summary = run_service.file_summary(run_service.read_product_file(path))
    except Exception as e:
        raise HTTPException(400, f"This file could not be read as a product list: {e}")
    return {"file": name, "file_name": path.name, **summary}


# ---------------------------------------------------------------- setup
@app.get("/api/options")
def options():
    models = [x.strip() for x in str(config.TEMPLATE_LLM).split(",") if x.strip() in run_service.MODEL_OPTIONS]
    return {"models": run_service.MODEL_OPTIONS, "default_models": models,
            "online": run_service.ONLINE_OPTIONS, "default_online": config.ONLINE_ANSWER_PROVIDER,
            "local_model": config.TEMPLATE_LLM_LOCAL_MODEL or "",
            "ollama_url": config.TEMPLATE_LLM_LOCAL_URL or config.OLLAMA_URL,
            "default_file": Path(config.INPUT_FILE).name if Path(config.INPUT_FILE).is_file() else ""}


@app.post("/api/upload")
async def upload(file: UploadFile = File(...)):
    if not str(file.filename or "").lower().endswith(".xlsx"):
        raise HTTPException(400, "Please upload an Excel file (.xlsx)")
    path = run_service.save_upload(file.filename, await file.read())
    return summary_of(path.name)


@app.get("/api/default-file")
def default_file():
    return summary_of(DEFAULT_FILE)


# ---------------------------------------------------------------- the run
@app.post("/api/run")
def start_run(body: RunOptions):
    options = body.model_dump()
    options["input_path"] = str(input_path(body.file))
    try:
        job.start(options)
    except RuntimeError as e:
        raise HTTPException(409, str(e))
    return job.snapshot()


@app.get("/api/run")
def run_state():
    state = job.snapshot()
    state["elapsed"] = round((state["finished"] or time.time()) - state["started"]) if state["started"] else 0
    state["outputs"] = [Path(f).name for f in state["outputs"]]
    spend = usage_ledger.spend()                  # the paid Google key (the run's child process writes it)
    state["spend"] = {"spent_inr": round(spend["spent_inr"], 2), "limit_inr": spend["limit_inr"]}
    return state


@app.post("/api/run/stop")
def stop_run():
    if not job.is_running():
        raise HTTPException(409, "No run is active")
    job.stop()
    return {"stopping": True}


# ---------------------------------------------------------------- files
@app.get("/api/image/{key}")
def image(key: str):
    from storage.cache import Cache
    path = run_service.image_path_of(key, Cache())
    if path is None:
        raise HTTPException(404, "No image")
    return FileResponse(path)


def _outputs() -> list:
    return [Path(f) for f in job.snapshot()["outputs"] if Path(f).is_file()]


@app.get("/api/download/zip")
def download_zip():
    files = _outputs()
    if not files:
        raise HTTPException(404, "No output files yet")
    buf = io.BytesIO()
    with zipfile.ZipFile(buf, "w", zipfile.ZIP_DEFLATED) as z:
        for f in files:
            z.write(f, f.name)
    buf.seek(0)
    name = f"ddf_templates_{time.strftime('%Y%m%d_%H%M')}.zip"
    return StreamingResponse(buf, media_type="application/zip",
                             headers={"Content-Disposition": f'attachment; filename="{name}"'})


@app.get("/api/download/file")
def download_file(name: str):
    match = next((f for f in _outputs() if f.name == name), None)     # only this run's own output files
    if match is None:
        raise HTTPException(404, "File not found")
    return FileResponse(match, filename=match.name)


# ---------------------------------------------------------------- the page (built React app)
if WEB_DIST.is_dir():
    app.mount("/", StaticFiles(directory=WEB_DIST, html=True), name="web")
else:
    @app.get("/")
    def no_page():
        return {"message": "The web page is not built yet: run START_WEB.bat (it builds web/ with npm)."}


if __name__ == "__main__":
    import threading
    import webbrowser
    import uvicorn
    url = f"http://127.0.0.1:{config.WEB_PORT}"
    print(f"\n  DDF Catalogue Studio: {url}\n"
          "  Keep this window open while you work. Close it to stop the app.\n", flush=True)
    if "--no-browser" not in sys.argv:
        threading.Timer(1.5, webbrowser.open, [url]).start()      # once the server is listening
    uvicorn.run(app, host=config.WEB_HOST, port=config.WEB_PORT, log_level="warning")
