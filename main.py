import webview
import uvicorn
import threading

from fastapi import FastAPI, Request, status
from fastapi.responses import JSONResponse
from fastapi.templating import Jinja2Templates
from fastapi.staticfiles import StaticFiles
from fastapi.exceptions import RequestValidationError

from contextlib import asynccontextmanager
from time import time, sleep

from src.api.v1.endpoints import vocabulary, entries, translations, words, dictation

from src.core.db import init_db
from src.core.utils import resource_path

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


@app.exception_handler(RequestValidationError)
async def validation_exception_handler(request: Request, exc: RequestValidationError):
    custom_errors = []
    for idx, error in enumerate(exc.errors()):
        validation_err_msg = error["msg"].split(",")[1].lstrip()
        custom_errors.append({"detail": validation_err_msg})
    return JSONResponse(
        status_code=status.HTTP_422_UNPROCESSABLE_CONTENT,
        content=custom_errors,
    )


@app.get("/", include_in_schema=False)
async def index(request: Request):
    return templates.TemplateResponse(
        name="index.html",
        request=request,
        context={
            "timestamp": int(time()),
        },
    )


def run():
    uvicorn.run(app, host="0.0.0.0", port=8000)


if __name__ == "__main__":
    server_thread = threading.Thread(target=run, daemon=True)
    server_thread.start()

    sleep(2)

    webview.create_window(
        "WordStock",
        "http://127.0.0.1:8000",
        maximized=True,
    )
    webview.start(debug=False, http_server=False, private_mode=False, storage_path=None)
