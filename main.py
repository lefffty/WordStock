from fastapi import FastAPI

from contextlib import asynccontextmanager

from api.v1.endpoints import vocabulary

from core.db import init_db


@asynccontextmanager
async def lifespan(app: FastAPI):
    init_db()

    yield


app = FastAPI(lifespan=lifespan, title="WordStock App API")
app.include_router(vocabulary.router)
