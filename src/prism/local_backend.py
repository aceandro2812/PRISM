"""Optional local-only Transformers adapter. Imports are deferred until use."""

import gc
import hashlib
import json
import platform
import re
import time
from pathlib import Path

from .contracts import strict_json
from .runtime import Generation


def verify_snapshot(path, manifest_path, expected_digest):
    manifest_bytes = Path(manifest_path).read_bytes()
    if hashlib.sha256(manifest_bytes).hexdigest() != expected_digest:
        raise ValueError("Checkpoint manifest digest does not match the frozen configuration")
    expected = strict_json(manifest_bytes.decode("utf-8"))
    files = {item.relative_to(path).as_posix(): item for item in path.rglob("*") if item.is_file()}
    if not isinstance(expected, dict) or not files or files.keys() != expected.keys():
        raise ValueError("Checkpoint snapshot files do not match the manifest")
    for relative, item in files.items():
        with item.open("rb") as stream:
            if hashlib.file_digest(stream, "sha256").hexdigest() != expected[relative]:
                raise ValueError("Checkpoint snapshot file digest mismatch")


def snapshot_path(model):
    revision = model["revision"]
    path = Path(model["path"]).resolve(strict=True)
    if not re.fullmatch("[a-f0-9]{40}", revision) or path.name != revision or not path.is_dir():
        raise ValueError("Use a local snapshot directory named for its full checkpoint revision")
    return path


def preflight(settings):
    """Verify the two snapshots and report the inference environment without loading weights."""
    from importlib.metadata import version

    import torch

    device = torch.device(settings["device"])
    if device.type == "cuda":
        if not torch.cuda.is_available() or (
            device.index is not None and device.index >= torch.cuda.device_count()
        ):
            raise ValueError("Configured CUDA device is unavailable")
    elif device.type != "cpu":
        raise ValueError("The pilot supports CPU and CUDA devices")
    dtype = getattr(torch, settings["dtype"], None)
    if not isinstance(dtype, torch.dtype) or not dtype.is_floating_point:
        raise ValueError("Use a floating-point Torch dtype")
    for field in (
        "target_context_tokens", "editor_context_tokens", "target_max_new_tokens", "editor_max_new_tokens",
    ):
        if type(settings[field]) is not int or settings[field] < 1:
            raise ValueError(f"{field} must be a positive integer")
    if settings["target"]["revision"] == settings["guided"]["revision"]:
        raise ValueError("Self and Guided require distinct frozen checkpoint revisions")
    versions = {package: version(package) for package in ("torch", "transformers", "safetensors")}
    for role in ("target", "guided"):
        model = settings[role]
        path = snapshot_path(model)
        if not any(path.glob("*.safetensors")):
            raise ValueError(f"{role} snapshot has no safetensors weights")
        verify_snapshot(path, model["sha256_manifest"], model["sha256_manifest_sha256"])
    return {
        "python": platform.python_version(),
        "packages": versions,
        "device": str(device),
        "dtype": settings["dtype"],
        "cuda_build": torch.version.cuda,
        "gpu": torch.cuda.get_device_name(device) if device.type == "cuda" else None,
    }


class LocalBackend:
    def __init__(self, settings):
        self.settings = settings
        self.model = None
        self.tokenizer = None
        self.active = None
        self.verified = set()

    def generate(self, role, prompt):
        import torch
        from transformers import AutoModelForCausalLM, AutoTokenizer

        load_seconds, swap_seconds = 0, 0
        if role != self.active:
            if self.model is not None:
                start = time.perf_counter()
                self.active = None
                self.model, self.tokenizer = None, None
                gc.collect()
                if torch.cuda.is_available():
                    torch.cuda.empty_cache()
                swap_seconds = time.perf_counter() - start
            model = self.settings[role]
            path = snapshot_path(model)
            start = time.perf_counter()
            if role not in self.verified:
                verify_snapshot(path, model["sha256_manifest"], model["sha256_manifest_sha256"])
                self.verified.add(role)
            tokenizer = AutoTokenizer.from_pretrained(
                path, local_files_only=True, trust_remote_code=False,
            )
            loaded, loading = AutoModelForCausalLM.from_pretrained(
                path, local_files_only=True, trust_remote_code=False, use_safetensors=True,
                torch_dtype=getattr(torch, self.settings["dtype"]), output_loading_info=True,
            )
            if loading.get("missing_keys") or loading.get("mismatched_keys") or loading.get("error_msgs"):
                raise ValueError("Model load did not fully initialize from its frozen checkpoint")
            self.model = loaded.to(self.settings["device"]).eval()
            self.tokenizer, self.active = tokenizer, role
            load_seconds = time.perf_counter() - start

        editor_call = "incumbent" in prompt and "examples" in prompt
        budget_key = "editor_max_new_tokens" if editor_call else "target_max_new_tokens"
        limit_key = "editor_context_tokens" if editor_call else "target_context_tokens"
        inputs = self.tokenizer.apply_chat_template(
            [{"role": "user", "content": json.dumps(prompt, ensure_ascii=False)}],
            add_generation_prompt=True, tokenize=True, return_dict=True, return_tensors="pt",
        )
        count = int(inputs["input_ids"].shape[-1])
        if count > self.settings[limit_key]:
            raise ValueError(f"{limit_key} exceeded")
        inputs = inputs.to(self.model.device)
        start = time.perf_counter()
        with torch.inference_mode():
            tokens = self.model.generate(
                **inputs, max_new_tokens=self.settings[budget_key], do_sample=False,
                pad_token_id=self.tokenizer.eos_token_id,
            )[0, count:]
        if self.model.device.type == "cuda":
            torch.cuda.synchronize(self.model.device)
        elapsed = time.perf_counter() - start
        return Generation(
            self.tokenizer.decode(tokens, skip_special_tokens=True),
            prompt_tokens=count, generated_tokens=int(tokens.shape[0]),
            load_seconds=load_seconds, swap_seconds=swap_seconds, generation_seconds=elapsed,
        )
