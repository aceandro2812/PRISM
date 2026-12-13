# Manual local deployment

This workflow requires a reviewed local environment and immutable model
snapshots. It has not been exercised with real checkpoints. Use the mock notebook
for synthetic mock checks only. Keep sealed material on the authorized
evaluation machine.

1. Copy this repository at a recorded commit to the authorized offline machine.
   Use SHA-256 verified archives for the code, wheelhouse and model snapshots.
   Keep a dependency lock for the exact platform, device and Torch build.
   Install only from the reviewed local wheelhouse. In addition to the
   development lock, the adapter requires Torch and Transformers. Record
   installed package versions, driver version, template, dtype and device.
2. Select local safetensors snapshots by full upstream revision. The adapter
   expects each snapshot directory to be named for its 40-hex revision.
   Give each model a sha256_manifest path and sha256_manifest_sha256 digest.
   The UTF-8 JSON manifest maps every POSIX-style relative file path within
   the snapshot to its SHA-256 hex digest. Store the manifest outside the
   snapshot. The adapter verifies the manifest and all snapshot files before
   loading the checkpoint. Start with
   Qwen2.5-1.5B-Instruct and Qwen2.5-7B-Instruct if appropriate. If development
   timing or memory requires a smaller pair, make the choice before freeze.
3. Prepare disposable calibration-shaped and validation-shaped batches for a
   development config. Run `pilot` for both arms on the chosen device. The
   pilot uses disposable examples generated in memory when its development config
   omits the calibration schedule. Use the real-model pilot notebook for this path.
   The pilot profiles equivalent validation work with Base to budget a full
   round even when the editor proposal is invalid. Reserve test time before
   choosing the common calibration ceiling.
4. Freeze the commit, run order, complete config, model/environment manifests,
   separated scorer file hashes and both held-out file hashes. Keep batches
   matched across arms and validate domain and template separation. The
   schedule JSON is an ordered array of objects with calibration,
   calibration_sha256, validation and validation_sha256 entries. Each batch
   path points to public JSONL. The calibration object in the config holds
   stream, stream_sha256, private and private_sha256. The test object holds
   public, public_sha256, private and private_sha256. One scorer JSONL covers
   all calibration and validation batches. Start each arm with a fresh
   journal path and back it up after completion or interruption.
5. Run both arms, then verify the two policy hashes and freeze identities.
   Supply held-out paths to the frozen config as predetermined local paths.
   The evaluate command checks both locks before the held-out reader opens
   those files. Keep evaluation outputs sealed for independent counts.
6. Produce a report offline and independently compare denominators and
   scored rows with the raw output. Complete the methods checklist before
   drawing any empirical claims.

The config fields in addition to the manifest objects are backend (local),
purpose (development or frozen), experiment_id, commit, seed, seconds_per_arm,
patience, and models. Models holds target and guided objects with path and
revision, plus dtype, device, target_context_tokens, editor_context_tokens,
target_max_new_tokens and editor_max_new_tokens. Use the same editor limits
in both conditions. Decoding is greedy. Record template and dependency
details as additional configuration fields so they are bound by the config
hash.

Run from the repository root with the venv active and `PYTHONPATH=src`.

```sh
python -m prism preflight --config /local/development.json
python -m prism pilot --config /local/development.json --arm self
python -m prism pilot --config /local/development.json --arm guided
python -m prism calibrate --config /local/frozen.json --arm self --journal /local/self.jsonl --lock /local/self.lock.json
python -m prism calibrate --config /local/frozen.json --arm guided --journal /local/guided.jsonl --lock /local/guided.lock.json
python -m prism evaluate --config /local/frozen.json --self-lock /local/self.lock.json --guided-lock /local/guided.lock.json --journal /local/evaluation.jsonl --output /local/scored.json
python -m prism report --input /local/scored.json --output /local/report.json
```

Add `--resume` to an interrupted calibration or evaluation command with the
same identity and journal. The journal replays completed operations and
records additional executions for unfinished operations. Round wall time
includes an interruption within a round. A round that exceeds its remaining
allowance contributes to usage and is excluded from suffix selection.

Real checkpoint loading, CPU and CUDA decoding, model swapping, template
compatibility, exact environment locks for each deployment host, real timing,
calibration, resume and held-out evaluation still require verification.
