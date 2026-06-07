"""Interfaz de línea de comandos construida con Typer + Rich."""

from __future__ import annotations

from pathlib import Path
from typing import Dict, List, Optional

import typer
from rich.console import Console
from rich.progress import (
    BarColumn,
    MofNCompleteColumn,
    Progress,
    SpinnerColumn,
    TextColumn,
    TimeElapsedColumn,
)
from rich.prompt import Confirm, Prompt
from rich.table import Table

from . import duplicates as dup
from . import watcher
from .config import Config, load_config
from .organizer import OrganizeResult
from .organizer import organize as run_organize
from .organizer import scan_files
from .reporter import build_report, save_report
from .utils import human_size

app = typer.Typer(
    add_completion=False,
    no_args_is_help=True,
    help="Organizá tus archivos automáticamente por tipo.",
)

# Estado global poblado por el callback principal.
_state: Dict[str, object] = {
    "console": Console(),
    "config": Config(),
    "verbose": False,
}


def console() -> Console:
    return _state["console"]  # type: ignore[return-value]


def config() -> Config:
    return _state["config"]  # type: ignore[return-value]


def is_verbose() -> bool:
    return bool(_state["verbose"])


@app.callback()
def main(
    verbose: bool = typer.Option(False, "--verbose", "-v", help="Mostrar más detalle."),
    no_color: bool = typer.Option(False, "--no-color", help="Salida sin colores (para pipes)."),
    config_path: Optional[Path] = typer.Option(
        None, "--config", help="Ruta a un archivo de configuración JSON."
    ),
) -> None:
    """Opciones globales comunes a todos los comandos."""
    _state["console"] = Console(no_color=no_color, highlight=False)
    _state["verbose"] = verbose
    _state["config"] = load_config(config_path)


def resolve_folder(path: Optional[Path]) -> Path:
    """Resuelve y valida la carpeta objetivo (por defecto ~/Downloads)."""
    folder = (path or Path.home() / "Downloads").expanduser()
    if not folder.exists():
        console().print(f"[red]La carpeta no existe:[/] {folder}")
        raise typer.Exit(1)
    if not folder.is_dir():
        console().print(f"[red]No es una carpeta:[/] {folder}")
        raise typer.Exit(1)
    return folder.resolve()


def _progress(description: str, total: int) -> Progress:
    return Progress(
        SpinnerColumn(),
        TextColumn("[progress.description]{task.description}"),
        BarColumn(),
        MofNCompleteColumn(),
        TimeElapsedColumn(),
        console=console(),
        transient=True,
    )


def _render_organize_result(result: OrganizeResult) -> None:
    if not result.moves and not result.errors:
        console().print("[yellow]No se movió ningún archivo.[/]")
        return
    if result.moves:
        table = Table(title="Archivos organizados")
        table.add_column("Categoría", style="cyan")
        table.add_column("Archivos", justify="right")
        for category, count in sorted(
            result.by_category().items(), key=lambda item: item[1], reverse=True
        ):
            table.add_row(category, str(count))
        console().print(table)
        console().print(
            f"Total: [bold]{len(result.moves)}[/] archivos · "
            f"{human_size(result.total_bytes)}"
        )
        if is_verbose():
            for move in result.moves:
                console().print(
                    f"  [dim]{move.source.name}[/] → {move.category}/{move.dest.name}"
                )
    for path, error in result.errors:
        console().print(f"[red]Error[/] {path.name}: {error}")


@app.command()
def organize(
    path: Optional[Path] = typer.Argument(
        None, help="Carpeta a organizar (por defecto ~/Downloads)."
    ),
    dry_run: bool = typer.Option(False, "--dry-run", help="Mostrar qué haría sin mover nada."),
    no_report: bool = typer.Option(False, "--no-report", help="No generar el reporte Markdown."),
) -> None:
    """Organiza los archivos de una carpeta en subcarpetas por tipo."""
    folder = resolve_folder(path)
    cfg = config()
    files = scan_files(folder, cfg)
    if not files:
        console().print(f"[yellow]No hay archivos para organizar en[/] {folder}")
        return
    if dry_run:
        console().print("[bold cyan]DRY RUN[/] — no se moverá ningún archivo.\n")

    with _progress("Organizando", len(files)) as progress:
        task = progress.add_task("Organizando", total=len(files))
        result = run_organize(
            folder, cfg, dry_run=dry_run, progress=lambda n: progress.advance(task, n)
        )

    _render_organize_result(result)

    if not dry_run and not no_report and result.moves:
        report = save_report(folder, build_report(folder, organize_result=result))
        console().print(f"\n[green]Reporte guardado en[/] {report}")


def _render_duplicates(groups: Dict[str, List[Path]]) -> None:
    table = Table(title="Duplicados encontrados")
    table.add_column("#", justify="right")
    table.add_column("Hash", style="dim")
    table.add_column("Archivos")
    table.add_column("Tamaño", justify="right")
    for index, (digest, paths) in enumerate(groups.items(), start=1):
        try:
            size = human_size(paths[0].stat().st_size)
        except OSError:
            size = "?"
        names = "\n".join(str(p) for p in paths)
        table.add_row(str(index), digest[:8], names, size)
    console().print(table)


@app.command()
def duplicates(
    path: Optional[Path] = typer.Argument(None, help="Carpeta a analizar (por defecto ~/Downloads)."),
    dry_run: bool = typer.Option(False, "--dry-run", help="Mostrar qué haría sin tocar archivos."),
    action: Optional[str] = typer.Option(
        None, "--action", "-a", help="Acción no interactiva: delete | move | list."
    ),
) -> None:
    """Busca duplicados por hash MD5 y permite eliminarlos o moverlos."""
    folder = resolve_folder(path)
    cfg = config()
    files = dup.collect_files(folder, recursive=True)

    with _progress("Calculando hashes", len(files)) as progress:
        task = progress.add_task("Calculando hashes", total=len(files))
        groups = dup.find_duplicates(files, progress=lambda n: progress.advance(task, n))

    if not groups:
        console().print("[green]✓ No se encontraron duplicados.[/]")
        return

    _render_duplicates(groups)
    extra = sum(len(paths) - 1 for paths in groups.values())
    console().print(
        f"\n{len(groups)} grupos · {extra} archivos duplicados · "
        f"{human_size(dup.reclaimable_bytes(groups))} recuperables\n"
    )

    if action is None:
        console().print(
            "¿Qué querés hacer?\n"
            "  [bold]a[/]) Eliminar duplicados (mantener el más reciente)\n"
            "  [bold]b[/]) Mover duplicados a 'Duplicados/'\n"
            "  [bold]c[/]) Solo listar"
        )
        choice = Prompt.ask("Elegí", choices=["a", "b", "c"], default="c")
        action = {"a": "delete", "b": "move", "c": "list"}[choice]

    action = action.lower()
    if action in ("list", "c"):
        return
    if action not in ("delete", "move"):
        console().print(f"[red]Acción desconocida:[/] {action}")
        raise typer.Exit(1)

    if action == "delete" and not dry_run:
        if not Confirm.ask(
            f"[red]¿Eliminar {extra} archivos duplicados?[/]", default=False
        ):
            console().print("Cancelado.")
            return

    outcome = dup.resolve_duplicates(
        groups, action, folder=folder, config=cfg, dry_run=dry_run
    )
    if dry_run:
        console().print("[cyan]DRY RUN[/] — no se modificó ningún archivo.")
    if outcome.removed:
        console().print(f"[green]Eliminados:[/] {len(outcome.removed)}")
    if outcome.moved:
        console().print(f"[green]Movidos a {cfg.duplicates_dir}/:[/] {len(outcome.moved)}")
    console().print(f"Espacio liberado: [bold]{human_size(outcome.freed_bytes)}[/]")
    for path, error in outcome.errors:
        console().print(f"[red]Error[/] {path}: {error}")


@app.command()
def watch(
    path: Optional[Path] = typer.Argument(None, help="Carpeta a monitorear (por defecto ~/Downloads)."),
    dry_run: bool = typer.Option(False, "--dry-run", help="Mostrar qué haría sin mover nada."),
) -> None:
    """Monitorea la carpeta y organiza cada archivo nuevo automáticamente."""
    folder = resolve_folder(path)
    watcher.watch(folder, config(), console(), dry_run=dry_run)


@app.command()
def stats(
    path: Optional[Path] = typer.Argument(None, help="Carpeta a analizar (por defecto ~/Downloads)."),
) -> None:
    """Muestra estadísticas de la carpeta agrupadas por categoría."""
    folder = resolve_folder(path)
    cfg = config()
    files = dup.collect_files(folder, recursive=True)
    if not files:
        console().print(f"[yellow]La carpeta está vacía:[/] {folder}")
        return

    counts: Dict[str, int] = {}
    sizes: Dict[str, int] = {}
    total = 0
    for file in files:
        category = cfg.category_for(file.name)
        try:
            size = file.stat().st_size
        except OSError:
            size = 0
        counts[category] = counts.get(category, 0) + 1
        sizes[category] = sizes.get(category, 0) + size
        total += size

    table = Table(title=f"Estadísticas de {folder.name}")
    table.add_column("Categoría", style="cyan")
    table.add_column("Archivos", justify="right")
    table.add_column("Tamaño", justify="right")
    for category in sorted(counts, key=lambda c: sizes[c], reverse=True):
        table.add_row(category, str(counts[category]), human_size(sizes[category]))
    table.add_section()
    table.add_row("[bold]Total[/]", f"[bold]{len(files)}[/]", f"[bold]{human_size(total)}[/]")
    console().print(table)


def run() -> None:
    """Punto de entrada para el script de consola."""
    app()


if __name__ == "__main__":
    run()
