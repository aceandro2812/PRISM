# PRISM v2 technical plan

## Stack

PRISM uses a small Python orchestration loop. The v2 workflow is a known sequence: run the target on calibration cases, ask one editor for a rule, validate the proposal, score it on fresh cases, and decide whether to keep it. Plain Python keeps that sequence and its call accounting visible. LangChain, LangGraph, Agno, CrewAI and Freehand are outside the core dependency set.

| Layer | Choice |
| --- | --- |
| Experiment orchestration | Python, with one loop shared by Self and Guided |
| Model inference | PyTorch and Hugging Face Transformers using checksum-verified safetensors snapshots |
| Compute | Local Python for mock tests and reporting, free Google Colab GPU for an authorized synthetic model pilot |
| Contracts and tests | JSON Schema Draft 2020-12, JSONL and pytest |
| Recovery and reporting | Append-only JSONL journals, immutable policy locks, paired JSON and Markdown reports |
| Delivery | Python CLI and notebook with portable Git hooks and CI |

The development environment is pinned in requirements-dev.lock. The model host needs its own tested Torch, Transformers, CUDA and Python version record. The mock notebook runs without model weights. The separate [real-model pilot notebook](../notebooks/prism-real-pilot-colab.ipynb) uses pinned local snapshots on its host. GPU execution and its environment lock still need validation.

## Models and compute

Pilot Qwen2.5-1.5B-Instruct as the frozen target and Qwen2.5-7B-Instruct as the Guided editor. Self uses a fresh prompt session of the target checkpoint. For a smaller fallback, pilot Qwen2.5-0.5B-Instruct with Qwen2.5-1.5B-Instruct. Select the pair on disposable development examples before freezing the experiment. Verify the exact revisions and licenses and record template, precision, device and decoding settings. Model generations are controlled by the recorded backend configuration. [Qwen 0.5B](https://huggingface.co/Qwen/Qwen2.5-0.5B-Instruct) ? [Qwen 1.5B](https://huggingface.co/Qwen/Qwen2.5-1.5B-Instruct) ? [Qwen 7B](https://huggingface.co/Qwen/Qwen2.5-7B-Instruct)

Use a single free Colab GPU when available for an operator-authorized pilot with public synthetic examples. Run the arms sequentially and load one checkpoint at a time. Guided alternates between the small model for task actions and the large model for proposals. Measure model loading and swapping alongside generation time. Back up the journal between rounds so a fresh session can resume with the pinned config and snapshots. Colab GPU access and session duration fluctuate. If the first model pair does not fit or is too slow on disposable data, use the smaller pair before freeze. If the smaller pair cannot be run comparably, report feasibility. Keep sealed fixtures and private research artifacts on the authorized evaluation machine. [Colab FAQ](https://research.google.com/colaboratory/faq.html)

## Guided editor and free APIs

The main PRISM comparison uses the larger Qwen checkpoint through the same local-inference adapter. Guided needs no API key. This keeps checkpoint identity and placement under experiment control and captures the cost of loading the larger model.

Gemini Developer API and OpenRouter free routes are candidates for a separate hosted-editor feasibility check using public synthetic prompts, if explicitly authorized. Free-tier policies vary by provider and model. Google's pricing documentation identifies free-tier data use, and OpenRouter lists free-route rate limits and provider-specific behavior. Review the terms, pin the model and route, disable paid fallback, and record rate-limit failures and latency before any such test. A hosted result is labeled separately because backend, network, serving settings and model family can all differ. The core comparison keeps its offline editor and data boundaries. No provider call, upload or model download has been made for this plan. [Gemini API pricing](https://ai.google.dev/gemini-api/docs/pricing) ? [OpenRouter free models](https://openrouter.ai/collections/free-models/) ? [OpenRouter pricing](https://openrouter.ai/pricing)

## Build and release order

Build the smallest working calibration kit first. A single command path should connect fixtures, the target, one interchangeable editor, the validation gate, the paired scorer and the report. Both editor modes and the report already run with deterministic mocks. Next, exercise the same interfaces on real checkpoints using disposable data, verify the GPU stack and resume behavior, profile both arms, freeze the settings, and run the study. Release the same measurement code with reviewed reproducibility materials and verified findings. A UI and production integrations can follow the experiment.

## Framework portability

The v2 kit is framework-independent by design. Its integration boundary is a target that accepts the instruction and public failure context and returns a raw next action, an editor that accepts the calibration packet and returns a raw proposal, and a scorer that evaluates the action separately. The reusable output is a validated suffix with its metadata and policy hash.

A LangGraph, LangChain, Agno, CrewAI, Freehand or custom harness can use the kit once an adapter maps its failures to PRISM cases and provides a way to install the saved instruction. Framework-specific context formatting, state and tool-call shapes are the adapter's responsibility. Arbitrary existing harnesses are outside out-of-the-box v2 support. Validate portability with one concrete adapter after the reference workflow is stable, before advertising support for that framework. LangGraph is a plausible adapter target for a stateful agent. [LangGraph overview](https://docs.langchain.com/oss/python/langgraph/overview)

## Ollama pilot

The [Ollama notebook](../notebooks/prism-ollama-colab.ipynb) starts a local
server inside the Colab VM and runs both disposable arms against it on
loopback. It uses public Qwen GGUF tags and records their actual digests,
quantization details, server version, GPU, timing, and server token counts.
The backend unloads the current model on a role change. The notebook limits
the server to one loaded model and disables cloud models. Cache-hit metadata
is unavailable in the pilot report. This alternate backend is for
development timing. Frozen calibration and evaluation remain on Transformers
until the protocol explicitly adopts a different backend. vLLM is a separate
possible adapter when there is a supported deployment and enough GPU memory.
[Ollama chat API](https://docs.ollama.com/api/chat) and
[vLLM serving docs](https://docs.vllm.ai/en/latest/serving/openai_compatible_server/).
