import webview
import uvicorn
import threading

from fastapi import FastAPI, Request
from fastapi.templating import Jinja2Templates
from fastapi.staticfiles import StaticFiles

from contextlib import asynccontextmanager
from time import time

from api.v1.endpoints import translations
from api.v1.endpoints import vocabulary
from api.v1.endpoints import words
from api.v1.endpoints import entries
from api.v1.endpoints import dictation

from core.db import init_db
from core.utils import resource_path

templates = Jinja2Templates(directory=resource_path("templates"))


@asynccontextmanager
async def lifespan(app: FastAPI):
    init_db()

    yield


app = FastAPI(lifespan=lifespan, title="WordStock App API")
app.mount("/static", StaticFiles(directory=resource_path("static")), name="static")
app.include_router(vocabulary.router)
app.include_router(words.router)
app.include_router(translations.router)
app.include_router(entries.router)
app.include_router(dictation.router)


@app.get("/", include_in_schema=False)
async def index(request: Request):
    return templates.TemplateResponse(
        name="index.html",
        request=request,
        context={
            "timestamp": int(time()),
        },
    )


def run_fastapi():
    uvicorn.run(app, host="0.0.0.0", port=8000, reload=False, workers=1)


if __name__ == "__main__":
    threading.Thread(target=run_fastapi, daemon=True).start()

    webview.create_window(
        "WordStock",
        "http://127.0.0.1:8000",
        maximized=True,
    )
    icon = "my-icon.ico"
    webview.start(icon=icon)
