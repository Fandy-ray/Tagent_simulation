"""Persist the active frontend edition shared by every visitor to this server."""

from __future__ import annotations

import json
import os
import tempfile
from pathlib import Path
from threading import Lock


EDITIONS = {"simulation", "aerospace"}
DEFAULT_EDITION = "aerospace"


class PlatformEditionRepository:
    def __init__(self, path: Path):
        self.path = Path(path)
        self._lock = Lock()

    def get(self) -> str:
        with self._lock:
            try:
                value = json.loads(self.path.read_text(encoding="utf-8")).get("edition")
            except (OSError, ValueError, AttributeError):
                return DEFAULT_EDITION
            return value if value in EDITIONS else DEFAULT_EDITION

    def set(self, edition: str) -> str:
        if edition not in EDITIONS:
            raise ValueError("edition must be 'simulation' or 'aerospace'.")
        with self._lock:
            self.path.parent.mkdir(parents=True, exist_ok=True)
            temporary_path: Path | None = None
            try:
                with tempfile.NamedTemporaryFile(
                    mode="w", encoding="utf-8", dir=self.path.parent, delete=False
                ) as temporary:
                    json.dump({"edition": edition}, temporary)
                    temporary.write("\n")
                    temporary_path = Path(temporary.name)
                os.replace(temporary_path, self.path)
            finally:
                if temporary_path is not None and temporary_path.exists():
                    temporary_path.unlink()
        return edition
