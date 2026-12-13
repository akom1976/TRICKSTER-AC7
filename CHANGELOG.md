# Release notes

## v1.0.0-rc.1 — 2026-12-13

First source release candidate. The tested implementation is frozen at R28A FIX1. The packaging adds an English build message, offline verification tools and documentation. No driver change was made during packaging.

- Added opt-in `-trmllw7` for unicast LLW transmission using QoS TID 7 and the single-frame queue.
- Added submission and completion counters, a guarded frame builder and OFF/ON queue tests.
- Recorded the reference AX210 A/B test and two reconnects after a ten-minute wireless Sidecar session.
- Kept the upstream default when the flag is absent.

Tested only on 25G342. The release includes sources only. See [known limits](docs/DESIGN.md) and [the rollback procedure](docs/BUILD.md).
