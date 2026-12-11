# Recorded benchmark stage timings

Snapshot generated 2026-12-11 06:50 UTC from compatible `timing/timed_stage.py` JSON records in the original workspace. It includes 162 command-stage records (139 completed, 21 failed, 2 recorded as running at snapshot time). A recorded running state is historical and does not prove that a process remains alive. The CSV is convenient for filtering; JSON preserves the caveats.

These are individual command intervals, not complete development cycles. Some overlap, were paused or retried, ran under contention, or measured cached work. They cover only records found in the one timing directory. Inspect the original record and log before comparing timings. In particular, independent agent time from specification through verified implementation was not recorded and cannot be inferred. FPGA latency and accuracy require their own reports.

`build_timing_catalog.py` scans the directory in which it resides. The individual original records and logs are not bundled here; rerunning it requires copying the script into the original workspace timing directory or supplying those records alongside it. This snapshot intentionally excludes command arguments and does not contain the raw logs.
