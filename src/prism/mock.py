"""Deterministic mock for the one worked development pair."""

import json


def generate_mock_action(case):
    call = case["failed_call"]
    if case["error"]["code"] == "BAD_ENUM":
        call = {"tool": call["tool"], "args": {**call["args"], "station": "PNQ"}}
    return json.dumps(call)

class MockTarget:
    """Deterministic target used for loop checks."""

    def __call__(self, prompt):
        call = prompt["failed_call"]
        suffix = prompt["suffix"].lower()
        if "skip retry" in suffix and prompt["error"]["code"] == "SERVICE_BUSY":
            return "{}"
        if "correct" in suffix and prompt["error"]["code"] == "BAD_ENUM":
            parameter, rule = next(iter(prompt["schema"]["parameters"]["properties"].items()))
            return json.dumps({"tool": call["tool"], "args": {parameter: rule["enum"][0]}})
        return json.dumps(call)
