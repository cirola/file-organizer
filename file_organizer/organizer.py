"""Lógica de organización: escaneo, planificación y movimiento de archivos."""

from __future__ import annotations

import shutil
from dataclasses import dataclass, field
from pathlib import Path
from typing import Callable, Dict, FrozenSet, List, Optional, Set, Tuple

from .config import Config

ProgressCallback = Callable[[int], None]


@dataclass
class Move:
    """Representa el movimiento (real o planificado) de un archivo."""

    source: Path
    dest: Path
    category: str
    size: int = 0


@dataclass
class OrganizeResult:
    """Resultado de una operación de organización."""

    moves: List[Move] = field(default_factory=list)
    skipped: List[Path] = field(default_factory=list)
    errors: List[Tuple[Path, str]] = field(default_factory=list)
    dry_run: bool = False

    @property
    def total_bytes(self) -> int:
        return sum(move.size for move in self.moves)

    def by_category(self) -> Dict[str, int]:
        """Cantidad de archivos movidos por categoría."""
        counts: Dict[str, int] = {}
        for move in self.moves:
            counts[move.category] = counts.get(move.category, 0) + 1
        return counts


def scan_files(folder: Path, config: Config) -> List[Path]:
    """Devuelve los archivos del primer nivel a organizar.

    No entra en subcarpetas (no mueve lo que ya está organizado), ignora
    archivos ocultos y los reportes generados por la herramienta.
    """
    files: List[Path] = []
    for entry in sorted(folder.iterdir(), key=lambda p: p.name.lower()):
        if entry.is_dir():
            continue
        if entry.name.startswith("."):
            continue
        if entry.name.startswith("reporte-") and entry.suffix == ".md":
            continue
        files.append(entry)
    return files


def unique_path(dest: Path, planned: FrozenSet[Path] = frozenset()) -> Path:
    """Devuelve una ruta libre, agregando ``_1``, ``_2``… si hay colisión."""
    if not dest.exists() and dest not in planned:
        return dest
    stem, suffix, parent = dest.stem, dest.suffix, dest.parent
    index = 1
    while True:
        candidate = parent / f"{stem}_{index}{suffix}"
        if not candidate.exists() and candidate not in planned:
            return candidate
        index += 1


def plan_moves(folder: Path, config: Config) -> List[Move]:
    """Calcula los movimientos sin ejecutarlos."""
    moves: List[Move] = []
    planned: Set[Path] = set()
    for file in scan_files(folder, config):
        category = config.category_for(file.name)
        dest = unique_path(folder / category / file.name, frozenset(planned))
        planned.add(dest)
        try:
            size = file.stat().st_size
        except OSError:
            size = 0
        moves.append(Move(file, dest, category, size))
    return moves


def organize(
    folder: Path,
    config: Config,
    *,
    dry_run: bool = False,
    progress: Optional[ProgressCallback] = None,
) -> OrganizeResult:
    """Organiza los archivos del primer nivel de ``folder`` por categoría."""
    result = OrganizeResult(dry_run=dry_run)
    for move in plan_moves(folder, config):
        try:
            if not dry_run:
                move.dest.parent.mkdir(parents=True, exist_ok=True)
                shutil.move(str(move.source), str(move.dest))
            result.moves.append(move)
        except (OSError, shutil.Error) as exc:
            result.errors.append((move.source, str(exc)))
        finally:
            if progress is not None:
                progress(1)
    return result


def organize_file(
    path: Path,
    folder: Path,
    config: Config,
    *,
    dry_run: bool = False,
) -> Optional[Move]:
    """Organiza un único archivo (usado por el watch mode)."""
    if not path.is_file():
        return None
    category = config.category_for(path.name)
    try:
        size = path.stat().st_size
    except OSError:
        size = 0
    dest = unique_path(folder / category / path.name)
    if not dry_run:
        dest.parent.mkdir(parents=True, exist_ok=True)
        shutil.move(str(path), str(dest))
    return Move(path, dest, category, size)
