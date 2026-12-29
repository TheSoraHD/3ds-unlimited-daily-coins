#!/usr/bin/env python3
"""Build a Luma3DS code.ips that removes the 3DS HOME Menu's 10 Play Coins a day limit.

Usage: python3 make_patch.py <HOME Menu .code or decrypted .app> [code.ips]

The input file is only read. The 300 coin maximum is left alone. If the HOME
Menu code is not exactly what this tool expects, nothing is written.
"""
import hashlib
import struct
import sys

# First instructions of the coin calculation, used to find it.
SIGNATURE = struct.pack("<4I", 0xE1D431D3, 0xE1D421D2, 0xE1D411F0, 0xE28D0018)
# (offset, instructions checked, index of the one to change, new instruction,
#  SHA-256 of the original instructions checked)
CHANGES = (
    # At 10+ coins today the whole calculation is skipped: never skip it.
    (0x60, 4, 2, 0xEA00001A,
     "b05583e0ac1e304c3522f7cbfa1761b5b9eaddfdda016a1e30cb749a6688ead3"),
    # Steps already paid for are read as 16 bits: keep the full value, so that
    # walking past 65,535 steps in a day does not pay extra coins.
    (0x15C, 4, 2, 0xE1A00000,
     "175a832c0dd4f27e590308f1449b75ed2f964ef4aba5b55062a413406fa78603"),
    # New coins are clamped to what is left up to 10: never clamp them.
    (0x188, 15, 8, 0xEA000004,
     "9f2de4d6a8e2eb98451471d4678bd0683be55204797c30499e33e4c7a54a71bf"),
)


def decompress(d):
    """Backward LZSS, as used by compressed 3DS .code sections."""
    end_word, extra = struct.unpack_from("<II", d, len(d) - 8)
    comp, foot = end_word & 0xFFFFFF, end_word >> 24
    if not 8 <= foot <= comp <= len(d):
        raise ValueError("the compressed .code is not valid")
    s = bytearray(d) + bytearray(extra)
    pos, stop, out = len(d) - foot, len(d) - comp, len(s)
    while pos > stop:
        pos -= 1
        control = d[pos]
        for bit in range(7, -1, -1):
            if pos <= stop:
                break
            if control >> bit & 1:
                pos -= 2
                v = d[pos] | d[pos + 1] << 8
                n, dist = (v >> 12) + 3, (v & 0xFFF) + 3
                if pos < stop or out < n or out + dist > len(s):
                    raise ValueError("the compressed .code is not valid")
                for _ in range(n):
                    out -= 1
                    s[out] = s[out + dist]
            else:
                pos -= 1
                out -= 1
                if out < 0:
                    raise ValueError("the compressed .code is not valid")
                s[out] = d[pos]
    return bytes(s)


def read_code(data):
    """Return the .code from a decrypted .app (NCCH), or data if it already is one."""
    if data[0x100:0x104] != b"NCCH":
        return data
    if not data[0x18F] & 4:
        raise ValueError("the .app is encrypted; use GodMode9's \"Extract .code\"")
    compressed = data[0x20D] & 1
    exefs = struct.unpack_from("<I", data, 0x1A0)[0] * 0x200
    for i in range(10):
        name, offset, size = struct.unpack_from("<8sII", data, exefs + i * 16)
        if name.rstrip(b"\0") == b".code":
            start = exefs + 0x200 + offset
            code = data[start:start + size]
            if len(code) != size or size < 8:
                raise ValueError("the .app is incomplete")
            return decompress(code) if compressed else code
    raise ValueError("the .app has no .code; try the largest one")


def make_patch(code):
    """Return (ips, changed offsets)."""
    base = code.find(SIGNATURE)
    if base < 0 or base % 4 or code.find(SIGNATURE, base + 1) >= 0:
        raise ValueError("could not find the coin calculation (wrong or encrypted file?)")
    ips, offsets = b"PATCH", []
    for offset, count, index, new, digest in CHANGES:
        start = base + offset
        if hashlib.sha256(code[start:start + count * 4]).hexdigest() != digest:
            raise ValueError("unexpected code at 0x%X" % start)
        target = start + index * 4
        if target > 0xFFFFFF:
            raise ValueError("offset too large for IPS")
        offsets.append(target)
        ips += target.to_bytes(3, "big") + (4).to_bytes(2, "big") + struct.pack("<I", new)
    return ips + b"EOF", offsets


def main():
    if len(sys.argv) not in (2, 3):
        sys.exit(__doc__)
    with open(sys.argv[1], "rb") as f:
        data = f.read()
    try:
        ips, offsets = make_patch(read_code(data))
    except (ValueError, IndexError, struct.error) as e:
        sys.exit("Nothing was written: %s." % e)
    out = sys.argv[2] if len(sys.argv) == 3 else "code.ips"
    with open(out, "wb") as f:
        f.write(ips)
    print("Wrote %s: %d instructions changed, at %s."
          % (out, len(offsets), ", ".join(hex(o) for o in offsets)))


if __name__ == "__main__":
    main()
