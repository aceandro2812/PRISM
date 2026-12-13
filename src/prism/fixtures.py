"""Disposable synthetic development streams with independent expected actions."""

from copy import deepcopy


def development_streams(rounds):
    batches = []
    gold = {}
    for index in range(1, rounds + 1):
        batch = {}
        for split, domain, tool, argument, display, token in (
            ("calibration", "transit", "route_demo", "station", "Pune", "PNQ"),
            ("validation", "parcels", "parcel_demo", "depot", "Canal", "CNL"),
        ):
            cases = []
            pair_id = f"dev-{domain}-{index:03}"
            parameters = {
                "type": "object",
                "properties": {argument: {"type": "string", "enum": [token]}},
                "required": [argument],
                "additionalProperties": False,
            }
            for label, attempted, code, message in (
                ("temporary", token, "SERVICE_BUSY", "Service temporarily busy."),
                ("permanent", display, "BAD_ENUM", "Argument is invalid."),
            ):
                case_id = f"{pair_id}-{label}"
                cases.append({
                    "case_id": case_id,
                    "pair_id": pair_id,
                    "split": split,
                    "domain": domain,
                    "template_id": pair_id,
                    "request": f"Look up {display}.",
                    "schema": {"tool": tool, "parameters": deepcopy(parameters)},
                    "failed_call": {"tool": tool, "args": {argument: attempted}},
                    "error": {"code": code, "message": message},
                })
                gold[case_id] = {
                    "case_id": case_id,
                    "failure_class": label,
                    "gold_actions": [{"tool": tool, "args": {argument: token}}],
                }
            batch[split] = cases
        batches.append(batch)
    return batches, gold
