"""Configuración: mapeo de extensiones a categorías y carga desde JSON."""

from __future__ import annotations

import json
from dataclasses import dataclass, field
from pathlib import Path
from typing import Dict, List, Optional, Set

# Mapeo por defecto de categoría -> lista de extensiones.
DEFAULT_CATEGORIES: Dict[str, List[str]] = {
    "Imágenes": [".jpg", ".jpeg", ".png", ".gif", ".svg", ".webp"],
    "Documentos": [".pdf", ".docx", ".xlsx", ".pptx", ".txt", ".csv"],
    "Videos": [".mp4", ".avi", ".mkv", ".mov"],
    "Audio": [".mp3", ".wav", ".flac", ".aac"],
    "Código": [".py", ".js", ".ts", ".html", ".css", ".json"],
    "Comprimidos": [".zip", ".rar", ".7z", ".tar.gz"],
}

DEFAULT_OTHER = "Otros"
DEFAULT_DUPLICATES_DIR = "Duplicados"


@dataclass
class Config:
    """Configuración de categorías y carpetas especiales."""

    categories: Dict[str, List[str]] = field(
        default_factory=lambda: {k: list(v) for k, v in DEFAULT_CATEGORIES.items()}
    )
    other_category: str = DEFAULT_OTHER
    duplicates_dir: str = DEFAULT_DUPLICATES_DIR

    def category_for(self, filename: str) -> str:
        """Devuelve la categoría para un archivo según su extensión.

        Usa la coincidencia más larga para soportar extensiones compuestas
        como ``.tar.gz`` por encima de ``.gz``.
        """
        name = filename.lower()
        best_category: Optional[str] = None
        best_len = -1
        for category, extensions in self.categories.items():
            for ext in extensions:
                ext_l = ext.lower()
                if name.endswith(ext_l) and len(ext_l) > best_len:
                    best_category = category
                    best_len = len(ext_l)
        return best_category or self.other_category

    @property
    def managed_dirs(self) -> Set[str]:
        """Nombres de subcarpetas creadas por la herramienta."""
        dirs = set(self.categories.keys())
        dirs.add(self.other_category)
        dirs.add(self.duplicates_dir)
        return dirs


def default_config_path() -> Path:
    """Ruta por defecto del archivo de configuración del usuario."""
    return Path.home() / ".config" / "file-organizer" / "config.json"


def load_config(path: Optional[Path] = None) -> Config:
    """Carga la configuración, fusionando un JSON opcional con los valores por defecto."""
    config = Config()
    candidate = path or default_config_path()
    if candidate and candidate.exists():
        data = json.loads(candidate.read_text(encoding="utf-8"))
        categories = data.get("categories")
        if isinstance(categories, dict):
            config.categories = {k: list(v) for k, v in categories.items()}
        if data.get("other_category"):
            config.other_category = str(data["other_category"])
        if data.get("duplicates_dir"):
            config.duplicates_dir = str(data["duplicates_dir"])
    return config
