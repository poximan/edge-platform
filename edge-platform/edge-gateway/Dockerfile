FROM python:3.13.5-alpine3.22

ARG APP_UID=1000
ARG APP_GID=1000

RUN apk add --no-cache nginx \
    && addgroup --gid "${APP_GID}" appgroup \
    && adduser --uid "${APP_UID}" --ingroup appgroup --disabled-password --home /home/appuser --shell /bin/sh appuser \
    && install -d -o "${APP_UID}" -g "${APP_GID}" \
        /etc/nginx/generated \
        /tmp/nginx/client_temp \
        /tmp/nginx/proxy_temp \
        /tmp/nginx/fastcgi_temp \
        /tmp/nginx/uwsgi_temp \
        /tmp/nginx/scgi_temp

WORKDIR /app

COPY --chown=${APP_UID}:${APP_GID} edge-platform/edge-gateway/generate_routes.py /app/generate_routes.py
COPY --chown=${APP_UID}:${APP_GID} edge-platform/edge-gateway/config /etc/nginx/source
COPY --chown=${APP_UID}:${APP_GID} edge-platform/edge-gateway/html /usr/share/nginx/html
COPY --chown=${APP_UID}:${APP_GID} frontend-foundation/src/styles/tokens.css /usr/share/nginx/html/tokens.css
COPY --chown=${APP_UID}:${APP_GID} frontend-foundation/src/styles/base.css /usr/share/nginx/html/base.css
COPY --chown=${APP_UID}:${APP_GID} frontend-foundation/src/navigation/visit-tracker.js /usr/share/nginx/html/visit-tracker.js
COPY --chown=${APP_UID}:${APP_GID} edge-platform/edge-gateway/docker-entrypoint.sh /app/docker-entrypoint.sh

RUN chmod 0555 /app/docker-entrypoint.sh /app/generate_routes.py

ENV PYTHONPATH=/app:/shared

EXPOSE 8080 8081

USER 1000:1000

HEALTHCHECK --interval=30s --timeout=5s --start-period=15s \
    CMD ["python", "-c", "import urllib.request; urllib.request.urlopen('http://127.0.0.1:8081/gateway-health', timeout=3).close()"]

ENTRYPOINT ["/app/docker-entrypoint.sh"]
