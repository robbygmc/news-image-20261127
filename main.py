#!/usr/bin/env python3
"""Write the 27 November 2026 news image to MAKEFUN_OUTPUT_DIR.

The repository holds one finished broadsheet page, entry.png. This program
checks that the file is a complete PNG with a 1024x1024 IHDR and a size of
at most 1 MiB, copies it byte-for-byte to the output directory, and then
verifies the copy with SHA-256. It uses only the standard library and no
network, so repeated runs produce identical bytes.
"""

import hashlib
import os
import shutil
import struct
import sys
from pathlib import Path

PNG_SIGNATURE = b"\x89PNG\r\n\x1a\n"
EXPECTED_SIZE = (1024, 1024)
MAX_BYTES = 1024 * 1024


def fail(message):
    print(f"error: {message}", file=sys.stderr)
    raise SystemExit(1)


def main():
    here = Path(__file__).resolve().parent
    source = here / "entry.png"

    output_dir_text = os.environ.get("MAKEFUN_OUTPUT_DIR")
    if not output_dir_text:
        fail("MAKEFUN_OUTPUT_DIR is not set")
    output_dir = Path(output_dir_text)
    destination = output_dir / "entry.png"

    if not source.is_file():
        fail(f"missing entry.png beside main.py: {source}")

    data = source.read_bytes()
    if len(data) > MAX_BYTES:
        fail(f"entry.png is {len(data)} bytes, over the 1 MiB limit")
    if len(data) < 24:
        fail("entry.png is too short to contain a PNG IHDR chunk")
    if data[:8] != PNG_SIGNATURE:
        fail("entry.png does not start with the PNG signature")

    ihdr_length = struct.unpack(">I", data[8:12])[0]
    ihdr_type = data[12:16]
    if ihdr_type != b"IHDR" or ihdr_length < 8:
        fail("entry.png is missing a valid IHDR chunk")

    width, height = struct.unpack(">II", data[16:24])
    if (width, height) != EXPECTED_SIZE:
        fail(f"entry.png is {width}x{height}, expected 1024x1024")

    output_dir.mkdir(parents=True, exist_ok=True)
    shutil.copyfile(source, destination)

    copied = destination.read_bytes()
    if hashlib.sha256(copied).digest() != hashlib.sha256(data).digest():
        fail("copied entry.png does not match the repository file")

    print(f"wrote {destination} ({len(copied)} bytes)")


if __name__ == "__main__":
    main()
