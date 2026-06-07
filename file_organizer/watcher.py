"""Watch mode: monitorea una carpeta y organiza archivos nuevos."""

from __future__ import annotations

import time
from pathlib import Path

from rich.console import Console
from watchdog.events import FileSystemEvent, FileSystemEventHandler
from watchdog.observers import Observer

from .config import Config
from .organizer import organize_file

# Sufijos de descargas en progreso que conviene ignorar hasta que terminen.
_IGNORED_SUFFIXES = {".crdownload", ".part", ".tmp", ".download", ".partial"}


class _OrganizeHandler(FileSystemEventHandler):
    """Organiza cada archivo nuevo del primer nivel de la carpeta."""

    def __init__(
        self,
        folder: Path,
        config: Config,
        console: Console,
        *,
        dry_run: bool = False,
    ) -> None:
        self.folder = folder
        self.config = config
        self.console = console
        self.dry_run = dry_run

    def on_created(self, event: FileSystemEvent) -> None:
        if not event.is_directory:
            self._handle(Path(event.src_path))

    def on_moved(self, event: FileSystemEvent) -> None:
        # Muchos navegadores renombran el archivo final desde un temporal.
        if not event.is_directory:
            self._handle(Path(event.dest_path))

    def _handle(self, path: Path) -> None:
        if path.parent != self.folder:
            return
        if path.name.startswith("."):
            return
        if path.suffix.lower() in _IGNORED_SUFFIXES:
            return
        if path.name.startswith("reporte-") and path.suffix == ".md":
            return
        if not _wait_until_stable(path):
            return
        try:
            move = organize_file(path, self.folder, self.config, dry_run=self.dry_run)
        except OSError as exc:
            self.console.print(f"[red]Error[/] {path.name}: {exc}")
            return
        if move is not None:
            prefix = "[cyan][dry-run][/] " if self.dry_run else ""
            self.console.print(
                f"{prefix}[green]→[/] {move.source.name} → "
                f"{move.category}/{move.dest.name}"
            )


def _wait_until_stable(path: Path, timeout: float = 15.0, interval: float = 0.4) -> bool:
    """Espera a que el tamaño del archivo deje de cambiar (descarga terminada)."""
    previous = -1
    waited = 0.0
    while waited < timeout:
        try:
            size = path.stat().st_size
        except OSError:
            return False
        if size == previous:
            return True
        previous = size
        time.sleep(interval)
        waited += interval
    return path.exists()


def watch(
    folder: Path,
    config: Config,
    console: Console,
    *,
    dry_run: bool = False,
) -> None:
    """Inicia el monitoreo continuo hasta recibir Ctrl+C."""
    handler = _OrganizeHandler(folder, config, console, dry_run=dry_run)
    observer = Observer()
    observer.schedule(handler, str(folder), recursive=False)
    observer.start()
    console.print(
        f"[bold green]Watch mode[/] activo en [bold]{folder}[/]. "
        "Presioná Ctrl+C para salir."
    )
    try:
        while observer.is_alive():
            observer.join(1)
    except KeyboardInterrupt:
        console.print("\nDeteniendo watch mode…")
    finally:
        observer.stop()
        observer.join()
