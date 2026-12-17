#!/usr/bin/env python3
"""Copy the bundled entry image to the output location."""
import binascii
import shutil
import struct
from pathlib import Path

MAX_BYTES = 1_048_576
PNG_SIGNATURE = b"\x89PNG\r\n\x1a\n"

def check_png(path):
    """Verify PNG signature, IHDR chunk (incl. CRC), dimensions, size."""
    if not path.is_file():
        raise FileNotFoundError(f"entry image not found: {path}")
    data = path.read_bytes()
    if len(data) < 33:
        raise ValueError(f"{path}: truncated PNG ({len(data)} bytes)")
    if data[:8] != PNG_SIGNATURE:
        raise ValueError(f"{path}: bad PNG signature {data[:8]!r}")
    ihdr_len, ihdr_type = struct.unpack(">I4s", data[8:16])
    if ihdr_type != b"IHDR" or ihdr_len != 13:
        raise ValueError(f"{path}: first chunk is not a 13-byte IHDR")
    stored_crc, = struct.unpack(">I", data[29:33])
    if binascii.crc32(data[12:29]) & 0xFFFFFFFF != stored_crc:
        raise ValueError(f"{path}: IHDR CRC mismatch (corrupt header)")
    width, height = struct.unpack(">II", data[16:24])
    if (width, height) != (1024, 1024):
        raise ValueError(f"{path}: expected 1024x1024, got {width}x{height}")
    if len(data) > MAX_BYTES:
        raise ValueError(f"{path}: {len(data)} bytes exceeds 1 MiB limit")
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
