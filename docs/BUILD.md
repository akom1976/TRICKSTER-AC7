# Build, manual installation and rollback

## Before building

The reference build used an Intel Mac-compatible desktop, macOS Tahoe 26.7.3 build 25G342, Apple Clang 21.0.0, Git, Python 3.15.3 and the Xcode toolchain. Check your environment before starting.

```sh
uname -m
sw_vers -buildVersion
xcrun clang++ --version
xcrun dwarfdump --version
python3 --version
git --version
```

The native wrapper checks for x86_64, build 25G342 and the reference BootKernelExtensions.kc hash. A different collection can stop the audit even on the same OS build. Keep all checks enabled. Compilation requires network access to GitHub and space for two Git checkouts and build products.

## Frozen dependencies

| Component | Revision |
|---|---|
| [ForbiddenItlwm](https://github.com/retropineaple/ForbiddenItlwm/commit/a958c9c77cba34aaf11767e932339cdf1c849277) | `a958c9c77cba34aaf11767e932339cdf1c849277` |
| [MacKernelSDK](https://github.com/acidanthera/MacKernelSDK/commit/3f750085caa17ec3a7880f11c11bf4f48cd6a164) | `3f750085caa17ec3a7880f11c11bf4f48cd6a164` |

## Build from the repository root

```sh
shasum -a 256 -c release/SHA256SUMS &&
python3 -I -B tools/verify.py &&
python3 -I -B kit/build.py
```

The wrapper creates a fresh `~/TRICKSTER-R28A_FIX1-*` directory. It checks the upstream tree and 182 selected files, applies the patch to an isolated checkout, adds the header, runs the builder tests and the upstream suite, builds the Tahoe target and audits the AWDL virtual table. It also checks the local kernel collection. Inspect these files in that new directory.

| Output | Purpose |
|---|---|
| `TRICKSTER_R28A_FIX1_BUILD.txt` | Compiler output, tests, warnings and final status |
| `identity.json` | Your build's UUID, source pins and digests |
| `build/compiled-vtable-audit.json` | Compiled AWDL slot report |
| `build/ForbiddenItlwm.kext` | Candidate for manual testing only after a successful audit |

If any check fails, stop and inspect the first failure. The AWDL check covers 568 slots. It does not certify the LLW lifecycle, firmware behavior or system stability. See [the validation record](RESULTS.md) for what was checked on the original machine.

To check a local copy against the exact tested executable and Info.plist, supply the path to the bundle.

```sh
python3 -I -B tools/verify.py "/path/to/ForbiddenItlwm.kext"
```

This optional check requires a byte match. A rebuild may have a different hash or UUID. Review it as a new candidate and use its own identity in both test arms. The reference UUID is recorded in [reference.json](../release/reference.json).

## Offline source tests

With a clean checkout of the pinned upstream tree already available, run the following command using a C++14 compiler with AddressSanitizer and UndefinedBehaviorSanitizer.

```sh
python3 -B tools/test_source.py /path/to/ForbiddenItlwm --compiler c++
```

This verifies the selected input files, applies both patches in a temporary directory, verifies the resulting files and runs the 5,844 frame round trips. Leak detection is disabled. A passing host test cannot establish kernel or radio behavior.

## Manual USB trial

1. Start with a working, independently recoverable OpenCore test USB and a working ForbiddenItlwm installation. Back up the entire USB EFI to another disk. Confirm the fallback boots. Do not edit the only working EFI.
2. Check [upstream installation requirements](https://github.com/retropineaple/ForbiddenItlwm/blob/a958c9c77cba34aaf11767e932339cdf1c849277/docs/INSTALL.md), including companion dependencies, before changing anything. Keep the existing working Bluetooth configuration fixed for the comparison.
3. Replace only `EFI/OC/Kexts/ForbiddenItlwm.kext` on the test USB. Verify the existing enabled OpenCore entry points to this bundle, its executable and Info.plist. Avoid duplicate Wi-Fi drivers. No security setting change is part of this test.
4. Boot the USB with the experimental flag absent for A. Record the UUID, flags and results. Then add the single token `-trmllw7` to the existing `boot-args` string under `NVRAM → Add → 7C436110-AB2A-4BBB-A880-FE41995C9F82` on the same test USB. Preserve all unrelated arguments. Boot again for B.
5. Check the effective state after each boot using [VALIDATION.md](VALIDATION.md). Do not assume an edited plist changed the active boot arguments.

## Rollback

Remove `-trmllw7` and reboot to return to mode A. If the machine fails to boot or connectivity regresses, boot the known-good EFI and restore the complete USB backup. Recheck the effective flags. Keep the production EFI unchanged throughout qualification.
