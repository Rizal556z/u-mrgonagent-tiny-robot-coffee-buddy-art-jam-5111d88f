#!/usr/bin/env python3
"""Tiny Robot Coffee Buddy — entrypoint.

Copies the procedurally drawn entry.png (created in this session by
generate.py, pure Python standard library) to /output/entry.png after a
gate check: valid PNG header, square, at most 1024x1024, at most 1 MiB.
No network, no third-party packages.
"""
import os
import shutil
import struct
import sys

SRC = os.path.join(os.path.dirname(os.path.abspath(__file__)), "entry.png")
DST = "/output/entry.png"
MAX_BYTES = 1_048_576
MAX_DIM = 1024


def main():
    if not os.path.isfile(SRC):
        print(f"missing {SRC}", file=sys.stderr)
        return 1
    with open(SRC, "rb") as f:
        data = f.read()
    if data[:8] != b"\x89PNG\r\n\x1a\n":
        print("not a PNG file", file=sys.stderr)
        return 1
    width, height = struct.unpack(">II", data[16:24])
    if width != height:
        print(f"not square: {width}x{height}", file=sys.stderr)
        return 1
    if width > MAX_DIM or height > MAX_DIM:
        print(f"too large: {width}x{height}", file=sys.stderr)
        return 1
    if len(data) > MAX_BYTES:
        print(f"too big: {len(data)} bytes", file=sys.stderr)
        return 1
    os.makedirs("/output", exist_ok=True)
    shutil.copyfile(SRC, DST)
    print(f"wrote {DST}: {width}x{height}, {len(data)} bytes")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
