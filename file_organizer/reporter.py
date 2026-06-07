"""Generación de reportes en formato Markdown."""

from __future__ import annotations

from datetime import date, datetime
from pathlib import Path
from typing import Dict, List, Optional

from .duplicates import DuplicateOutcome
from .organizer import OrganizeResult
from .utils import human_size


def build_report(
    folder: Path,
    *,
    organize_result: Optional[OrganizeResult] = None,
    duplicate_groups: Optional[Dict[str, List[Path]]] = None,
    duplicate_outcome: Optional[DuplicateOutcome] = None,
) -> str:
    """Construye el contenido Markdown de un reporte."""
    lines: List[str] = [
        "# Reporte de organización",
        "",
        f"- **Carpeta:** `{folder}`",
        f"- **Generado:** {datetime.now():%Y-%m-%d %H:%M:%S}",
        "",
    ]

    if organize_result is not None:
        lines += ["## Archivos movidos", ""]
        if organize_result.moves:
            lines += ["| Categoría | Archivos |", "| --- | ---: |"]
            for category, count in sorted(
                organize_result.by_category().items(),
                key=lambda item: item[1],
                reverse=True,
            ):
                lines.append(f"| {category} | {count} |")
            lines += [
                "",
                f"**Total movidos:** {len(organize_result.moves)} · "
                f"**Tamaño:** {human_size(organize_result.total_bytes)}",
                "",
                "<details><summary>Detalle</summary>",
                "",
            ]
            for move in organize_result.moves:
                lines.append(f"- `{move.source.name}` → `{move.category}/{move.dest.name}`")
            lines += ["", "</details>", ""]
        else:
            lines += ["_No se movió ningún archivo._", ""]

        if organize_result.errors:
            lines += ["## Errores", ""]
            for path, error in organize_result.errors:
                lines.append(f"- `{path.name}`: {error}")
            lines.append("")

    if duplicate_groups:
        lines += ["## Duplicados encontrados", ""]
        for index, (digest, paths) in enumerate(duplicate_groups.items(), start=1):
            lines.append(f"**Grupo {index}** (`{digest[:8]}`):")
            for path in paths:
                lines.append(f"- `{path}`")
            lines.append("")

    if duplicate_outcome is not None:
        lines += [
            "## Manejo de duplicados",
            "",
            f"- Eliminados: {len(duplicate_outcome.removed)}",
            f"- Movidos: {len(duplicate_outcome.moved)}",
            f"- **Espacio liberado:** {human_size(duplicate_outcome.freed_bytes)}",
            "",
        ]

    return "\n".join(lines).rstrip() + "\n"


def report_path(folder: Path) -> Path:
    """Ruta del reporte del día dentro de la carpeta."""
    return Path(folder) / f"reporte-{date.today():%Y-%m-%d}.md"


def save_report(folder: Path, content: str) -> Path:
    """Guarda el reporte y devuelve su ruta."""
    path = report_path(folder)
    path.write_text(content, encoding="utf-8")
    return path
