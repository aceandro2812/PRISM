# PRISM data contract v1

Each UTF-8 JSONL line is one object. The schemas identify their revision by
path and by URN. Public and scorer rows join one-to-one by unique case ID.
Each pair shares a split, domain, tool schema and template ID. A pair contains
one temporary failure and one permanent failure. A template group belongs to
only one split. The runtime and fixture suites enforce relationships across rows.

The public schema envelope uses tool and parameters. Parameters is a JSON
Schema Draft 2020-12 object describing the tool arguments. The failed call
can carry invalid argument values because it represents a prior failure.
A scored action uses exactly tool and args. Its arguments must pass the
tool parameter schema before gold matching. Error uses code and message.
The split literals are dev, calibration, validation and test. The scorer's
failure class literals are temporary and permanent.

The two JSONL files under examples/dev are synthetic and safe to share.
Only the scorer reads private score records during a run. Keep actual
sealed test data and gold outside the repository and all MCP indexes.
