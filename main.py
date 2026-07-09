from fastapi import FastAPI

from contextlib import asynccontextmanager

from api.v1.endpoints import translations
from api.v1.endpoints import vocabulary
from api.v1.endpoints import words
from api.v1.endpoints import entries
from api.v1.endpoints import dictation

from core.db import init_db


@asynccontextmanager
async def lifespan(app: FastAPI):
    init_db()

    yield


app = FastAPI(lifespan=lifespan, title="WordStock App API")
app.include_router(vocabulary.router)
app.include_router(words.router)
app.include_router(translations.router)
app.include_router(entries.router)
app.include_router(dictation.router)
