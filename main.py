"""Write the entry picture to /output/entry.png.

The picture: a golden retriever sits tall on a sofa it has just destroyed,
a puff of stuffing on its head, gazing at the ceiling and whistling.
entry_image.jpg is built from source_art.jpg (made with an image model) by
compose.py. This program uses only the standard library: it checks the file
against the gate and publishes it.
"""

import os
from pathlib import Path

ASSET_NAME = "entry_image.jpg"
OUTPUT_PATH = "/output/entry.png"
MAX_BYTES = 1_048_576
EXPECTED_SIZE = (1024, 1024)


def read_jpeg_dimensions(data: bytes) -> tuple[int, int]:
    """Parse width and height from a JPEG Start-Of-Frame marker."""
    if not (data.startswith(b"\xff\xd8") and data.endswith(b"\xff\xd9")):
        raise ValueError("image is not a complete JPEG")
    pos = 2
    end = len(data)
    while pos + 4 <= end:
        while pos < end and data[pos] == 0xFF:
            pos += 1
        if pos >= end:
            break
        marker = data[pos]
        pos += 1
        if marker in (0xD8, 0xD9, 0x01) or 0xD0 <= marker <= 0xD7:
            continue
        if pos + 2 > end:
            break
        seg_len = int.from_bytes(data[pos : pos + 2], "big")
        if marker in (0xC0, 0xC1, 0xC2):
            height = int.from_bytes(data[pos + 3 : pos + 5], "big")
            width = int.from_bytes(data[pos + 5 : pos + 7], "big")
            return width, height
        pos += seg_len
    raise ValueError("JPEG SOF marker not found")


def check_gate(data: bytes) -> None:
    """Stop before writing anything the sealed scorer would refuse."""
    if len(data) > MAX_BYTES:
        raise SystemExit(f"image exceeds 1 MiB gate: {len(data)} bytes")
    dims = read_jpeg_dimensions(data)
    if dims != EXPECTED_SIZE:
        raise SystemExit(f"image dimensions {dims} != {EXPECTED_SIZE}")


def publish(data: bytes, target: Path) -> None:
    """Write through a temporary file so the target is never half written."""
    target.parent.mkdir(parents=True, exist_ok=True)
    partial = target.with_name(target.name + ".part")
    partial.write_bytes(data)
    partial.replace(target)


def main() -> None:
    data = Path(__file__).resolve().with_name(ASSET_NAME).read_bytes()
    check_gate(data)
    # The gate accepts PNG or JPEG bytes under this name. ENTRY_PATH is for
    # local runs, where /output does not exist.
    publish(data, Path(os.environ.get("ENTRY_PATH", OUTPUT_PATH)))


if __name__ == "__main__":
    main()
