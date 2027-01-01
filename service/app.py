"""Milestone 1.1 backend: one static response, no API docs, no state."""

from fastapi import FastAPI
from fastapi.responses import PlainTextResponse

app = FastAPI(docs_url=None, redoc_url=None, openapi_url=None)


@app.get("/", response_class=PlainTextResponse)
def index() -> str:
    return "Hello from the onion service.\n"
