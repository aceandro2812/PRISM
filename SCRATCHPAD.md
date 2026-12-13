# PRISM implementation scratchpad

## 2026-12-13 · ownership and bootstrap

- Writable checkout is C:/Users/jatin/Documents/Codex/PRISM. The original F: directory denied creation of .git.
- Initial docs commit is 46ac44e. Read the research plan, task split and kickoff notes. Jatin assigned one implementation owner and requested a scratchpad update each turn. Use the research plan for study invariants.
- Contract commit is 7fc8d729dd19f23c3adb703c341057eed1e595bd. The v1 contract and synthetic worked pair live under contracts/v1 and examples/dev.
- Bootstrap commit is 7b8fb0c on factory/bootstrap. It added AGENTS.md, local tooling manifest, a pinned dependency lock, opt-in Git hooks and offline mock smoke.
- Python 3.13.13 is at C:/Users/jatin/AppData/Local/Programs/Python/Python313/python.exe. .venv exists in the checkout. The launcher registry did not list Python. Public PyPI direct sockets fail with WinError 10013 from this sandbox. pytest and jsonschema were unavailable locally.
- The public jCodeMunch catalog was inspected without indexing PRISM. The deployed server version and local-only storage were unverified. Use git grep and rg. Current host documentation lists start and stop hooks, while installed client behavior was unverified. Use the portable hooks.

## 2026-12-13 · core/runtime

- Runtime work started from 7b8fb0c on core/runtime. It includes one resumable loop, editor packet validator, durable generation ledger, mock adapters, optional local-only Transformers adapter, both-lock evaluator, JSON and Markdown paired reports, synthetic fixture generator, matched schedule builder, and a runnable notebook. Defaults derive generation counts from actions taken and never assume a fixed calibration call count.
- Mock integration gave Base 1/2, Fixed 2/2, Self 2/2, Guided 1/2. Guided minus Self was -50 pp. Self made 13 logical calls with two rejected proposals. Guided made 14 logical calls with two class-regression rounds. These are synthetic software checks.
- Tests cover matching round-one packets, spent invalid proposals, class regression, patience reset, crash replay, strict scoring and lock rejection before held-out access. The bad staged fixture was rejected in a temporary Git repository. Standard schema validation, the valid staged fixture path, pytest and CI await the locked wheelhouse.
- Wrote DATA_CARD.md, paper/methods.md, paper/prior_art.csv, paper/prior-art-notes.md and the release checklist. Better Harnesses, Smaller Models reports a Pro versus Flash meta-editor comparison and narrows the contribution. Prior-art appendices, code and remaining protocol citations still need a publication-stage audit.
- No sealed files, real checkpoints, credentials, inference services, publication actions or merges were used. Real model loading, template and greedy decode, CPU/CUDA real inference, swapping, local timing, fresh-session equivalence, real arm calibration and resume, held-out access and real report reproduction are unverified.
- Resume from the verification and blockers below. Use tooling/README.md and tooling/offline-deployment.md. Keep real input generation and publication gates manual.

## Verification and continuation

- Runtime implementation commit is 35f5ebe113c26665a3c76cedab7daaee0a89f6db. Accounting and scorer file boundary follow-up is 1da44e3. The local branch is core/runtime.
- In a fresh local clone, unittest discovered 14 tests and finished OK with two skips. Smoke printed two correct of two. All Colab notebook code cells executed locally using Python 3.13.13. Hosted Colab was never opened or used.
- The acceptance command python -m pytest -q returned No module named pytest. Pip verbose retry confirmed network socket denial. The two skipped tests cover Draft 2020-12 validation and the valid staged fixture. The broken synthetic fixture test passed. git diff --cached --check, git show --format= --check HEAD and compileall passed.
- The retained local mock artifacts are in runs/verification-1da44e3. Both pilot commands, both arm commands, lock-gated evaluation and JSON/Markdown reports ran successfully across the mock verification runs. Independent recount matched scored rows, logical calls, all rejected proposals and invalid proposals. Self rejected two invalid proposals. Guided rejected two valid proposals for class regressions.
- Before real work, obtain the approved wheelhouse and read-only snapshots. Verify the lock and hooks on a fresh checkout. Complete the model-backend/device smoke checks and the deployment-host environment lock. Then profile disposable batches and use paper/methods.md to freeze the real config. Keep the sealed generation and release gates per Jatin's instructions.

## 2026-12-13 ? restored to the project workspace

- The active checkout location is now F:/Projects/PRISM. Restored and verified 52 tracked files from source commit 39d6408. Preserved all three existing documents, including the differing local research plan.
- Git metadata remains read-only to this session. A local fetch could not open a pack temporary file. The project files are present and untracked in the initialized repository. The source branch history is still intact in the previous checkout.
- Ran unittest from F:/Projects/PRISM with Python 3.13.13. Fourteen tests were discovered, twelve passed and two dependency-backed checks were skipped. Mock smoke returned two correct out of two in the restored workspace.

## Current-workspace commit attempt

- Re-read docs/PRISM-Research-Plan.md from F:/Projects/PRISM. This checkout is the only active workspace.
- Attempted git add -A from the project root. Git failed with permission denied on .git/index.lock before staging or committing. The working files remain in place.
