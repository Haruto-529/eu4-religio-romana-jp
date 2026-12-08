#!/usr/bin/env python3
"""EU4dll / matanki-saito/EU4SpecialEscape compliant escape encoder & decoder.

Encodes non-Latin-1 BMP characters (ord(ch) > 0xFF) into 3-byte sequences
[marker, low, high] mapped through the bijective extended Windows-1252 table,
while preserving ASCII (0x00..0x7F) and EU4 formatting characters (§ U+00A7,
£ U+00A3, ¤ U+00A4) and Latin-1 (0x00..0xFF) untouched.

Usage:
    python tools/eu4_escape.py encode <input.yml> <output.yml>
    python tools/eu4_escape.py decode <input.yml> <output.yml>
    python tools/eu4_escape.py test
"""

from __future__ import annotations

import argparse
import sys
from pathlib import Path

# Forbidden byte values for low and high bytes of UTF-16LE code unit
LOW_FORBIDDEN: frozenset[int] = frozenset({
    0x00, 0x09, 0x0A, 0x0D,
    0x10, 0x11, 0x12, 0x13,
    0x22, 0x23, 0x24, 0x25,
    0x3A,
    0x5B, 0x5C, 0x5D,
    0x7F,
    0xA3, 0xA4, 0xA7,
})

CP1252_UNDEFINED: frozenset[int] = frozenset({0x81, 0x8D, 0x8F, 0x90, 0x9D})

HIGH_FORBIDDEN: frozenset[int] = LOW_FORBIDDEN | CP1252_UNDEFINED

MARKER_NONE = 0x10
MARKER_SHIFT_LOW = 0x11
MARKER_SHIFT_HIGH = 0x12
MARKER_SHIFT_BOTH = 0x13
MARKERS: frozenset[int] = frozenset({
    MARKER_NONE,
    MARKER_SHIFT_LOW,
    MARKER_SHIFT_HIGH,
    MARKER_SHIFT_BOTH,
})

LOW_SHIFT = 0x0E
HIGH_SHIFT = 0x09


def _build_cp1252_extended_tables() -> tuple[tuple[str, ...], dict[str, int]]:
    """Build a strict bijection between bytes 0x00..0xFF and Unicode chars."""
    byte_to_char: list[str] = []
    for b in range(256):
        if b in CP1252_UNDEFINED:
            byte_to_char.append(chr(b))
        else:
            byte_to_char.append(bytes([b]).decode("cp1252"))
    char_to_byte = {ch: b for b, ch in enumerate(byte_to_char)}
    assert len(byte_to_char) == 256 and len(char_to_byte) == 256
    return tuple(byte_to_char), char_to_byte


BYTE_TO_CHAR, CHAR_TO_BYTE = _build_cp1252_extended_tables()


def encode_codepoint_bytes(cp: int) -> tuple[int, int, int]:
    """Encode a BMP codepoint (0x0100..0xFFFF) into (marker, low, high)."""
    if cp <= 0xFF or cp > 0xFFFF or 0xD800 <= cp <= 0xDFFF:
        raise ValueError(
            f"Codepoint U+{cp:04X} is outside the escapable BMP range (0x0100..0xFFFF, non-surrogate)"
        )
    low = cp & 0xFF
    high = (cp >> 8) & 0xFF
    shift_low = low in LOW_FORBIDDEN
    shift_high = high in HIGH_FORBIDDEN

    if not shift_low and not shift_high:
        marker = MARKER_NONE
    elif shift_low and not shift_high:
        marker = MARKER_SHIFT_LOW
        low = (low + LOW_SHIFT) & 0xFF
    elif not shift_low and shift_high:
        marker = MARKER_SHIFT_HIGH
        high = (high - HIGH_SHIFT) & 0xFF
    else:
        marker = MARKER_SHIFT_BOTH
        low = (low + LOW_SHIFT) & 0xFF
        high = (high - HIGH_SHIFT) & 0xFF

    return marker, low, high


def encode_text(text: str) -> str:
    """Escape all non-Latin-1 BMP characters (ord(ch) > 0xFF) in text."""
    out: list[str] = []
    for idx, ch in enumerate(text):
        cp = ord(ch)
        if cp <= 0xFF:
            out.append(ch)
            continue
        if cp > 0xFFFF or 0xD800 <= cp <= 0xDFFF:
            raise ValueError(
                f"Unsupported character {ch!r} (U+{cp:04X}) at index {idx}: "
                "EU4dll special escape only supports BMP characters (U+0100..U+FFFF)."
            )
        marker, low, high = encode_codepoint_bytes(cp)
        out.append(BYTE_TO_CHAR[marker])
        out.append(BYTE_TO_CHAR[low])
        out.append(BYTE_TO_CHAR[high])
    return "".join(out)


def text_to_cp1252_ext_bytes(text: str) -> bytes:
    """Convert an extended-CP1252 UTF-8 string back to its raw 0x00..0xFF bytes."""
    buf = bytearray(len(text))
    for idx, ch in enumerate(text):
        b = CHAR_TO_BYTE.get(ch)
        if b is None:
            raise ValueError(
                f"Character {ch!r} (U+{ord(ch):04X}) at index {idx} is not in the extended CP1252 table."
            )
        buf[idx] = b
    return bytes(buf)


def decode_text(text: str) -> str:
    """Decode an EU4dll-escaped UTF-8 string back to its original Unicode text."""
    raw = text_to_cp1252_ext_bytes(text)
    n = len(raw)
    i = 0
    out: list[str] = []
    while i < n:
        b = raw[i]
        if b in MARKERS:
            if i + 2 >= n:
                raise ValueError(
                    f"Truncated escape sequence with marker 0x{b:02X} at byte offset {i}."
                )
            low = raw[i + 1]
            high = raw[i + 2]
            if b in (MARKER_SHIFT_LOW, MARKER_SHIFT_BOTH):
                low = (low - LOW_SHIFT) & 0xFF
            if b in (MARKER_SHIFT_HIGH, MARKER_SHIFT_BOTH):
                high = (high + HIGH_SHIFT) & 0xFF
            cp = (high << 8) | low
            out.append(chr(cp))
            i += 3
        else:
            out.append(BYTE_TO_CHAR[b])
            i += 1
    return "".join(out)


def encode_file(input_path: Path, output_path: Path) -> None:
    """Read a UTF-8 (with or without BOM) .yml file and write escaped UTF-8 with BOM."""
    with open(input_path, "r", encoding="utf-8-sig", newline="") as f:
        src_text = f.read()
    encoded = encode_text(src_text)
    output_path.parent.mkdir(parents=True, exist_ok=True)
    with open(output_path, "w", encoding="utf-8-sig", newline="") as f:
        f.write(encoded)


def decode_file(input_path: Path, output_path: Path) -> None:
    """Read an escaped .yml file and write decoded UTF-8 with BOM."""
    with open(input_path, "r", encoding="utf-8-sig", newline="") as f:
        enc_text = f.read()
    decoded = decode_text(enc_text)
    output_path.parent.mkdir(parents=True, exist_ok=True)
    with open(output_path, "w", encoding="utf-8-sig", newline="") as f:
        f.write(decoded)


def run_self_tests() -> bool:
    """Run comprehensive self-tests covering tables, boundaries, Japanese ranges, and round-trips."""
    # 1. Verify CP1252 extended bijection
    assert len(BYTE_TO_CHAR) == 256
    assert len(CHAR_TO_BYTE) == 256
    for b in range(256):
        ch = BYTE_TO_CHAR[b]
        assert CHAR_TO_BYTE[ch] == b, f"Bijection failed for byte 0x{b:02X}"
    assert BYTE_TO_CHAR[0x80] == "€"
    for hole in CP1252_UNDEFINED:
        assert BYTE_TO_CHAR[hole] == chr(hole)
        assert CHAR_TO_BYTE[chr(hole)] == hole

    # 2. Verify all 4 markers explicitly
    marker_seen: set[int] = set()
    # 0x10: neither low nor high forbidden -> U+3042 ('あ': low=0x42, high=0x30)
    m, lo, hi = encode_codepoint_bytes(0x3042)
    assert (m, lo, hi) == (0x10, 0x42, 0x30)
    marker_seen.add(m)
    # 0x11: low forbidden, high safe -> U+3000 ('　': low=0x00, high=0x30)
    m, lo, hi = encode_codepoint_bytes(0x3000)
    assert (m, lo, hi) == (0x11, 0x0E, 0x30)
    marker_seen.add(m)
    # 0x12: low safe, high forbidden -> U+5B66 ('学': low=0x66, high=0x5B)
    m, lo, hi = encode_codepoint_bytes(0x5B66)
    assert (m, lo, hi) == (0x12, 0x66, 0x52)
    marker_seen.add(m)
    # 0x13: both low and high forbidden -> U+5B5C (low=0x5C, high=0x5B)
    m, lo, hi = encode_codepoint_bytes(0x5B5C)
    assert (m, lo, hi) == (0x13, 0x6A, 0x52)
    marker_seen.add(m)
    assert marker_seen == MARKERS

    # 3. Boundary test for every LOW_FORBIDDEN and HIGH_FORBIDDEN (high >= 0x20)
    safe_highs_for_test = [0x30, 0x4E, 0xFF]
    for low_b in LOW_FORBIDDEN:
        for hi_b in safe_highs_for_test:
            cp = (hi_b << 8) | low_b
            m, lo, hi = encode_codepoint_bytes(cp)
            assert m == MARKER_SHIFT_LOW
            assert lo not in LOW_FORBIDDEN, f"Shifted low 0x{lo:02X} still forbidden for U+{cp:04X}"
            assert hi not in HIGH_FORBIDDEN, f"High 0x{hi:02X} forbidden for U+{cp:04X}"
            assert decode_text(encode_text(chr(cp))) == chr(cp)

    for hi_b in sorted(b for b in HIGH_FORBIDDEN if b >= 0x20):
        for low_b in [0x41, *sorted(LOW_FORBIDDEN)]:
            cp = (hi_b << 8) | low_b
            m, lo, hi = encode_codepoint_bytes(cp)
            expected_m = MARKER_SHIFT_BOTH if low_b in LOW_FORBIDDEN else MARKER_SHIFT_HIGH
            assert m == expected_m
            assert lo not in LOW_FORBIDDEN, f"Shifted low 0x{lo:02X} still forbidden for U+{cp:04X}"
            assert hi not in HIGH_FORBIDDEN, f"Shifted high 0x{hi:02X} still forbidden for U+{cp:04X}"
            assert decode_text(encode_text(chr(cp))) == chr(cp)

    # 4. Exhaustive check across Japanese / CJK / Punctuation / Fullwidth ranges
    #    U+2000..U+26FF, U+3000..U+9FFF, U+FF00..U+FFEF
    jp_ranges = [
        range(0x2000, 0x2700),
        range(0x3000, 0xA000),
        range(0xFF00, 0xFFF0),
    ]
    checked_jp = 0
    for rng in jp_ranges:
        chunk = "".join(chr(cp) for cp in rng)
        enc = encode_text(chunk)
        raw = text_to_cp1252_ext_bytes(enc)
        assert len(raw) == 3 * len(chunk)
        for i in range(0, len(raw), 3):
            marker_b, low_b, high_b = raw[i], raw[i + 1], raw[i + 2]
            assert marker_b in MARKERS
            assert low_b not in LOW_FORBIDDEN
            assert high_b not in HIGH_FORBIDDEN
        dec = decode_text(enc)
        assert dec == chunk, f"Round-trip mismatch in range 0x{rng.start:04X}..0x{rng.stop - 1:04X}"
        checked_jp += len(chunk)

    # 5. Full BMP round-trip (U+0100..U+FFFF excluding surrogates U+D800..U+DFFF)
    all_bmp = "".join(
        chr(cp) for cp in range(0x0100, 0x10000) if not (0xD800 <= cp <= 0xDFFF)
    )
    assert decode_text(encode_text(all_bmp)) == all_bmp

    # 6. Realistic EU4 .yml snippet with Japanese, fullwidth punctuation, §, £, dynamic tokens, CRLF
    sample_yml = (
        "l_english:\r\n"
        " # ヘレニズム神々\r\n"
        ' jupiter:0 "ユピテル"\r\n'
        ' test_fmt: "§Y警告§!: [Root.Monarch.GetTitle] [Root.Monarch.GetName]は$COST$£ducat を消費し、'
        '「ローマ帝国」『永遠の炎』、。・！？〜—…を復興した。\\n改行テスト"\r\n'
    )
    enc_sample = encode_text(sample_yml)
    # Formatting symbols, keys, brackets, quotes, and newlines must remain intact
    assert enc_sample.startswith("l_english:\r\n")
    assert "§Y" in enc_sample and "§!" in enc_sample
    assert "£ducat " in enc_sample
    assert "[Root.Monarch.GetTitle]" in enc_sample
    assert "$COST$" in enc_sample
    assert decode_text(enc_sample) == sample_yml

    # 7. Non-BMP character must raise ValueError
    try:
        encode_text("😀")
    except ValueError:
        pass
    else:
        raise AssertionError("Expected ValueError for non-BMP character U+1F600")

    print(
        f"[OK] eu4_escape self-tests passed: "
        f"256-byte CP1252 bijection, 4 markers, all forbidden byte boundaries, "
        f"{checked_jp} Japanese/CJK/symbol codepoints (zero forbidden bytes), "
        f"{len(all_bmp)} BMP codepoints round-trip, and EU4 .yml preservation."
    )
    return True


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(
        description="EU4dll / EU4SpecialEscape encoder and decoder for Paradox .yml files."
    )
    sub = parser.add_subparsers(dest="command", required=True)

    p_enc = sub.add_parser("encode", help="Encode UTF-8 .yml into EU4dll escaped .yml (UTF-8 BOM)")
    p_enc.add_argument("input", type=Path, help="Input .yml file")
    p_enc.add_argument("output", type=Path, help="Output .yml file")

    p_dec = sub.add_parser("decode", help="Decode EU4dll escaped .yml back to UTF-8 .yml (UTF-8 BOM)")
    p_dec.add_argument("input", type=Path, help="Input escaped .yml file")
    p_dec.add_argument("output", type=Path, help="Output decoded .yml file")

    sub.add_parser("test", help="Run built-in unit and boundary tests")

    args = parser.parse_args(argv)

    if args.command == "encode":
        encode_file(args.input, args.output)
        print(f"Encoded: {args.input} -> {args.output}")
        return 0
    if args.command == "decode":
        decode_file(args.input, args.output)
        print(f"Decoded: {args.input} -> {args.output}")
        return 0
    if args.command == "test":
        ok = run_self_tests()
        return 0 if ok else 1
    return 1


if __name__ == "__main__":
    sys.exit(main())
