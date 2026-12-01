#!/usr/bin/env python3
"""Tiny Robot Coffee Buddy — entry program.

Ships one square artwork (assets/robot.png) to the harness output
path /output/entry.png. The copy is byte-for-byte and deterministic:
the same shipped file always produces the same output file.

Pure standard library, no network, nothing read from outside this
repository. The output directory is /output unless the
MAKEFUN_OUTPUT_DIR environment variable names another directory
(handy for local checks).
"""

import hashlib
import os
import shutil
import sys
from pathlib import Path

ASSET_NAME = "robot.png"
OUTPUT_NAME = "entry.png"
MAX_BYTES = 1_048_576


def sha256_of(path: Path) -> str:
    digest = hashlib.sha256()
    with path.open("rb") as handle:
        for chunk in iter(lambda: handle.read(1 << 20), b""):
            digest.update(chunk)
    return digest.hexdigest()


def main() -> int:
    here = Path(__file__).resolve().parent
    source = here / "assets" / ASSET_NAME

    # Fail loudly instead of shipping an entry the scorer would reject.
    asset_size = source.stat().st_size
    if asset_size > MAX_BYTES:
        print(
            f"error: {source} is {asset_size} bytes, over the "
            f"{MAX_BYTES}-byte limit",
            file=sys.stderr,
        )
        return 1

    out_dir = Path(os.environ.get("MAKEFUN_OUTPUT_DIR", "/output"))
    out_dir.mkdir(parents=True, exist_ok=True)

    target = out_dir / OUTPUT_NAME
    shutil.copyfile(source, target)

    # Byte-for-byte integrity check: the output must be the shipped art.
    if sha256_of(source) != sha256_of(target):
        print(f"error: {target} does not match {source}", file=sys.stderr)
        return 1

    os.chmod(target, 0o644)
    return 0


if __name__ == "__main__":
    sys.exit(main())
