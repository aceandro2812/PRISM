"""Loopback-only Ollama adapter for disposable development pilots."""

import json
from http.client import HTTPConnection
from time import perf_counter

from .contracts import strict_json
from .runtime import Generation


class OllamaBackend:
    def __init__(self, settings, seed):
        self.settings = settings
        self.seed = seed
        self.port = settings.get("port", 11434)
        self.active = None
        if type(self.port) is not int or not 1 <= self.port <= 65535:
            raise ValueError("Ollama port must be an integer from 1 to 65535")
        for field in ("context_tokens", "target_max_new_tokens", "editor_max_new_tokens"):
            if type(settings[field]) is not int or settings[field] < 1:
                raise ValueError(f"{field} must be a positive integer")
        if max(settings["target_max_new_tokens"], settings["editor_max_new_tokens"]) >= settings["context_tokens"]:
            raise ValueError("Ollama context must exceed the generation allowance")
        available = {model["name"]: model for model in self.request("/api/tags")["models"]}
        revisions = set()
        for role in ("target", "guided"):
            model = settings[role]
            entry = available.get(model["name"])
            if not entry or not model["revision"] or entry["digest"] != model["revision"]:
                raise ValueError(f"Ollama {role} model is missing or its digest does not match")
            revisions.add(model["revision"])
        if len(revisions) != 2:
            raise ValueError("Self and Guided require distinct Ollama model digests")
        self.version = self.request("/api/version")["version"]

    def request(self, route, payload=None):
        connection = HTTPConnection("127.0.0.1", self.port, timeout=300)
        try:
            if payload is None:
                connection.request("GET", route)
            else:
                connection.request(
                    "POST", route, body=json.dumps(payload).encode("utf-8"),
                    headers={"Content-Type": "application/json"},
                )
            response = connection.getresponse()
            if response.status != 200:
                raise ValueError(f"Ollama {route} returned HTTP {response.status}")
            result = strict_json(response.read().decode("utf-8"))
            if not isinstance(result, dict) or result.get("error"):
                raise ValueError(f"Ollama {route} returned an invalid response")
            return result
        finally:
            connection.close()

    def close(self):
        if self.active is not None:
            self.request("/api/generate", {"model": self.active, "keep_alive": 0, "stream": False})
            self.active = None

    def generate(self, role, prompt):
        name = self.settings[role]["name"]
        swap_seconds = 0
        if self.active is not None and self.active != name:
            start = perf_counter()
            self.close()
            swap_seconds = perf_counter() - start
        self.active = name
        editor = "incumbent" in prompt and "examples" in prompt
        limit = self.settings["editor_max_new_tokens" if editor else "target_max_new_tokens"]
        result = self.request("/api/chat", {
            "model": name,
            "messages": [{"role": "user", "content": json.dumps(prompt, ensure_ascii=False)}],
            "stream": False,
            "keep_alive": "10m",
            "options": {
                "temperature": 0, "seed": self.seed, "num_predict": limit,
                "num_ctx": self.settings["context_tokens"],
            },
        })
        output = result["message"]["content"]
        if result.get("done") is not True or not isinstance(output, str):
            raise ValueError("Ollama returned an incomplete generation")
        return Generation(
            output=output,
            prompt_tokens=result.get("prompt_eval_count"),
            generated_tokens=result.get("eval_count"),
            load_seconds=result.get("load_duration", 0) / 1_000_000_000,
            generation_seconds=result.get("eval_duration", 0) / 1_000_000_000,
            swap_seconds=swap_seconds,
        )
