# PRISM · Software factory and task split
**Sprint 13–20 December 2026 IST · Protocol v2 · Jatin Iyer**

Read PRISM-Research-Plan.md for the experiment and PRISM-Agent-Prompts.md for kickoff messages. This is a build specification. No tools have been installed and no jobs have been dispatched.

## Work board

| ID | Owner | Depends on | Deliverable and acceptance |
|---|---|---|---|
| F01 | Jatin | — | Create private repo, place three docs at root, assign branches and approve permitted compute. Keep test gold outside shared development workspaces. |
| F02 | Codex | F01 | On factory/bootstrap create AGENTS.md, shared contracts, mock backend, task runner, hooks and CI. Fresh clone runs offline checks. |
| F03 | Grok | F01 | On paper/review deliver prior_art.csv with verified sections and competing ablations. Flag novelty collisions to Jatin. |
| F04 | ChatGPT | F03 | Deliver paper/methods.md and freeze checklist. Resolve any contradictions with Jatin before real runs. |
| F05 | Antigravity | F02 contract | On data/fixtures build fixtures/, fixture_tests/, DATA_CARD.md and independent gold generator. Validate both error classes and split isolation. Transfer sealed material to Jatin. |
| F06 | Codex | F02 | On core/runtime implement src/prism/, tests/, notebooks/, environment lock, reporting and resume. Mock runs must show both acceptance and rejection paths. |
| F07 | Antigravity | F05, F06 | Review integration from a clean worktree. File discrepancies in qa/ without modifying runtime. Confirm no gold reaches editor. |
| F08 | Jatin | F04, F07 | Run development timing, freeze config and hashes, then execute Self and Guided separately. Save both locks before opening the test set. |
| F09 | Codex + Jatin | F08 | Generate tables offline. Jatin checks counts independently and reproduces report from raw outputs. |
| F10 | ChatGPT + Grok | F09 | ChatGPT drafts manuscript. Grok returns independent claim audit. Jatin resolves discrepancies and approves final text. |
| F11 | Jatin | F10 | Verify licensing, redaction, DOI metadata and artifact completeness. Manually release preprint if ready. |

Jatin moves tickets through Ready → Active → Review → Accepted. One writer per path. Codex owns shared interfaces after Jatin approves the initial version. Request schema changes in a ticket and rerun both suites. No agent merges its own work. Jatin moves handoffs between apps if they lack shared access.

## Factory setup

1. **Skills.** Review [Matt Pocock’s skills](https://github.com/mattpocock/skills) at a pinned commit. Select grill-me for unresolved requirements, tdd for vertical test-first slices and improve-codebase-architecture for final review if present. Check actual names and user-invocation requirements. Record paths, revision and license in tooling/manifest.md. Use host-supported project skills or equivalent written checklists. Avoid bulk installation and unrelated global configuration.
2. **MCP.** Review [jCodeMunch](https://github.com/jgravelle/jcodemunch-mcp/blob/main/QUICKSTART.md) and pin a compatible version. Configure separately for each supported client. Index a clean source-only staging folder with index_folder, search symbols, then retrieve only relevant definitions using the exposed tool list. Verify on a known function. Refresh after merges. Exclude secrets, raw traces, weights, held-out data and private directories. Fallback to local Git search. Optional GitHub MCP for read-only issues and diffs if already connected. Never give tool access to experimental editors.
3. **Hooks.** Codex implements portable scripts under tools/ and versioned .githooks/. Opt in per clone with git config --local core.hooksPath .githooks after review. Pre-commit checks staged secrets, forbidden data, formatting and contracts. Pre-push runs offline unit and mock integration checks. Failure returns nonzero and a remediation message. Test a deliberately broken fixture and a valid one in a temporary repo. CI repeats checks independently. No model downloads or network-dependent inference in hooks.
4. **Host adapters.** Consult [Codex](https://developers.openai.com/codex/) and [Antigravity](https://antigravity.google/docs/learn/how-agents-work/) for the installed version. If supported, use session-start to read the ticket and stop hooks to summarize tests and uncommitted changes. Portable Git hooks and CI cover missing host features. Keep secrets outside version control. Report actual capabilities and any fallback.
5. **Reproducibility.** CI uses the locked environment and mock models. Each run writes an append-only event log with experiment ID, commit, config hash, model and editor revisions, seed, condition, round, case ID, prompt hash, output, tokens, timings, cache status and decision. Public reports contain sanitized paths only.

## Shared contracts and acceptance commands

Codex should implement these interfaces. They are targets for the first build.

- Public case JSONL fields are case_id, pair_id, split, domain, template_id, request, schema, failed_call and error. Private scorer fields are case_id, failure_class and gold_actions. Include a versioned JSON Schema and example pair.
- Editor interface takes incumbent and a calibration packet. It returns raw text. A separate validator extracts a suffix or rejection code. Only the scorer can open gold files.
- Implement python -m prism with validate, smoke, pilot, calibrate, evaluate and report subcommands. Support --config, --resume for long jobs and --arm self or --arm guided for calibration. Evaluate must refuse missing or mismatched locks.
- Acceptance sequence runs python -m pytest -q followed by python -m prism smoke --backend mock. A clean mock run and interrupted/resumed run produce identical scored records. Real runs reject mock artifacts.
- Handoff format includes ticket, commit, changed paths, exact checks and results, artifacts, blockers, next owner and any unverified claims.

## Calendar and fallback

| IST | Exit gate |
|---|---|
| Sun 13 | F01, kickoff F02 and F03, circulate schema proposal |
| Mon 14 | F02 and F03 complete, F04–F06 underway |
| Tue 15 | Integration, mock resume, F07 and real development timings |
| Wed 16 | Freeze then calibrate both editors on primary target |
| Thu 17 | Verify locks and evaluate held-out cases |
| Fri 18 | Reproduce tables and draft manuscript |
| Sat 19 | Independent claim audit and release rehearsal |
| Sun 20 | Jatin releases verified materials and checks links |

Cut optional targets before cutting controls. If timing is tight, use the fallback checkpoint pair and smaller test set before freeze. If integrity checks fail, publish only a clearly labeled protocol or feasibility report. Free-tier limits never justify fabricated results or spending money.
