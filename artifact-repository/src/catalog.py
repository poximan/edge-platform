import os
import re
import stat
from pathlib import Path

from src.publication_policy import PublicationPolicy


GROUP_PATTERN = re.compile(r"[a-z0-9][a-z0-9-]{0,62}")


class ArtifactCatalog:
    def __init__(self, root: Path, apk_policy: PublicationPolicy) -> None:
        self.root = root
        self.apk_policy = apk_policy

    def groups(self) -> list[tuple[str, list[str]]]:
        groups = []
        with os.scandir(self.root) as entries:
            names = sorted(
                entry.name for entry in entries
                if self.valid_group(entry.name) and entry.is_dir(follow_symlinks=False)
            )
        for group in names:
            try:
                with os.scandir(self.root / group) as entries:
                    filenames = sorted(
                        entry.name for entry in entries
                        if entry.is_file(follow_symlinks=False)
                        and self._allows(Path(entry.path))
                    )
            except (FileNotFoundError, NotADirectoryError):
                continue
            if filenames:
                groups.append((group, filenames))
        return groups

    def lookup(self, group: str, filename: str) -> Path | None:
        if not self.valid_group(group) or not self._valid_filename(filename):
            return None
        directory = self.root / group
        file = directory / filename
        try:
            if not stat.S_ISDIR(directory.lstat().st_mode) or not stat.S_ISREG(file.lstat().st_mode):
                return None
        except (FileNotFoundError, NotADirectoryError):
            return None
        return file if self._allows(file) else None

    @staticmethod
    def valid_group(group: str) -> bool:
        return GROUP_PATTERN.fullmatch(group) is not None

    @staticmethod
    def _valid_filename(name: str) -> bool:
        return (
            name.isprintable()
            and name != "release"
            and not name.startswith(".")
            and not name.lower().endswith((".part", ".partial", ".tmp"))
            and "/" not in name
            and "\\" not in name
        )

    def _allows(self, file: Path) -> bool:
        return self._valid_filename(file.name) and (
            file.suffix.lower() != ".apk" or self.apk_policy.allows(file)
        )
