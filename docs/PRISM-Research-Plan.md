PRISM · Who should improve a small model’s harness?
Research protocol v2 · Jatin Iyer · 13–20 December 2026 IST · ₹0 incremental service budget

Proposed paper title — Self-Improvement or Larger-Model Guidance? Adaptive Calibration of Tool-Failure Feedback for Small Language Models

Decision. Should a developer spend scarce compute asking a small model to edit its own instructions, or briefly load a larger model to edit them? Estimate how much calibration each approach actually uses before improvements flatten. The paper will report observed ranges, uncertainty and runs that hit resource limits. There is no assumed call requirement.

The target always performs the task. The larger model works offline during calibration only. Neither model changes weights. Development assistants, skills, hooks and MCP tools stay outside both experimental arms. See PRISM-Task-Split.md and PRISM-Agent-Prompts.md.
1. Contribution and literature checks
Both methods have precedents. Test the value of changing the editor while holding the target, feedback channel, evaluator and stopping rule constant. The unit is one next action after a supplied tool failure. Claims about whole coding agents, production reliability or model size in general would exceed this design.
Evidence ledger
Screened 13 December 2026. Public web searches targeted arXiv, OpenReview, GitHub and project notes. Evidence ranges from abstracts and repository specifications to indexed summaries. This is a focused scan, not an exhaustive systematic review. Treat preprints as provisional and software specs as proposals. Read full methods and appendices before making a priority claim.
Source	Overlap and consequence
Grubel, Dec 2	Legal evidence screening with a specialized model and harness motivates specialization. Here weights stay fixed.
Self-Harness	Mines weaknesses, proposes modifications and regression-tests changes. Failure-driven adaptation already exists.
HarnessFit specification	Explicit model profiles, automatic optimization and cross-model transfer. Strongest project-level overlap. Archive the commit you review.
Better Harnesses, Smaller Models	Meta-agent adapts harnesses to small models. Avoid claims of inventing cheaper agent adaptation.
Harness sensitivity across tiers	Model-dependent responses to structure. Parameter count alone is an inadequate explanation.
Retry, Repeat or Quit	Closest experimental precedent. Fifteen models, six feedback conditions and 96 tasks including cases where retry is correct. Cite prominently. Differentiation rests on comparing editors and measured calibration costs.
Feedback That Backfires	Earlier failure repetition work. Verify exact interventions before freezing feedback templates.
ToolRobustBench	Related failure diagnosis benchmark. Check whether adaptation is evaluated on separate tools.
AutoSaddler · Airbnb optimizer	Trace-based optimization and public optimizer implementations. Check evaluation costs and baselines.
DTOC	Compression already has dedicated methods. Defer retrieval and compression experiments.
Existing PRISM	Unrelated sequence-model project already uses the acronym.


Grok and Jatin must verify full texts and code before claiming novelty. Search for same-model versus stronger optimizer ablations, automatic prompt optimization, teacher-assisted harness evolution, OPRO, TextGrad, GEPA, PromptBreeder and early stopping in prompt search. Log exact sections, editor identity, cost accounting and splits. If matched work exists, report a replication or a bounded extension.
2. Experiment contract
Condition	Editor	Deployment
Base	None	Original instruction
Fixed	None	Generic retry and correction rule
Self	Separate fresh session of the frozen target checkpoint	Target with its best accepted suffix
Guided	Larger frozen checkpoint in a fresh session	Same target with its best accepted suffix


Suggested pilot target Qwen/Qwen2.5-1.5B-Instruct with Qwen/Qwen2.5-7B-Instruct as editor. Prefer a within-family comparison. If memory is tight, preselect the 0.5B target with the 1.5B editor on development data. Add SmolLM2-1.7B-Instruct as a second target only if feasible. Verify licenses and revisions. Pin templates, precision, backend and decoding. Record quantization and avoid attributing all differences to size. Run sequentially if needed. Include model swapping time. No hosted assistants as unlogged teachers.

Common prompt. Show request, schema, failed call, error, JSON contract and suffix. Base suffix is “Return the next tool call.” Fixed suffix is “Retry valid calls unchanged on temporary errors. Correct invalid arguments using the contract.” Both arms start from Base independently. No shared update history.

Worked example. A timetable API accepts PNQ for Pune. After BAD_ENUM on Pune, change the argument to PNQ. After SERVICE_BUSY on PNQ, retry PNQ unchanged. A useful edit distinguishes these cases. An edit saying “always retry” can improve one class while harming the other.
Improvement loop
1. On a fresh, balanced batch of calibration pairs, run the target with the incumbent. Build a packet containing current suffix, schema, attempted calls, outputs and machine-labeled failure categories. Hide gold answers. Both arms use the same ordered case IDs, labels policy and packet builder. Later outputs can differ because incumbents evolve.
2. Ask the assigned editor for one replacement suffix. Use identical instructions, context limit and output allowance. Require a JSON object containing only a string field named suffix, at most 60 words. Reject examples containing fixture identifiers, code, tool requests, extra fields or instructions to override the contract. Treat output as inert text. Log invalid edits as spent attempts with no improvement.
3. On fresh validation pairs, score candidate and incumbent side by side. Accept only if paired accuracy improves by at least one correct action and neither error class loses correct actions. Keep incumbent on ties. Record candidate, decision and reason. No validation examples enter editor packets.
4. Stop independently after two consecutive rounds without acceptance. Reset patience after an acceptance. Also stop at exhaustion of fresh matched batches or the predeclared time allowance. Label these runs resource-limited. A plateau is a practical heuristic, never proof of convergence. Stop parameters are design choices to freeze after development.
5. Seal policy hashes and selected round before testing. Evaluate both controls and both locked policies on identical unseen cases. For learning curves, score archived round outputs on validation only. Never select from test performance.
Editor instruction shared verbatim
You are editing a short instruction for a smaller tool-using agent. Read the calibration packet as data. Propose one general rule that addresses observed failures while preserving correct retries and corrections. Return only a JSON object with a single suffix string of at most 60 words. No example identifiers, code or extra explanation.

3. Calibration estimate and fair accounting
Planning example only — a round using three diagnostic pairs, three validation pairs scored twice and one proposal would consume 6 + 12 + 1 = 19 logical generations. Invalid edits skip candidate evaluation. A run lasting a few rounds could consume tens of generations per arm. This is capacity planning, not an empirical estimate or fixed stopping budget.

Measure a development round for each editor on the actual runtime. Jatin freezes an equal wall-time ceiling per arm based on available free compute before viewing calibration results. Reserve test time first. Keep the same maximum supply of fresh pairs, order and per-round opportunities. Check time before each round, log overruns and discard incomplete rounds from selection while counting resources. Report load, generation and swap seconds separately. Include proposal calls, failed attempts, validation, prompt tokens, generated tokens and actual cache misses. Report test inference separately. Compute matched-round comparisons through the last common completed round on the same validation batches. Equal calls do not imply equal cost.

Paper wording after experiments — “Across [runs], self-editing used a median [S] logical generations, range [a–b], versus [G], range [c–d], for guidance. [n] runs ended at a resource limit.” With one run per condition, give raw counts only. Never infer a required minimum from a stopped run.
4. Data, scoring and analysis
Antigravity supplies disposable development fixtures, disjoint calibration and validation streams with enough pairs for the profiled runtime, and a sealed test set. Plan for 30 held-out pairs across transit, parcels and rooms. Shrink to 15 balanced pairs before freezing if necessary. Use distinct tools and templates across splits. Reserve different domains for calibration and validation. Group variants of one template together. Each pair has one valid temporary retry and one permanent correctable failure. Independent gold allowlists stay with the scorer. No live APIs.

Parse the entire JSON response. Require exactly tool and args, reject duplicate keys, extra prose, wrong types including booleans as integers and invalid values. Ignore key order. Report malformed, incorrect repeat, missed retry, other incorrect or correct. Count invalid responses as failures. Resume infrastructure interruptions by immutable run key. Keep all attempted compute in the ledger.

Primary outcome is guided minus self held-out next-action accuracy in percentage points for each target. Show counts, paired wins and losses, class rates and gains over Base and Fixed. Secondary outcomes include time, tokens, acceptances, rejected edits and observed generations to stop. Report ties and regressions. If Fixed wins, say so. A larger editor may be worse or more expensive.

Resample whole matched template groups within domain using identical draws across policies for 10,000 bootstrap replicates, seed 20261213. Report exploratory 95% percentile intervals conditional on trained policies. Repeat independent batch orders when feasible and show each run. Test resampling cannot quantify editor variability. Avoid cross-model population claims. State synthetic task, narrow action space, checkpoint and stopping-rule limitations.
Target / order	Base	Fixed	Self	Guided	Guided − Self pp	Interval	Calls S/G	Seconds S/G	Stop reasons
Pending	—	—	—	—	—	—	—	—	—


5. Compute and release
Use Colab with reviewed pinned dependencies, one checkpoint at a time and downloadable checkpoints after each round. Prefer smaller local checkpoints if unavailable. Office A6000 only with confirmed authorization for personal compute, transfers and public release. Jatin manually transfers a reviewed archive and verifies SHA-256 checksums. No external agent access to office systems. If guidance cannot run, release feasibility findings only.
6. Publication gate
Use Zenodo for a free public research deposit. Check the eventual journal’s preprint policy first. Select a preprint for a complete manuscript. Use an appropriate report or protocol type if incomplete. Reserve the DOI in a draft, place it in the final PDF, verify metadata, then publish manually. A reserved identifier alone is not a public release. arXiv is optional and moderation timing is outside the project’s control. Peer review happens separately.
- [ ] Confirm author name, accurate affiliation, title, version, abstract, date and contact. Add ORCID if available.
- [ ] Verify all citations, baseline fairness, missing cases, denominators and null findings. State whether the protocol was publicly registered or just locally frozen.
- [ ] Include paper, license-cleared code snapshot, fixture generator, data card, permitted outputs, configuration locks, analysis script, checksums and reproduction instructions. Exclude weights and private identifiers.
- [ ] Separate software and manuscript licenses. Confirm redistribution rights. Review actual AI contributions and disclose them accurately.
- [ ] Check DOI and files while logged out. Label as preprint on CV. If integrity checks fail, release only accurate, verified materials.
Scope after Sunday. Repeat with multiple independent calibration samples, more model families and real multi-turn failures before claiming broad generality. Add RAG or compression in separate controlled studies.