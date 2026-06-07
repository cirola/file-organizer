"""Detección y manejo de archivos duplicados mediante hash MD5."""

from __future__ import annotations

import hashlib
import shutil
from collections import defaultdict
from dataclasses import dataclass, field
from pathlib import Path
from typing import Callable, Dict, List, Optional, Tuple

from .config import Config
from .organizer import unique_path

ProgressCallback = Callable[[int], None]


@dataclass
class DuplicateOutcome:
    """Resultado de resolver duplicados."""

    removed: List[Path] = field(default_factory=list)
    moved: List[Tuple[Path, Path]] = field(default_factory=list)
    freed_bytes: int = 0
    errors: List[Tuple[Path, str]] = field(default_factory=list)


def file_hash(path: Path, algorithm: str = "md5", chunk_size: int = 65536) -> str:
    """Calcula el hash de un archivo leyéndolo por bloques."""
    digest = hashlib.new(algorithm)
    with path.open("rb") as handle:
        for chunk in iter(lambda: handle.read(chunk_size), b""):
            digest.update(chunk)
    return digest.hexdigest()


def collect_files(folder: Path, *, recursive: bool = True) -> List[Path]:
    """Lista los archivos de una carpeta (ignora ocultos)."""
    iterator = folder.rglob("*") if recursive else folder.iterdir()
    return [
        entry
        for entry in iterator
        if entry.is_file() and not entry.name.startswith(".")
    ]


def find_duplicates(
    files: List[Path],
    *,
    progress: Optional[ProgressCallback] = None,
) -> Dict[str, List[Path]]:
    """Agrupa los archivos por hash y devuelve solo los grupos con duplicados."""
    hashes: Dict[str, List[Path]] = defaultdict(list)
    for file in files:
        try:
            digest = file_hash(file)
        except OSError:
            continue
        finally:
            if progress is not None:
                progress(1)
        hashes[digest].append(file)
    return {digest: paths for digest, paths in hashes.items() if len(paths) > 1}


def reclaimable_bytes(groups: Dict[str, List[Path]]) -> int:
    """Espacio recuperable si se deja un solo archivo por grupo."""
    total = 0
    for paths in groups.values():
        for path in paths[1:]:
            try:
                total += path.stat().st_size
            except OSError:
                pass
    return total


def resolve_duplicates(
    groups: Dict[str, List[Path]],
    action: str,
    *,
    folder: Path,
    config: Config,
    dry_run: bool = False,
) -> DuplicateOutcome:
    """Aplica una acción sobre los duplicados, conservando el más reciente.

    ``action`` puede ser ``"delete"`` (eliminar) o ``"move"`` (mover a la
    carpeta de duplicados). Cualquier otro valor no realiza cambios.
    """
    outcome = DuplicateOutcome()
    duplicates_dir = folder / config.duplicates_dir
    for paths in groups.values():
        ordered = sorted(paths, key=lambda p: p.stat().st_mtime, reverse=True)
        _keep, rest = ordered[0], ordered[1:]
        for path in rest:
            try:
                size = path.stat().st_size
            except OSError:
                size = 0
            try:
                if action == "delete":
                    if not dry_run:
                        path.unlink()
                    outcome.removed.append(path)
                    outcome.freed_bytes += size
                elif action == "move":
                    dest = unique_path(duplicates_dir / path.name)
                    if not dry_run:
                        dest.parent.mkdir(parents=True, exist_ok=True)
                        shutil.move(str(path), str(dest))
                    outcome.moved.append((path, dest))
                    outcome.freed_bytes += size
            except (OSError, shutil.Error) as exc:
                outcome.errors.append((path, str(exc)))
    return outcome
