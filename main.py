#!/usr/bin/env python3
"""Eight Arms, One Ramen Pot — write the square illustration to /output/entry.png.

The artwork (entry.png, 1024x1024) ships in this repository; this program
copies it byte-for-byte to the output location the competition expects.
"""

import os
import shutil
import struct
from pathlib import Path

PNG_SIGNATURE = b"\x89PNG\r\n\x1a\n"
EXPECTED_SIZE = (1024, 1024)
MAX_BYTES = 1024 * 1024


def check_png(path: Path) -> None:
    """Fail loudly if the bundled artwork is not a valid 1024x1024 PNG <= 1 MiB."""
    data = path.read_bytes()
    if not data.startswith(PNG_SIGNATURE):
        raise ValueError(f"{path} is not a PNG file")
    width, height = struct.unpack(">II", data[16:24])  # IHDR width/height
    if (width, height) != EXPECTED_SIZE:
        raise ValueError(f"expected {EXPECTED_SIZE}, got {(width, height)}")
    if len(data) > MAX_BYTES:
        raise ValueError(f"image is {len(data)} bytes, over the 1 MiB limit")


def output_path() -> Path:
    override = os.environ.get("OUTPUT_DIR")
    if override:
        return Path(override) / "entry.png"
    return Path("/output/entry.png")


def main() -> None:
    source = Path(__file__).resolve().parent / "entry.png"
    check_png(source)
    dest = output_path()
    try:
        dest.parent.mkdir(parents=True, exist_ok=True)
        shutil.copyfile(source, dest)
    except OSError:
        if os.environ.get("OUTPUT_DIR"):
            raise
        # Local run without permission to create /output: fall back nearby.
        dest = Path.cwd() / "output" / "entry.png"
        dest.parent.mkdir(parents=True, exist_ok=True)
        shutil.copyfile(source, dest)
    print(f"wrote {dest} ({dest.stat().st_size} bytes)")


if __name__ == "__main__":
    main()
