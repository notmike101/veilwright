"""Regression checks against a successful private DE cook. No file changes."""
from pathlib import Path
import struct
import sys

from cook import compare, inputs


def reject(obj, data, count, message):
    try:
        compare(obj, data, count)
    except ValueError as error:
        if message not in str(error):
            raise
        return
    raise AssertionError("Accepted " + message)


def check(folder, result):
    for part in inputs(folder):
        name, count = part["name"], part["triangles"]
        obj = (folder / (name + ".obj")).read_bytes()
        data = (result / (name + ".bin")).read_bytes()
        vertices, indices = compare(obj, data, count)
        reject(obj, data[1:], count, "version")
        reject(obj, data[:indices + count*6 - 1], count, "Truncated")
        for offset, message in [(256, "counts"), (672, "pose"), (716, "scale"), (976, "pose")]:
            changed = bytearray(data)
            struct.pack_into("<f", changed, offset, 2)
            reject(obj, changed, count, message)
        reflected = bytearray(data)
        start = indices - ((vertices*12 + 15) & ~15)
        for index in range(vertices):
            reflected[start + index*12 + 11] ^= 128
        reject(obj, reflected, count, "Vertex")
        a, b, c = struct.unpack_from("<3H", data, indices)
        for face in [(a, c, b), (a, b, vertices)]:
            changed = bytearray(data)
            struct.pack_into("<3H", changed, indices, *face)
            reject(obj, changed, count, "winding")
        print(name, "accepted intact mesh, rejected nine corruptions")


if __name__ == "__main__":
    check(*map(Path, sys.argv[1:]))
