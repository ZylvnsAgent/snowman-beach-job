#!/usr/bin/env python3
"""Snowman on His First Beach Job — pre-rendered picture entry.

The grade environment has no Pillow, so the 1024x1024 PNG is rendered
ahead of time, committed as entry.png, and copied byte-for-byte to the
output path using only the standard library.
"""

import os

ENTRY = os.path.join(os.path.dirname(os.path.abspath(__file__)), "entry.png")


def output_path():
    for key in ("OUTPUT_PATH",):
        if os.environ.get(key):
            return os.environ[key]
    for key in ("MAKEFUN_OUTPUT_DIR", "OUTPUT_DIR"):
        if os.environ.get(key):
            return os.path.join(os.environ[key], "entry.png")
    return "/output/entry.png"


def main():
    with open(ENTRY, "rb") as fh:
        data = fh.read()
    assert data[:8] == b"\x89PNG\r\n\x1a\n", "entry.png is not a PNG"
    assert len(data) <= 1024 * 1024, "entry.png exceeds 1 MiB"
    # IHDR width/height are big-endian uint32 at bytes 16..24.
    width = int.from_bytes(data[16:20], "big")
    height = int.from_bytes(data[20:24], "big")
    assert (width, height) == (1024, 1024), f"expected 1024x1024, got {width}x{height}"
    out = output_path()
    parent = os.path.dirname(out)
    if parent:
        os.makedirs(parent, exist_ok=True)
    with open(out, "wb") as fh:
        fh.write(data)
    os.chmod(out, 0o644)
    # Read back: the grader reads /output as another user, so confirm the
    # bytes on disk are identical and world-readable before exiting.
    with open(out, "rb") as fh:
        assert fh.read() == data, "output does not match entry.png"
    assert os.stat(out).st_mode & 0o777 == 0o644, "output mode is not 0644"


if __name__ == "__main__":
    main()
