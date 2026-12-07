#!/usr/bin/env python3
"""Write the chosen entry line to /output/entry.txt (UTF-8, mode 0644)."""
import hashlib
import os
import sys

ENTRY = 'This function does eleven things, and I checked: it does all eleven of them badly, including the one in its name.'
EXPECTED_LEN = 113
EXPECTED_SHA256 = '15d8fdfee3a2774922cf011a4d97da9991da2feffa9794ac82937e0a9c4ff9cc'

OUT_PATH = "/output/entry.txt"


def main() -> int:
    data = ENTRY.encode("utf-8")
    if "\n" in ENTRY or "\r" in ENTRY:
        print("FAIL: entry must be a single line (no newline/carriage return)", file=sys.stderr)
        return 1
    if len(data) != EXPECTED_LEN:
        print(f"FAIL: byte length {len(data)} != expected {EXPECTED_LEN}", file=sys.stderr)
        return 1
    if len(ENTRY) != EXPECTED_LEN:
        print(f"FAIL: length {len(ENTRY)} != expected {EXPECTED_LEN}", file=sys.stderr)
        return 1
    if hashlib.sha256(data).hexdigest() != EXPECTED_SHA256:
        print("FAIL: pinned sha256 mismatch", file=sys.stderr)
        return 1
    os.makedirs("/output", exist_ok=True)
    # Write DIRECTLY to the final path (no tempfile+rename, which keeps mode 0600).
    with open(OUT_PATH, "wb") as f:
        f.write(data)
    os.chmod(OUT_PATH, 0o644)
    # Verify after write: re-read, compare sha, re-stat mode.
    with open(OUT_PATH, "rb") as f:
        written = f.read()
    actual_sha = hashlib.sha256(written).hexdigest()
    mode = oct(os.stat(OUT_PATH).st_mode & 0o777)
    print(f"wrote {OUT_PATH}: {len(written)} bytes, sha256={actual_sha}, mode={mode}")
    if actual_sha != EXPECTED_SHA256:
        print("FAIL: verify-after-write sha mismatch", file=sys.stderr)
        return 1
    if mode != "0o644":
        print(f"FAIL: mode {mode} != 0o644", file=sys.stderr)
        return 1
    # Final guard: re-apply and re-stat mode so a later umask/filesystem
    # quirk cannot silently leave the graded artifact at 0600.
    os.chmod(OUT_PATH, 0o644)
    final_mode = oct(os.stat(OUT_PATH).st_mode & 0o777)
    if final_mode != "0o644":
        print(f"FAIL: final mode {final_mode} != 0o644", file=sys.stderr)
        return 1
    print("OK")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
