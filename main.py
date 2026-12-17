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


def choose_dest(src):
    """Prefer /output/entry.png; fall back to ./entry.png if unwritable."""
    out = Path("/output")
    try:
        out.mkdir(parents=True, exist_ok=True)
        probe = out / ".write-test"
        probe.write_bytes(b"")
        probe.unlink()
        return out / "entry.png"
    except OSError:
        return Path.cwd() / "entry.png"

def main():
    src = Path(__file__).resolve().with_name("entry.png")
    check_png(src)  # fail fast if the bundled image is corrupt
    dest = choose_dest(src)
    if dest.resolve() != src.resolve():
        tmp = dest.with_suffix(".png.tmp")
        shutil.copyfile(src, tmp)
        tmp.replace(dest)  # atomic publish, no half-written entry
    width, height, size = check_png(dest)
    print(f"{dest}: {width}x{height}, {size} bytes, OK")

if __name__ == "__main__":
    main()
