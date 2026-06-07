"""Utilidades pequeñas y reutilizables."""

from __future__ import annotations


def human_size(num: float) -> str:
    """Formatea una cantidad de bytes a una cadena legible (KB, MB, …)."""
    size = float(num)
    for unit in ("B", "KB", "MB", "GB", "TB"):
        if abs(size) < 1024.0:
            if unit == "B":
                return f"{int(size)} {unit}"
            return f"{size:.1f} {unit}"
        size /= 1024.0
    return f"{size:.1f} PB"
