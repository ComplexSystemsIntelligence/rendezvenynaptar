# Az API konténerképe (14. modul). Többlépcsős építés: az első lépcső a függőségeket telepíti a zárolt
# változatokkal (uv.lock), a második csak a futtatáshoz szükségeset tartalmazza, nem root felhasználóval.
# Építés a tároló gyökeréből: docker build -f api/Dockerfile -t rendezvenynaptar-api api

FROM ghcr.io/astral-sh/uv:python3.12-bookworm-slim AS epites
ENV UV_COMPILE_BYTECODE=1 UV_LINK_MODE=copy UV_PYTHON_DOWNLOADS=never
WORKDIR /app
# Előbb csak a függőségek: ha a kód változik, ez a réteg a gyorsítótárból jön
COPY pyproject.toml uv.lock .python-version ./
RUN uv sync --frozen --no-dev --no-install-project
COPY app ./app
COPY alembic ./alembic
COPY alembic.ini ./

FROM python:3.15-slim-bookworm AS futtatas
RUN useradd --create-home --uid 10001 naptar
WORKDIR /app
COPY --from=epites --chown=naptar:naptar /app /app
ENV PATH="/app/.venv/bin:$PATH" PYTHONUNBUFFERED=1 ENV=eles DOKUMENTUM_TAR=/adat/dokumentumok
RUN mkdir -p /adat/dokumentumok && chown -R naptar:naptar /adat
USER naptar
EXPOSE 8000
HEALTHCHECK --interval=30s --timeout=3s CMD python -c "import urllib.request; urllib.request.urlopen('http://localhost:8000/api/health')"
# A migráció külön, egyszeri parancs (docker compose run --rm api alembic upgrade head), nem az indítás része
CMD ["uvicorn", "app.main:app", "--host", "0.0.0.0", "--port", "8000", "--proxy-headers"]
