"""CRAWLOS toolbox sample app for exercising workflow and queue commands."""

import os
import time
from collections.abc import AsyncIterator
from contextlib import asynccontextmanager
from typing import Any

import uvicorn
from fastapi import FastAPI

from crawlos import CRAWLOS, CRAWLOSConfig, SetWorkflowID

crawlos_config: CRAWLOSConfig = {
    "name": "crawlos_toolbox",
    "system_database_url": os.environ.get("CRAWLOS_SYSTEM_DATABASE_URL"),
}
CRAWLOS(config=crawlos_config)

example_queue: Any = None


@CRAWLOS.step()
def slow_step(value: int) -> int:
    time.sleep(5)
    return value


@CRAWLOS.workflow()
def queued_workflow(value: int) -> int:
    return slow_step(value)


@CRAWLOS.workflow()
def enqueue_batch() -> list[Any]:
    parent_id = CRAWLOS.workflow_id
    handles = []
    for i in range(10):
        with SetWorkflowID(f"{parent_id}-{i}"):
            handles.append(example_queue.enqueue(queued_workflow, i))
    return [h.get_result() for h in handles]


@asynccontextmanager
async def lifespan(app: FastAPI) -> AsyncIterator[None]:
    global example_queue
    CRAWLOS.launch()
    example_queue = await CRAWLOS.register_queue_async("example-queue")
    try:
        yield
    finally:
        CRAWLOS.destroy()


app = FastAPI(lifespan=lifespan)


@app.get("/")
def index() -> dict[str, str]:
    return {"service": "crawlos-toolbox"}


@app.get("/queue")
def queue_trigger() -> list[Any]:
    return enqueue_batch()


if __name__ == "__main__":
    uvicorn.run(app, host="0.0.0.0", port=8000)
