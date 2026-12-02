FROM caddy:2.10.2-alpine

ARG APP_UID=1000
ARG APP_GID=1000

RUN addgroup --gid "${APP_GID}" appgroup \
    && adduser --uid "${APP_UID}" --ingroup appgroup --disabled-password --home /home/appuser --shell /sbin/nologin appuser \
    && chown -R "${APP_UID}:${APP_GID}" /data /config \
    && apk add --no-cache --virtual .cap-tools libcap \
    && setcap -r /usr/bin/caddy \
    && apk del .cap-tools

COPY --chown=${APP_UID}:${APP_GID} tls-terminator/Caddyfile /etc/caddy/Caddyfile

EXPOSE 8080 8082 8443

USER ${APP_UID}:${APP_GID}

HEALTHCHECK --interval=30s --timeout=5s --start-period=15s \
    CMD ["wget", "-q", "-T", "3", "-O", "/dev/null", "http://127.0.0.1:8082/health"]

CMD ["caddy", "run", "--config", "/etc/caddy/Caddyfile", "--adapter", "caddyfile"]
