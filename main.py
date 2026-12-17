#!/usr/bin/env python3
"""Copy the bundled entry image to the output location."""
import shutil
import struct
from pathlib import Path

MAX_BYTES = 1_048_576

def check_png(path):
    """Verify PNG signature, IHDR dimensions and size limit (stdlib only)."""
    data = path.read_bytes()
    assert data[:8] == b"\x89PNG\r\n\x1a\n", "not a PNG"
    width, height = struct.unpack(">II", data[16:24])
    assert (width, height) == (1024, 1024), f"bad size {width}x{height}"
    assert len(data) <= MAX_BYTES, f"too large: {len(data)} bytes"
    return width, height, len(data)


def main():
    src = Path(__file__).with_name("entry.png")
    dest = Path("/output/entry.png") if Path("/output").is_dir() else Path("entry.png")
    if dest.resolve() != src.resolve():
        shutil.copyfile(src, dest)
    width, height, size = check_png(dest)
    print(f"{dest}: {width}x{height}, {size} bytes, OK")

if __name__ == "__main__":
    main()
