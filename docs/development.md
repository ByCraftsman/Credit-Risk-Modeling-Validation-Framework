# Development environment

This guide covers the Windows setup used for [Phase 0](project_specification.md).
The goal is to import the same local `credit_risk` package from Anaconda Prompt
and Spyder, then run the installation test from the repository root.

## 1. Create the environment once

Open Anaconda Prompt. Use Conda to create a dedicated environment with Python,
pip and a kernel compatible with Spyder 6.1.5.

```bat
conda create -n credit-risk python=3.13 pip "spyder-kernels>=3.1.5,<3.2.0"
conda activate credit-risk
python -c "import sys; print(sys.executable)"
```

For an existing environment, skip the creation command. The interpreter
path should end in `envs\credit-risk\python.exe`. If you use another Spyder
version, check its kernel requirements. Terminal-only users can omit
`spyder-kernels`.

## 2. Install from the repository root

Change to the directory containing `pyproject.toml`. With `credit-risk` active, run

```bat
python -m pip install -e ".[dev]"
python -m pip show credit-risk-modeling-validation-framework
python -m pip check
```

The editable project location should match the current checkout. The
`dev` extra installs pytest. Expect `No broken requirements found.` from pip.
Rerun the install command after changing dependencies or package metadata.
Ordinary Python source edits take effect in a fresh interpreter.

## 3. Verify the installation

```bat
python -I -c "import credit_risk; print(credit_risk.__file__)"
python -m pytest -v
```

Check that the path ends in `src\credit_risk\__init__.py` **inside this checkout**.
Pytest reads its settings from `pyproject.toml` and collects tests from `tests/`.
The Phase 0 test starts a fresh interpreter in a temporary directory. Isolated
mode excludes the working directory, user site and PYTHONPATH from import
resolution. The test checks importability. Inspecting the path also helps
detect an installation pointing to a different checkout.

## 4. Connect Spyder

1. Launch the existing Spyder installation from Anaconda Navigator in `base`.
2. Select **Consoles → New console in environment → credit-risk**. If the
   environment is missing, restart Spyder and check the list again.
3. Restart the project kernel if it was open during installation.
4. Set the working directory to the repository root for relative file paths.
   Run the following in the project console.

```python
import sys
from pathlib import Path

import credit_risk

print(sys.executable)
print(credit_risk.__file__)
print(Path.cwd())
```

The first two paths should match the terminal checks. The working directory
controls relative file paths and can change independently of the interpreter.

## 5. Phase 0 verification record

| Component | Observed on Windows 11, 64-bit |
| --- | --- |
| Conda environment | `credit-risk`, defaults channel |
| Python / pip | 3.13.18 / 26.2.2 |
| Spyder / spyder-kernels | 6.1.5 / 3.1.7 |
| Installed distribution | `credit-risk-modeling-validation-framework` 0.1.0.dev0, editable |
| pytest / pluggy | 9.2.0 / 1.7.0 |
| Dependency check | No broken requirements found |
| Import paths | Anaconda Prompt and Spyder resolved the same source file |
| Installation test | `tests/test_installation.py::test_import_outside_repository` passed |

The table records one working environment. Version ranges can resolve to
different patch releases. No credit model was evaluated in this check.

## 6. Before committing

- Keep reusable code under `src/credit_risk/` and tests under `tests/`.
  Add runtime dependencies to `pyproject.toml` when the code first uses them.
- Run `python -m pytest -v` and review `git status --short --untracked-files=all`.
- Stage the intended files explicitly. Inspect `git diff --cached` for
  credentials, personal paths, restricted data and unintended changes.
  Review any reference datasets and reports before sharing them.
