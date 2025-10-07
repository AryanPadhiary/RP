from pathlib import Path

from fastapi import FastAPI, Request
from fastapi.middleware.cors import CORSMiddleware
from fastapi.responses import HTMLResponse
from fastapi.staticfiles import StaticFiles
from fastapi.templating import Jinja2Templates

from .bootstrap import init_db
from .routers import access, auth, logs, qr

APP_DIR = Path(__file__).parent

app = FastAPI(title="Hostel QR Access Platform")

app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

app.mount("/static", StaticFiles(directory=APP_DIR / "static"), name="static")
templates = Jinja2Templates(directory=str(APP_DIR / "templates"))

init_db()

app.include_router(auth.router)
app.include_router(qr.router)
app.include_router(access.router)
app.include_router(logs.router)


@app.get("/", response_class=HTMLResponse)
def landing(request: Request):
    return templates.TemplateResponse("index.html", {"request": request})


@app.get("/portal", response_class=HTMLResponse)
def student_portal(request: Request):
    return templates.TemplateResponse("portal.html", {"request": request})


@app.get("/scanner", response_class=HTMLResponse)
def scanner_portal(request: Request):
    return templates.TemplateResponse("scanner.html", {"request": request})
