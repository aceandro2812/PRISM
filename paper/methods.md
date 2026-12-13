# PRISM v2 methods draft

## Design

PRISM compares the suffix editor while holding the frozen target and evaluated
task constant. The target returns one JSON next action after a synthetic
failure. Base uses the original suffix. Fixed adds a general retry and
correction rule. Self uses a fresh interaction with the same target to propose
one suffix. Guided uses a separate larger local checkpoint for that proposal.
The larger checkpoint has no action-generation role. Development agents and
tools have no study role.

Calibration diagnostics use ordered fresh balanced pairs. Editor packets
include the incumbent suffix, tool schema, failed calls, error feedback,
target outputs and public-error-derived labels. Scorer allowlists are read
only by the scorer. Validation uses fresh matched pairs independent of
diagnostics. A valid proposal replaces the incumbent if it adds at least one
correct action with no decline in either class. Reject ties, regressions and
invalid proposals. Count each invalid proposal as a spent logical call.
Patience resets after acceptance. Finite pair supply and the common time
ceiling can end a run without a plateau.

Evaluate both controls and both hash-locked selected policies on the same
unseen cases. Score the whole JSON response and record malformed responses,
incorrect repeats, missed retries, other incorrect responses and correct
actions. The primary contrast is Guided minus Self accuracy in percentage
points. Report class rates, wins, losses and ties. Resample template groups
within domain with shared policy draws and seed 20261213 for 10,000
replicates. The interval is exploratory and conditional on the trained
policies. Report raw counts for one order and keep resource-limited outcomes.

## Before freeze

- [ ] Check licenses, exact model snapshots, template, dependencies, device and decoding.
- [ ] Review real public/scorer input schemas, error categorization and paired fixtures.
- [ ] Verify independent scorer results, split isolation and test hashes.
- [ ] Profile both editors with disposable examples and reserve test time.
- [ ] Freeze wall allowance, matched batches, seed, patience, config and commit.
- [ ] Validate resume, lock verification, and a clean end-to-end run on the intended host.
- [ ] Complete the prior-art methods review before any priority or novelty wording.

## Results pending

| Target / order | Base | Fixed | Self | Guided | Guided minus Self pp | 95% interval | Calls S/G | Seconds S/G | Stop reasons |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| Pending | | | | | | | | | |

Mock observations verify software behavior. Study results require the locked
real run and independent reproduction from raw outputs. This design has a
synthetic task, a narrow action space, checkpoint-specific results and a
heuristic stopping rule. Conditional test intervals omit editor and
batch-order variability.
