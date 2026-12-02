FROM python:3.13.5-slim-bookworm AS python-deps
WORKDIR /deps
COPY edge-platform/edge-auth/requirements.txt /deps/requirements.txt
RUN python -m venv /opt/venv \
    && /opt/venv/bin/pip install --no-cache-dir -r /deps/requirements.txt

FROM python:3.13.5-slim-bookworm

ARG APP_UID=1000
ARG APP_GID=1000

RUN groupadd --gid "${APP_GID}" appgroup \
    && useradd --uid "${APP_UID}" --gid "${APP_GID}" --create-home --shell /bin/sh appuser \
    && install -d -o "${APP_UID}" -g "${APP_GID}" /app

WORKDIR /app

COPY --from=python-deps /opt/venv /opt/venv
ENV PATH="/opt/venv/bin:$PATH"

COPY --chown=${APP_UID}:${APP_GID} edge-platform/edge-auth/src /app/src
COPY --chown=${APP_UID}:${APP_GID} web-navigation/navigation_catalog.py /app/navigation_catalog.py
COPY --chown=${APP_UID}:${APP_GID} web-navigation/catalog.json /app/catalog.json

ENV PYTHONPATH=/app \
    EDGE_SESSION_COOKIE_NAME=servicoop_edge_session \
    EDGE_SESSION_TTL_SECONDS=28800
ENV WEB_NAVIGATION_CATALOG_FILE=/app/catalog.json

EXPOSE 8085

USER 1000:1000

HEALTHCHECK --interval=30s --timeout=5s --start-period=15s \
    CMD ["python", "-c", "import urllib.request; urllib.request.urlopen('http://127.0.0.1:8085/health', timeout=3).close()"]

CMD ["gunicorn", "--bind", "0.0.0.0:8085", "--workers", "2", "--threads", "2", "--access-logfile", "-", "src.main:app"]
