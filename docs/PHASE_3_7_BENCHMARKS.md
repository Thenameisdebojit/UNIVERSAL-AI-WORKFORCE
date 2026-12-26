# Phase 3.7 benchmark status

No production-scale performance claim is made. The available execution environment and registry fixture do not provide a representative installed fleet, backup volume, or cross-platform CI timing baseline. Timings from the temporary unit-test fixtures are correctness-test timings and are not reported as performance benchmarks.

For reproducibility, the test suite exercises real temporary filesystem installation, update, backup, rollback, and verification paths. CI is configured to execute the suite on Ubuntu and Windows, Python 3.10 and 3.12. Capture CI job durations and add scale fixtures before publishing planning, backup, verification, or rollback throughput numbers.
