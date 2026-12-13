"""Check the frozen inputs offline. Optionally compare a local kext to the reference."""
from pathlib import Path
import hashlib
import json
import sys

ROOT = Path(__file__).resolve().parents[1]
KIT = ROOT / "kit"
REF = json.loads((ROOT / "release/reference.json").read_text())

def digest(path):
    if path.is_symlink() or not path.is_file():
        raise ValueError(f"Expected regular file {path.name}")
    return hashlib.sha256(path.read_bytes()).hexdigest()

def verify(path, expected):
    if digest(path) != expected:
        raise ValueError(f"SHA-256 mismatch for {path.name}")

def run(args):
    if len(args) > 1:
        raise ValueError("Usage: verify.py [path/to/ForbiddenItlwm.kext]")
    for line in (KIT / "SHA256SUMS").read_text().splitlines():
        expected, name = line.split("  ", 1)
        verify(KIT / name, expected)
    verify(KIT / "llw7.patch", REF["patch"])
    verify(KIT / "TRMLLW7.hpp", REF["header"])
    print("Frozen kit inputs verified.")
    if args:
        bundle = Path(args[0]).expanduser()
        if bundle.is_symlink() or bundle.name != 'ForbiddenItlwm.kext':
            raise ValueError("Select the original ForbiddenItlwm.kext folder")
        contents = bundle / "Contents"
        verify(contents / "MacOS/ForbiddenItlwm", REF["sha256"])
        verify(contents / "Info.plist", REF["plist_sha256"])
        print("Executable and Info.plist match the tested RC1 reference.")

if __name__ == "__main__":
    try:
        run(sys.argv[1:])
    except (OSError, ValueError) as error:
        sys.exit(str(error))
