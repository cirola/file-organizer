"""Fixtures compartidas para los tests."""

from __future__ import annotations

from pathlib import Path

import pytest


@pytest.fixture
def sample_dir(tmp_path: Path) -> Path:
    """Carpeta con archivos de varios tipos para probar la organización."""
    (tmp_path / "foto.jpg").write_bytes(b"imagen")
    (tmp_path / "documento.pdf").write_bytes(b"pdf")
    (tmp_path / "script.py").write_text("print('hola')", encoding="utf-8")
    (tmp_path / "archivo.tar.gz").write_bytes(b"comprimido")
    (tmp_path / "desconocido.xyz").write_bytes(b"raro")
    return tmp_path
