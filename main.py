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

def main(argv=None):
    import sys
    argv = sys.argv[1:] if argv is None else argv
    src = Path(__file__).resolve().with_name("entry.png")
    width, height, size = check_png(src)  # fail fast if corrupt
    if argv == ["--check"]:  # self-test: validate bundled image only
        print(f"{src}: {width}x{height}, {size} bytes, OK (check only)")
        return 0
    if argv:
        print("usage: main.py [--check]", file=sys.stderr)
        return 2
    dest = choose_dest(src)
    if dest.resolve() != src.resolve():
        tmp = dest.with_suffix(".png.tmp")
        try:
            shutil.copyfile(src, tmp)
            check_png(tmp)  # never publish an invalid copy
            tmp.replace(dest)  # atomic publish, no half-written entry
        finally:
            tmp.unlink(missing_ok=True)
    width, height, size = check_png(dest)
    print(f"{dest}: {width}x{height}, {size} bytes, OK")
    return 0

if __name__ == "__main__":
    raise SystemExit(main())
