# TRICKSTER AC7

**Wireless Sidecar on Intel AX210 · macOS Tahoe 25G342 · v1.0.0-rc.1**

TRICKSTER AC7 is an opt-in patch for [ForbiddenItlwm](https://github.com/retropineaple/ForbiddenItlwm). It changes how the driver sends unicast traffic from the low-latency companion interface, `llw0`. On the test machine, enabling the patch changed wireless Sidecar from a black screen to a working extended display. Continuity Camera and AirDrop continued to work.

**Experimental kernel software.** A driver fault can cause a kernel panic, data loss or a failed boot. Keep a known-good, independently bootable EFI. Use a separate test USB. This release contains source changes and documentation only.

## What changed on the test machine

| Same R28A FIX1 binary | Flag absent | With `-trmllw7` |
|---|---:|---:|
| Wireless Sidecar | Black screen | 65.43 s of confirmed moving video |
| Mean incoming packets on llw0 during Sidecar | 0.48/s | 39.34/s |
| Sidecar log lines matching -401 | 10 | 0 |
| Wireless Continuity Camera | Passed | Passed |
| Wi-Fi and AirDrop in both directions | Passed | Passed |

A follow-up run sustained video for **10 min 14 s** and completed two reconnects. All three sessions ran on one boot, on channel 44. This is a result from one machine. Other adapters, OS builds, sleep/wake and Universal Control remain unqualified.

## Start here

1. Read the [build and manual installation guide](docs/BUILD.md) and its rollback procedure.
2. Review [the frame builder](kit/TRMLLW7.hpp) and [the driver patch](kit/llw7.patch).
3. Follow the [A/B protocol](docs/VALIDATION.md) with one binary across both boots.
4. Compare the [reference results](docs/RESULTS.md) and [technical design](docs/DESIGN.md).

The build script fetches pinned source revisions. It only builds and checks the driver. Installation is manual. No EFI folder, prebuilt kext, firmware, SDK, private configuration or raw device logs are distributed.

## Credits and scope

This project builds on [retropineaple/ForbiddenItlwm](https://github.com/retropineaple/ForbiddenItlwm), [OpenIntelWireless/itlwm](https://github.com/OpenIntelWireless/itlwm) and [Acidanthera/MacKernelSDK](https://github.com/acidanthera/MacKernelSDK). [Bitboss2's PR #88](https://github.com/retropineaple/ForbiddenItlwm/pull/88) motivated the TID 7 experiment. [Issue #42](https://github.com/retropineaple/ForbiddenItlwm/issues/42) provided an independent AX210 case. Upstream supplied the AWDL, UMI, LLW and RTG mechanisms used in this experiment.

The project used AI assistance for development, diagnostics and documentation. A human operator performed the hardware tests. This is an independent project with no Apple or Intel affiliation.

[GPL-2.0-only](LICENSE) for this patch set and accompanying project code. See [third-party notices](NOTICE.md), [release notes](CHANGELOG.md) and [contribution guidance](CONTRIBUTING.md).
