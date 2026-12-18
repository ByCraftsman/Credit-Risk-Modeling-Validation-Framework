"""Check that the project is usable from outside the repository."""

import subprocess
import sys
from pathlib import Path


def test_import_outside_repository(tmp_path: Path) -> None:
    """Import in a fresh interpreter without the working directory or PYTHONPATH."""
    subprocess.run(
        [sys.executable, "-I", "-c", "import credit_risk"],
        cwd=tmp_path,
        check=True,
    )