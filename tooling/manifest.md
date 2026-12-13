# Development tooling manifest

- Matt Pocock's skills reference commit is
  [3cca18b368ae95cdbdebbff572ccafa662551015](https://github.com/mattpocock/skills/tree/3cca18b368ae95cdbdebbff572ccafa662551015).
  The upstream repository uses MIT. Its catalog lists requirement
  interviewing via `grill-me` and architecture review via
  `improve-codebase-architecture` as user-invoked. `tdd` is model-invoked.
  The host exposes local `.codex/skills/tdd/SKILL.md`, `grilling`,
  `codebase-design` and `code-review`. These host skills have independent
  provenance. Apply the local TDD guide through public interfaces. Use direct
  questions when a material design choice requires Jatin and a local review
  checklist when the named architecture skill is unavailable.
- jCodeMunch documentation reference is
  [v1.108.537](https://github.com/jgravelle/jcodemunch-mcp/releases/tag/v1.108.537).
  PyPI describes personal use as free under its licensing terms. The host
  exposes announce_model, jcodemunch_guide, menu, order, route and set_tool_tier.
  The menu confirmed index_folder, search_symbols and get_symbol_source.
  The installed server revision and storage location could not be verified.
  Use local `git grep` and `rg` until indexing is confirmed local and free
  of external summarization and telemetry. Stage source only in an isolated
  directory if enabling it later. Keep fixture records, gold, traces,
  weights and credentials out of the staging directory.
- Git for Windows 2.54.0.windows.1, Python 3.13.13, PowerShell 5.1,
  Codex CLI 0.177.4, Antigravity 2.9.1.0 and Antigravity IDE 2.8.0
  were identified locally. Codex CLI MCP listing failed to resolve its home.
  Host session and stop hook execution is unverified in both clients.
  Current client documentation lists SessionStart and Stop. Installed-version
  behavior is unverified. Project Git hooks and CI provide the portable
  fallback. See the [Codex hooks guide](https://developers.openai.com/codex/hooks)
  and the [Antigravity documentation](https://antigravity.google/docs/learn/how-agents-work/).
