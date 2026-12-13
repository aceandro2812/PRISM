# PRISM technical decisions

This log records durable technical and research implementation decisions.
Read the [technical plan](docs/PRISM-Technical-Plan.md) for architecture and
deployment, the [research protocol](docs/PRISM-Research-Plan.md) for study
rules, and the [scratchpad](SCRATCHPAD.md) for progress and verification.

Add a dated entry with the next ID, status, decision, reason and consequence.
Use Accepted, Proposed, or Superseded. Link a superseding entry and keep the
original rationale. Accepted records a design decision. Implementation,
verification and experimental freeze are tracked separately.

## 2026-12-13

| ID | Status | Decision | Reason and consequence |
| --- | --- | --- | --- |
| D001 | Accepted | Implement the calibration loop in plain Python. | The workflow is a small explicit sequence. One shared implementation exposes the acceptance rules and model-call accounting to tests. Agent frameworks stay outside the core dependencies. |
| D002 | Accepted | Use PyTorch and Hugging Face Transformers for open-weight inference. | A local-inference adapter supports pinned checkpoints, templates and decoding. Record a separate tested dependency and device manifest for the model host. |
| D003 | Accepted | Use free Google Colab for an authorized public-synthetic GPU pilot and local Python for mocks and reports. | A local GPU is unnecessary for development. Colab availability can vary. Load one checkpoint at a time, journal each run, and account for load and swap time. |
| D004 | Proposed | Pilot Qwen2.5-1.5B-Instruct as target and Qwen2.5-7B-Instruct as Guided editor. Pilot 0.5B and 1.5B respectively if the first pair exceeds the available memory or time on disposable cases. | A within-family comparison narrows interpretation. Select and freeze actual revisions, template, precision, device and settings after pilot verification. |
| D005 | Accepted | Use an offline larger checkpoint for Guided in the primary study. | The same small target performs every action. A free Gemini or OpenRouter adapter could support a separate, explicitly authorized public-synthetic feasibility run with a named model and controlled routing. |
| D006 | Accepted | Limit the intervention to a short feedback suffix with interchangeable Self and Guided editors. | A narrow editable surface isolates the editor comparison. The frozen target performs all evaluated actions, and scorer gold stays outside model prompts. |
| D007 | Accepted | Use paired promotion, adaptive stopping, and both policy locks before held-out evaluation. | Keep a candidate only when paired validation improves with no class regression. Record invalid edits, logical calls and execution separately. Observed usage follows from the stopping rule and resource limits. |
| D008 | Accepted | Use versioned JSON Schema and JSONL for case exchange, append-only run journals for recovery, and JSON and Markdown for reports. | These interfaces support independent fixture generation, reproducible scoring and resume without an agent-runtime dependency. |
| D009 | Accepted | Build and verify the reference calibration kit before the real study. | The mock CLI and notebook exercise the complete flow. A real-model disposable pilot and a frozen configuration precede held-out evaluation and release preparation. |
| D010 | Accepted | Keep the kit framework-independent through target, editor and scorer interfaces. | A framework integration needs a tested adapter for its failure contexts and instruction placement. LangGraph, LangChain, Agno, CrewAI, Freehand and custom harnesses are potential integration targets. |
| D011 | Accepted | Give real-model pilots a preflight command and default to disposable in-memory cases when no schedule is supplied. | The preflight verifies local snapshot files and records environment details before model loading. The notebook runs both pilot arms without a study schedule or held-out inputs. |
| D012 | Accepted | Add Ollama over loopback as a disposable Colab pilot backend. | One model stays loaded at a time and both arms share the harness. Record model digests and quantization metadata. Frozen runs keep the existing Transformers backend until an alternative is explicitly frozen. |

The actual study checkpoint pair and model host configuration remain open
until the disposable real-model pilot. No hosted editor was selected for the
primary comparison.
