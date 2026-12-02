import hashlib
import logging
import os
import sys
import threading
from dataclasses import dataclass
from pathlib import Path

from flask import Flask, Response, abort, jsonify, render_template, send_file
from loguru import logger as androguard_logger
from src.catalog import ArtifactCatalog
from src.time_provider import PresentationLogFormatter, time_provider
from src.publication_policy import PublicationPolicy


androguard_logger.remove()
androguard_logger.add(sys.stderr, level="ERROR")

from androguard.core.apk import APK


REPOSITORY_ROOT = Path(os.environ.get("REPOSITORY_ROOT", "/repository")).resolve()
CONTRACT_VERSION = 1
UPDATE_MAX_OMISSIONS = int(os.environ["APK_UPDATE_MAX_OMISSIONS"])
if UPDATE_MAX_OMISSIONS < 0:
    raise RuntimeError("APK_UPDATE_MAX_OMISSIONS debe ser mayor o igual que cero")

app = Flask(__name__)
log_handler = logging.StreamHandler()
log_handler.setFormatter(PresentationLogFormatter("%(asctime)s %(levelname)s %(message)s"))
logging.basicConfig(level=logging.WARNING, handlers=[log_handler])


@dataclass(frozen=True)
class ReleaseMetadata:
    app_name: str
    app_version: str
    version_code: int
    size_bytes: int
    content_hash: str
    modified_at: str
    signature: tuple[int, int, int, int]

    def response(self) -> dict:
        return {
            "contractVersion": CONTRACT_VERSION,
            "appName": self.app_name,
            "appVersion": self.app_version,
            "versionCode": self.version_code,
            "apkPath": f"/repo/{self.app_name}/app.apk",
            "sizeBytes": self.size_bytes,
            "hashAlgorithm": "sha256",
            "contentHash": self.content_hash,
            "modifiedAt": self.modified_at,
            "maxOmissions": UPDATE_MAX_OMISSIONS,
        }


class MetadataCache:
    def __init__(self) -> None:
        self._lock = threading.Lock()
        self._metadata: dict[str, ReleaseMetadata] = {}

    def current(self, app_name: str, apk_path: Path) -> ReleaseMetadata:
        stat = apk_path.stat()
        signature = (stat.st_ino, stat.st_mtime_ns, stat.st_ctime_ns, stat.st_size)
        with self._lock:
            cached = self._metadata.get(app_name)
            if cached is not None and cached.signature == signature:
                return cached

            apk = APK(str(apk_path))
            app_version = apk.get_androidversion_name()
            version_code = apk.get_androidversion_code()
            if app_version is None or not app_version.strip():
                raise RuntimeError("El APK no declara versionName")
            if version_code is None or not str(version_code).strip():
                raise RuntimeError("El APK no declara versionCode")
            parsed_version_code = int(str(version_code).strip())
            if parsed_version_code <= 0:
                raise RuntimeError("El APK declara un versionCode invalido")

            digest = hashlib.sha256()
            with apk_path.open("rb") as apk_file:
                for chunk in iter(lambda: apk_file.read(1024 * 1024), b""):
                    digest.update(chunk)

            metadata = ReleaseMetadata(
                app_name=app_name,
                app_version=app_version.strip(),
                version_code=parsed_version_code,
                size_bytes=stat.st_size,
                content_hash=digest.hexdigest(),
                modified_at=time_provider.utc_iso_from_epoch(stat.st_mtime),
                signature=signature,
            )
            self._metadata[app_name] = metadata
            return metadata


metadata_cache = MetadataCache()
catalog = ArtifactCatalog(REPOSITORY_ROOT, PublicationPolicy())


@app.get("/health")
def health():
    return jsonify({"status": "UP"})


@app.get("/repo/")
def index():
    document = render_template("catalog.html", groups=catalog.groups())
    return Response(document, headers={"Cache-Control": "no-store"}, mimetype="text/html")


@app.get("/repo/<app_name>/release")
def release(app_name: str):
    if not catalog.valid_group(app_name):
        return jsonify({"code": "INVALID_APP_NAME", "message": "Nombre de aplicacion invalido"}), 400
    apk_path = catalog.lookup(app_name, "app.apk")
    if apk_path is None:
        return jsonify({"code": "APK_NOT_FOUND", "message": "No hay un APK publicado"}), 404
    try:
        response = jsonify(metadata_cache.current(app_name, apk_path).response())
        response.headers["Cache-Control"] = "no-store"
        return response
    except Exception:
        app.logger.exception("No se pudo analizar el APK publicado")
        return jsonify({"code": "INVALID_APK", "message": "El APK publicado no cumple el contrato"}), 500


@app.get("/repo/<group>/<filename>")
def download(group: str, filename: str):
    apk_release = filename == "app.apk"
    if apk_release and not catalog.valid_group(group):
        return jsonify({"code": "INVALID_APP_NAME", "message": "Nombre de aplicacion invalido"}), 400
    file = catalog.lookup(group, filename)
    if file is None:
        if apk_release:
            return jsonify({"code": "APK_NOT_FOUND", "message": "No hay un APK publicado"}), 404
        abort(404)
    is_apk = file.suffix.lower() == ".apk"
    response = send_file(
        file,
        mimetype="application/vnd.android.package-archive" if is_apk else "application/octet-stream",
        as_attachment=True,
        download_name=f"{group}.apk" if apk_release else filename,
        conditional=True,
        max_age=0,
    )
    response.headers["Cache-Control"] = "no-store"
    response.headers["X-Content-Type-Options"] = "nosniff"
    return response
