# Local setup

Use Python 3.13.13. From the repository root in PowerShell:

```powershell
python -m venv .venv
.\.venv\Scripts\python -m pip download --dest wheelhouse --only-binary=:all: -r requirements-dev.lock
.\.venv\Scripts\python -m pip install --no-index --find-links wheelhouse --no-deps -r requirements-dev.lock
.\.venv\Scripts\python -m pip check
$env:PYTHONPATH = (Join-Path (Get-Location) 'src')
.\.venv\Scripts\python -m prism validate --public examples/dev/public.jsonl --private examples/dev/private.jsonl
.\.venv\Scripts\python -m pytest -q
.\.venv\Scripts\python -m prism smoke --backend mock
git config --local core.hooksPath .githooks
```

Use `.venv/bin/python` and `export PYTHONPATH="$PWD/src"` on POSIX. For a
fully offline install, prepare the wheelhouse on an authorized machine with
the same platform and Python version, and start with the install command.
The download step fetches public dependencies. Validation, hooks, tests
and smoke run offline. Enable hooks only after reviewing their code.

A dependency-free smoke run uses the repository source and Python standard
library. The unittest runner can also check the smoke and the synthetic pair
join while the wheelhouse is being prepared. Draft 2020-12 validation requires
the lock.

```powershell
$env:PYTHONPATH = (Join-Path (Get-Location) 'src')
.\.venv\Scripts\python -m unittest discover -s tests -v
.\.venv\Scripts\python -m prism smoke --backend mock
```
