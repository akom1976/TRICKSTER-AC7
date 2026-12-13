# Contributing

Start from the tagged candidate. Keep one experimental variable per change wherever possible. Explain the behavior with and without the flag, queue ownership, failure paths and rollback. Include a small regression test and indicate whether it ran on a host or on hardware. See [the test protocol](docs/VALIDATION.md).

Do not submit EFI folders, machine-specific configurations, precompiled drivers, firmware or raw logs. Summarize results using the issue template. For sensitive findings, use private vulnerability reporting if available. Avoid posting private details publicly.

Contributions must be compatible with GPL-2.0-only and preserve third-party notices. New code changes belong on a new branch and must leave the published reference tag unchanged.
