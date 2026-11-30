"""Cutest Cat Picture Showdown entry: ship the AI cat picture in entry.png."""
import os
import struct

MAX_BYTES = 1_048_576
MAX_SIDE = 1024
SOURCE = os.path.join(os.path.dirname(os.path.abspath(__file__)), "entry.png")
TARGET = "/output/entry.png"


def image_size(data):
    if data[:8] == b"\x89PNG\r\n\x1a\n":
        return "PNG", struct.unpack(">II", data[16:24])
    if data[:2] != b"\xff\xd8":
        raise ValueError("not a PNG or JPEG")
    pos = 2
    while pos < len(data):
        if data[pos] != 0xFF:
            raise ValueError("bad JPEG marker")
        while data[pos + 1] == 0xFF:  # skip 0xFF fill bytes
            pos += 1
        marker = data[pos + 1]
        if marker in (0xC0, 0xC1, 0xC2):
            height, width = struct.unpack(">HH", data[pos + 5:pos + 9])
            return "JPEG", (width, height)
        if marker in (0x01, 0xD8, 0xD9) or 0xD0 <= marker <= 0xD7:
            pos += 2  # standalone marker, carries no length field
            continue
        pos += 2 + struct.unpack(">H", data[pos + 2:pos + 4])[0]
    raise ValueError("no JPEG frame found")


def main():
    with open(SOURCE, "rb") as handle:
        data = handle.read()
    if len(data) > MAX_BYTES:
        raise SystemExit(f"entry.png is {len(data)} bytes, over the 1 MiB cap")
    kind, (width, height) = image_size(data)
    if width > MAX_SIDE or height > MAX_SIDE:
        raise SystemExit(f"entry.png is {width}x{height}, over the 1024px cap")
    os.makedirs(os.path.dirname(TARGET), exist_ok=True)
    with open(TARGET, "wb") as handle:
        handle.write(data)
    print(f"wrote {TARGET}: {kind} {width}x{height}, {len(data)} bytes")


if __name__ == "__main__":
    main()
