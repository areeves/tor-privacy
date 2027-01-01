# Build context is the repository root (see docker-compose.yml).
FROM ghcr.io/astral-sh/uv:0.11.32 AS uv

FROM python:3.14-slim-trixie AS build
COPY --from=uv /uv /bin/uv
ENV UV_PYTHON_DOWNLOADS=never UV_PROJECT_ENVIRONMENT=/opt/venv
WORKDIR /src
COPY pyproject.toml uv.lock README.md LICENSE ./
COPY service/ service/
COPY client/ client/
RUN uv sync --locked --no-default-groups --no-editable

FROM python:3.14-slim-trixie
COPY --from=build /opt/venv /opt/venv
RUN useradd --system --no-create-home app
USER app
CMD ["/opt/venv/bin/python", "-m", "service"]
