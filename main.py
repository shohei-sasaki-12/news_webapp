from contextlib import asynccontextmanager
from pathlib import Path

from fastapi import FastAPI, Request
from fastapi.responses import FileResponse, HTMLResponse
from fastapi.staticfiles import StaticFiles
from fastapi.templating import Jinja2Templates

from app.db.connection import initialize_database
from app.export.csv_export import export_run_csv
from app.service import get_dashboard_context, run_news_collection

BASE_DIR = Path(__file__).resolve().parent


@asynccontextmanager
async def lifespan(app: FastAPI):
    initialize_database()
    yield


app = FastAPI(title="News Web App", lifespan=lifespan)
app.mount("/static", StaticFiles(directory=BASE_DIR / "static"), name="static")
templates = Jinja2Templates(directory=str(BASE_DIR / "templates"))


@app.get("/", response_class=HTMLResponse)
def index(request: Request) -> HTMLResponse:
    context = get_dashboard_context()
    return templates.TemplateResponse("index.html", {"request": request, **context})


@app.get("/health")
def health() -> dict[str, str]:
    return {"status": "ok"}


@app.post("/run", response_class=HTMLResponse)
def run(request: Request) -> HTMLResponse:
    context = run_news_collection()
    return templates.TemplateResponse("run_detail.html", {"request": request, **context})


@app.get("/runs/{run_id}")
def download(run_id: str) -> FileResponse:
    csv_path = export_run_csv(run_id)
    return FileResponse(
        path=csv_path,
        filename=csv_path.name,
        media_type="text/csv; charset=utf-8",
    )
