"""Tests de l'executable PyInstaller (ignores si `dist/` n'a pas ete construit).

L'executable est fenetre (`--windowed`) : il n'a pas de console, donc le resultat
du controle `--selftest` se lit uniquement par le code de sortie.
"""
import shutil
import subprocess
from pathlib import Path

import pytest

RACINE = Path(__file__).resolve().parents[1]
DOSSIER_EXE = RACINE / "dist" / "SatisfactionSupportIT"
EXE = DOSSIER_EXE / "SatisfactionSupportIT.exe"
DELAI = 120

pytestmark = pytest.mark.skipif(not EXE.exists(), reason="Executable absent : lancer .\\build_exe.ps1")


def test_selftest_exe():
    res = subprocess.run([str(EXE), "--selftest"], timeout=DELAI)
    assert res.returncode == 0


def test_selftest_exe_autre_repertoire(tmp_path):
    res = subprocess.run([str(EXE), "--selftest"], cwd=tmp_path, timeout=DELAI)
    assert res.returncode == 0


def test_selftest_exe_copie_hors_depot(tmp_path):
    copie = tmp_path / "copie"
    shutil.copytree(DOSSIER_EXE, copie)
    res = subprocess.run([str(copie / EXE.name), "--selftest"], cwd=tmp_path, timeout=DELAI)
    assert res.returncode == 0
