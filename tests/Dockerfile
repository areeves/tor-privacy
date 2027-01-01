# Dev tools only. The repository is mounted read-only at /src when run.
FROM ghcr.io/astral-sh/uv:0.11.32 AS uv

FROM python:3.14-slim-trixie
COPY --from=uv /uv /bin/uv
ENV UV_PYTHON_DOWNLOADS=never UV_PROJECT_ENVIRONMENT=/opt/venv
WORKDIR /src
COPY pyproject.toml uv.lock ./
RUN uv sync --locked --no-install-project
ENV PATH=/opt/venv/bin:$PATH PYTHONPATH=/src PYTHONDONTWRITEBYTECODE=1 RUFF_NO_CACHE=true
USER nobody
CMD ["sh", "-c", "ruff check . && ruff format --check . && pytest -p no:cacheprovider"]
