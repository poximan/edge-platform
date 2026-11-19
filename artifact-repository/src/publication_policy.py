import hashlib
import threading
import zipfile
from pathlib import Path


# Huellas de los dos APK retirados; no contienen credenciales ni datos personales.
REVOKED_SHA256 = frozenset({
    "50488e955d84b01522946a5ddefee70ff4652b4104e34177675e58be5b0b9bbf",
    "e3dc6f7778232cb7f8de1d7718a2c98054a4392fd31b3bd31b38fa8c12ac489d",
})
PRIVATE_CATALOGS = frozenset({"6_personal.csv", "7_moviles.csv", "8_contactos.csv"})
COMPILED_SECRET_FIELDS = (b"PANELITO_MQTT_PASSWORD", b"MQTT_PASSWORD")


class PublicationPolicy:
    """Unico control de admision para indice, metadatos y descarga de APK."""

    def __init__(self) -> None:
        self._lock = threading.Lock()
        self._cache: dict[Path, tuple[tuple[int, int, int], bool]] = {}

    def allows(self, path: Path) -> bool:
        try:
            stat = path.stat()
            signature = (stat.st_mtime_ns, stat.st_ctime_ns, stat.st_size)
            with self._lock:
                previous = self._cache.get(path)
                if previous is not None and previous[0] == signature:
                    return previous[1]
                allowed = self._inspect(path)
                self._cache[path] = (signature, allowed)
                return allowed
        except (OSError, ValueError, zipfile.BadZipFile, RuntimeError):
            return False

    @staticmethod
    def _inspect(path: Path) -> bool:
        with path.open("rb") as stream:
            if hashlib.file_digest(stream, "sha256").hexdigest() in REVOKED_SHA256:
                return False
        with zipfile.ZipFile(path) as archive:
            for entry in archive.infolist():
                if Path(entry.filename).name in PRIVATE_CATALOGS:
                    return False
                if entry.filename.endswith(".dex"):
                    # Evita recompilar la misma fuga mediante BuildConfig.
                    data = archive.read(entry)
                    if any(field in data for field in COMPILED_SECRET_FIELDS):
                        return False
        return True
