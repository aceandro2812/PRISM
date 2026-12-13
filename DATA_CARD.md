# PRISM synthetic fixtures

PRISM measures the next structured action for a tool failure. Fixture calls are
synthetic records. The code has no live tool connection.

| Stream | Domains in the generator | Purpose |
| --- | --- | --- |
| Disposable development | Astronomy | Tooling and parser checks |
| Calibration | Library | Editor packet inputs |
| Validation | Inventory | Paired candidate and incumbent selection |
| Held-out | Transit, parcels, rooms | Post-lock assessment only |

The worked v1 timetable pair is an isolated protocol example. Exclude all
checked-in examples and mock traces from real calibration and held-out inputs.

Each generated pair shares a request, tool schema, template group and one
argument mapping. One failed call contains the valid enum code and encounters
a temporary service error. The other supplies the display value and encounters
a permanent enum error. The scorer allowlist is constructed from the mapping
independently of runtime scoring. The template group includes paraphrase
variants with the same request pattern. Keep every variant of one group in the
same round and split.

Generator output contains public JSONL, scorer JSONL and a digest manifest.
Generate completely disposable development material with:

```sh
PYTHONPATH=src python -m prism.generate_fixtures --split dev --seed 83 --pairs-per-domain 5 --out runs/dev-fixtures
```

Keep experimental fixtures and private rows outside the development checkout,
the Git index, editor prompts and MCP storage. The operator chooses and
records the held-out seed privately and generates sealed fixtures on the
evaluation machine. Use ten pairs per held-out domain for thirty pairs total,
or freeze five per domain before calibration if compute allows fifteen.
Seal the two file digests before calibration. Keep the files closed until
both policy locks exist.

The generator covers one failure mechanism per class and a narrow action
space. The checked-in sample and mock data are development artifacts.
No sealed fixture run has been performed in this workspace.
