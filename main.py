#!/usr/bin/env python3
"""Copy the bundled entry image to the output location."""
import shutil
from pathlib import Path

def main():
    src = Path(__file__).with_name("entry.png")
    dest = Path("/output/entry.png") if Path("/output").is_dir() else Path("entry.png")
    if dest.resolve() != src.resolve():
        shutil.copyfile(src, dest)
    print(dest)

if __name__ == "__main__":
    main()
