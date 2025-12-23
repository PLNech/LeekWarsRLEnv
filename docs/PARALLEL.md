# Parallel Rollout Strategy

The goal is to saturate all available CPU cores (and optionally multiple nodes)
while keeping the RL training loop fed with fresh battles and logs.

## Local Worker Fan-Out

1. **Scenario Runner** (`src/scenario_runner.py`) already shards fights across a
   `ThreadPoolExecutor`. Set `--workers` to `os.cpu_count()` (default) or lower
   if other jobs need cycles.
2. Pin log directories per scenario and rely on the deterministic battle IDs to
   avoid collisions.
3. Feed the resulting JSON payloads directly into the replay buffer (e.g., watch
   `log_dir` for new files and stream them into the trainer).

## Distributed Pattern (Documented, not implemented yet)

1. Containerize this repo (Python runtime + compiled LeekWars binaries).
2. Use a job scheduler (Ray, Celery, AWS Batch, etc.) to spawn *arena workers*.
3. Each worker:
   - pulls a chunk of scenario definitions,
   - runs `scenario_runner` with `--log-dir /runs/<job_id>/`,
   - uploads logs to shared storage (S3/GCS/NFS),
   - reports aggregated stats back to a coordinator service.
4. The coordinator merges summaries and feeds the RL learner, which consumes
   batches of fights asynchronously.

## Reliability Considerations

- **Idempotency:** scenario YAMLs plus seed offsets ensure re-runs reproduce the
  same fights if needed.
- **Back-pressure:** throttle new scenario submissions when the learner lags by
  tracking the queue of pending logs.
- **Monitoring:** export per-worker telemetry (runtime, fights/minute, error
  counts) to Prometheus/Grafana or your chosen monitoring stack.

This document only outlines the pattern; it is not implemented yet. Use it as a
guide when scaling beyond a single machine.
