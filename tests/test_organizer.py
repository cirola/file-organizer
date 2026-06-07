"""Tests de la lógica de organización."""

from __future__ import annotations

from pathlib import Path

from file_organizer.config import Config
from file_organizer.organizer import organize, plan_moves, scan_files


def test_category_for_mapping() -> None:
    cfg = Config()
    assert cfg.category_for("a.jpg") == "Imágenes"
    assert cfg.category_for("A.PDF") == "Documentos"
    assert cfg.category_for("video.mp4") == "Videos"
    assert cfg.category_for("song.mp3") == "Audio"
    assert cfg.category_for("app.py") == "Código"
    # La extensión compuesta gana sobre la simple.
    assert cfg.category_for("backup.tar.gz") == "Comprimidos"
    assert cfg.category_for("misterio.xyz") == "Otros"


def test_organize_moves_to_correct_folders(sample_dir: Path) -> None:
    result = organize(sample_dir, Config())
    assert (sample_dir / "Imágenes" / "foto.jpg").exists()
    assert (sample_dir / "Documentos" / "documento.pdf").exists()
    assert (sample_dir / "Código" / "script.py").exists()
    assert (sample_dir / "Comprimidos" / "archivo.tar.gz").exists()
    assert (sample_dir / "Otros" / "desconocido.xyz").exists()
    assert len(result.moves) == 5
    assert result.errors == []


def test_dry_run_moves_nothing(sample_dir: Path) -> None:
    result = organize(sample_dir, Config(), dry_run=True)
    assert not (sample_dir / "Imágenes").exists()
    assert (sample_dir / "foto.jpg").exists()
    # Planifica los movimientos aunque no los ejecute.
    assert len(result.moves) == 5
    assert result.dry_run is True


def test_skips_already_organized_subfolders(sample_dir: Path) -> None:
    organize(sample_dir, Config())
    # En una segunda corrida no queda nada suelto en el primer nivel.
    again = organize(sample_dir, Config())
    assert again.moves == []


def test_scan_ignores_hidden_and_reports(tmp_path: Path) -> None:
    (tmp_path / ".oculto").write_text("x", encoding="utf-8")
    (tmp_path / "reporte-2026-06-07.md").write_text("x", encoding="utf-8")
    (tmp_path / "real.txt").write_text("x", encoding="utf-8")
    files = scan_files(tmp_path, Config())
    assert [f.name for f in files] == ["real.txt"]


def test_collision_renaming(tmp_path: Path) -> None:
    (tmp_path / "Documentos").mkdir()
    (tmp_path / "Documentos" / "a.txt").write_text("existente", encoding="utf-8")
    (tmp_path / "a.txt").write_text("nuevo", encoding="utf-8")
    organize(tmp_path, Config())
    assert (tmp_path / "Documentos" / "a.txt").exists()
    assert (tmp_path / "Documentos" / "a_1.txt").exists()


def test_plan_moves_does_not_touch_disk(sample_dir: Path) -> None:
    moves = plan_moves(sample_dir, Config())
    assert len(moves) == 5
    # Nada se movió todavía.
    assert (sample_dir / "foto.jpg").exists()
