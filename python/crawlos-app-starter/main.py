"""Starter CRAWLOS application with FastAPI and a durable workflow."""

import os
from collections.abc import AsyncIterator
from contextlib import asynccontextmanager

import uvicorn
from fastapi import FastAPI

from crawlos import CRAWLOS, CRAWLOSConfig


@asynccontextmanager
async def lifespan(app: FastAPI) -> AsyncIterator[None]:
    CRAWLOS.launch()
    try:
        yield
    finally:
        CRAWLOS.destroy()


crawlos_config: CRAWLOSConfig = {
    "name": "crawlos_app_starter",
    "system_database_url": os.environ.get("CRAWLOS_SYSTEM_DATABASE_URL"),
}
CRAWLOS(config=crawlos_config)

app = FastAPI(lifespan=lifespan)


@app.get("/")
def root() -> dict[str, str]:
    return {"message": "Welcome to CRAWLOS!"}


@app.get("/hello/{name}")
@CRAWLOS.workflow()
def hello(name: str) -> str:
    return f"Hello, {name}! CRAWLOS is running durably."


if __name__ == "__main__":
    uvicorn.run(app, host="0.0.0.0", port=8000)
