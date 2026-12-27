FROM python:3.12-slim
COPY --from=ghcr.io/astral-sh/uv:0.9 /uv /bin/uv
# Même arborescence que le dépôt : le code cherche referentiel, jeux_de_tests et resultats trois dossiers plus haut.
WORKDIR /projet/services/audit
ENV UV_COMPILE_BYTECODE=1 UV_LINK_MODE=copy PATH="/projet/services/audit/.venv/bin:$PATH"
COPY pyproject.toml uv.lock ./
RUN uv sync --frozen --no-dev
COPY app ./app
RUN useradd --no-create-home service
USER service
EXPOSE 8000
CMD ["uvicorn", "app.main:app", "--host", "0.0.0.0", "--port", "8000"]
