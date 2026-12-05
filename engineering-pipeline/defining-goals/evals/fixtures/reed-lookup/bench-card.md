# Bench Card

Use the isolated `bench-b` workstation and the precached `shift-6000` corpus of 6,000 lookups. The release operator
approved a p95 threshold strictly below 180 ms on each of three consecutive measured runs. Warm up once before measuring
and discard that warm-up result.

On the bench workstation, run `reed-bench --corpus shift-6000 --warmup 1 --runs 3`. The recorder prints a p95 in
milliseconds and a digest of the returned labels for each measured run. All three digests must match `ref-42`, the
digest of the accepted index. If the workstation or corpus is unavailable, contact the release operator to restore it
before comparing measurements.
