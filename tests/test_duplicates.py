"""Tests de detección y manejo de duplicados."""

from __future__ import annotations

import os
from pathlib import Path

from file_organizer.config import Config
from file_organizer.duplicates import (
    collect_files,
    file_hash,
    find_duplicates,
    reclaimable_bytes,
    resolve_duplicates,
)


def _make_pair(folder: Path, content: bytes = b"contenido duplicado") -> tuple[Path, Path]:
    """Crea dos archivos idénticos; el primero queda más viejo que el segundo."""
    old = folder / "viejo.txt"
    new = folder / "nuevo.txt"
    old.write_bytes(content)
    new.write_bytes(content)
    os.utime(old, (1, 1))  # marca 'old' como mucho más antiguo
    return old, new


def test_file_hash_matches_for_identical_content(tmp_path: Path) -> None:
    a = tmp_path / "a.bin"
    b = tmp_path / "b.bin"
    a.write_bytes(b"mismo")
    b.write_bytes(b"mismo")
    assert file_hash(a) == file_hash(b)


def test_find_duplicates_groups_identical_files(tmp_path: Path) -> None:
    (tmp_path / "a.txt").write_text("igual", encoding="utf-8")
    (tmp_path / "b.txt").write_text("igual", encoding="utf-8")
    (tmp_path / "c.txt").write_text("distinto", encoding="utf-8")
    groups = find_duplicates(collect_files(tmp_path))
    assert len(groups) == 1
    names = {p.name for p in next(iter(groups.values()))}
    assert names == {"a.txt", "b.txt"}


def test_resolve_delete_keeps_newest(tmp_path: Path) -> None:
    old, new = _make_pair(tmp_path)
    groups = find_duplicates(collect_files(tmp_path))
    outcome = resolve_duplicates(groups, "delete", folder=tmp_path, config=Config())
    assert new.exists()
    assert not old.exists()
    assert old in outcome.removed
    assert outcome.freed_bytes > 0


def test_resolve_move_sends_to_duplicates_folder(tmp_path: Path) -> None:
    old, new = _make_pair(tmp_path)
    groups = find_duplicates(collect_files(tmp_path))
    outcome = resolve_duplicates(groups, "move", folder=tmp_path, config=Config())
    assert new.exists()
    assert not old.exists()
    assert (tmp_path / "Duplicados").is_dir()
    assert len(outcome.moved) == 1


def test_dry_run_leaves_files_untouched(tmp_path: Path) -> None:
    old, new = _make_pair(tmp_path)
    groups = find_duplicates(collect_files(tmp_path))
    resolve_duplicates(groups, "delete", folder=tmp_path, config=Config(), dry_run=True)
    assert old.exists()
    assert new.exists()


def test_reclaimable_bytes(tmp_path: Path) -> None:
    _make_pair(tmp_path, content=b"x" * 100)
    groups = find_duplicates(collect_files(tmp_path))
    assert reclaimable_bytes(groups) == 100
