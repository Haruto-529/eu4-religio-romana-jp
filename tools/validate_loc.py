#!/usr/bin/env python3
"""Paradox EU4 .yml localisation validator for Religio Romana JP translation.

Validates a translated localisation file against the original mod's English file:
  1. UTF-8 BOM presence and valid UTF-8 encoding
  2. First line is `l_english:`
  3. Key coverage (missing keys -> error, duplicate keys -> error, extra keys -> info),
     with dedicated handling for the upstream typo on line 76
     (`etate_pontiffs_reduce_war_exhaustion_desc` vs `estate_pontiffs_reduce_war_exhaustion_desc`)
  4. Entry syntax (`KEY(:digits)? "..."`) and no unescaped `"` inside translated values
  5. Dynamic token & formatting preservation (`[...]`, `$...$`, `§...§!`, `£...`)
     with English pronoun tokens downgraded to warnings when omitted

Usage:
    python tools/validate_loc.py
    python tools/validate_loc.py --orig 2986242001/localisation/hellenic_l_english.yml --src src/localisation/hellenic_l_english.yml
    python tools/validate_loc.py --typo-mode allow-replace
"""

from __future__ import annotations

import argparse
import re
import sys
from collections import Counter
from dataclasses import dataclass, field
from pathlib import Path

DEFAULT_ORIG = Path("2986242001/localisation/hellenic_l_english.yml")
DEFAULT_SRC = Path("src/localisation/hellenic_l_english.yml")

# Known upstream typo key -> fixed key mapping
KNOWN_TYPO_KEYS: dict[str, str] = {
    "etate_pontiffs_reduce_war_exhaustion_desc": "estate_pontiffs_reduce_war_exhaustion_desc",
}

PRONOUN_SUFFIXES: tuple[str, ...] = (
    "GetHerHis",
    "GetHisHer",
    "GetSheHe",
    "GetHeShe",
    "GetHerHim",
    "GetHimHer",
    "GetHerselfHimself",
    "GetHimselfHerself",
    "GetHerHisCap",
    "GetHisHerCap",
    "GetSheHeCap",
    "GetHeSheCap",
    "GetHerHimCap",
    "GetHimHerCap",
)

KEY_HEADER_RE = re.compile(r"^\s*([A-Za-z0-9_.\-]+):(\d*)\s+(.*)$")
LENIENT_ENTRY_RE = re.compile(r'^\s*([A-Za-z0-9_.\-]+):(\d*)\s+"(.*)"\s*(?:#.*)?$')
BRACKET_TOKEN_RE = re.compile(r"\[[^\]]+\]")
DOLLAR_TOKEN_RE = re.compile(r"\$[A-Za-z0-9_.\-]+(?:\|[^$]+)?\$")
SECTION_CODE_RE = re.compile(r"§(.)")
POUND_ICON_RE = re.compile(r"£([A-Za-z0-9_]+)(?:£|\b)")


@dataclass(frozen=True)
class LocEntry:
    line_no: int
    key: str
    version: str
    value: str


@dataclass(frozen=True)
class Issue:
    severity: str  # "ERROR" | "WARNING" | "INFO"
    line_no: int | None
    key: str | None
    message: str

    def format(self) -> str:
        loc = f"L{self.line_no}" if self.line_no is not None else "-"
        k = f" [{self.key}]" if self.key else ""
        return f"[{self.severity}] {loc}{k}: {self.message}"


@dataclass
class ValidationResult:
    orig_path: Path
    src_path: Path
    orig_key_count: int = 0
    src_key_count: int = 0
    issues: list[Issue] = field(default_factory=list)

    def add(self, severity: str, message: str, line_no: int | None = None, key: str | None = None) -> None:
        self.issues.append(Issue(severity=severity, line_no=line_no, key=key, message=message))

    @property
    def errors(self) -> list[Issue]:
        return [i for i in self.issues if i.severity == "ERROR"]

    @property
    def warnings(self) -> list[Issue]:
        return [i for i in self.issues if i.severity == "WARNING"]

    @property
    def infos(self) -> list[Issue]:
        return [i for i in self.issues if i.severity == "INFO"]

    @property
    def ok(self) -> bool:
        return len(self.errors) == 0


def is_pronoun_token(token: str) -> bool:
    """Return True if a bracket token like [Root.Monarch.GetHerHis] is an English pronoun."""
    if not (token.startswith("[") and token.endswith("]")):
        return False
    inner = token[1:-1]
    last = inner.rsplit(".", 1)[-1]
    return last in PRONOUN_SUFFIXES


def parse_original_yml(path: Path) -> tuple[dict[str, LocEntry], list[str]]:
    """Leniently parse the original mod's .yml file (tolerates upstream unescaped quotes)."""
    text = path.read_text(encoding="utf-8-sig")
    lines = text.splitlines()
    entries: dict[str, LocEntry] = {}
    notes: list[str] = []
    for idx, line in enumerate(lines, start=1):
        stripped = line.strip()
        if idx == 1 and stripped == "l_english:":
            continue
        if not stripped or stripped.startswith("#"):
            continue
        m = LENIENT_ENTRY_RE.match(line)
        if not m:
            notes.append(f"Original file L{idx}: could not parse line: {line[:80]!r}")
            continue
        key, version, value = m.groups()
        entries[key] = LocEntry(line_no=idx, key=key, version=version, value=value)
    return entries, notes


def _parse_strict_quoted_value(rest: str) -> tuple[str | None, str | None]:
    """Parse `"..." (# comment)?` strictly, rejecting unescaped quotes inside the value.

    Returns (extracted_value_or_none, error_message_or_none).
    Even when an unescaped quote error is detected, returns a best-effort value
    so downstream token checks can still run.
    """
    if not rest.startswith('"'):
        return None, "Value must start with a double quote '\"'."

    escaped = False
    first_close: int | None = None
    for i in range(1, len(rest)):
        ch = rest[i]
        if escaped:
            escaped = False
            continue
        if ch == "\\":
            escaped = True
            continue
        if ch == '"':
            first_close = i
            break

    if first_close is None:
        return None, "Unterminated string literal (missing closing '\"')."

    trailing = rest[first_close + 1 :].strip()
    if not trailing or trailing.startswith("#"):
        return rest[1:first_close], None

    # Trailing non-comment content after first closing quote:
    # check if there is another quote later (classic unescaped inner quote).
    last_quote = rest.rfind('"')
    if last_quote > first_close:
        after_last = rest[last_quote + 1 :].strip()
        best_effort = rest[1:last_quote]
        if not after_last or after_last.startswith("#"):
            return best_effort, "Unescaped double quote '\"' found inside string value."
        return best_effort, "Unescaped double quote '\"' and trailing garbage after value."

    return rest[1:first_close], f"Unexpected trailing characters after closing quote: {trailing!r}"


def _check_brackets_balanced(value: str) -> str | None:
    depth = 0
    for idx, ch in enumerate(value):
        if ch == "[":
            if depth > 0:
                return f"Nested '[' at offset {idx}"
            depth += 1
            if idx + 1 < len(value) and value[idx + 1] == "]":
                return f"Empty bracket token '[]' at offset {idx}"
        elif ch == "]":
            if depth == 0:
                return f"Unmatched ']' at offset {idx}"
            depth -= 1
    if depth != 0:
        return "Unclosed '[' bracket token"
    return None


def _check_tokens(
    orig_val: str,
    trans_val: str,
    line_no: int,
    key: str,
    result: ValidationResult,
) -> None:
    # 0. Non-BMP / raw marker sanity checks
    for ch in trans_val:
        cp = ord(ch)
        if cp > 0xFFFF or 0xD800 <= cp <= 0xDFFF:
            result.add(
                "ERROR",
                f"Non-BMP character {ch!r} (U+{cp:04X}) is unsupported by EU4dll escape.",
                line_no=line_no,
                key=key,
            )
            break
    if any(ord(ch) in (0x10, 0x11, 0x12, 0x13) for ch in trans_val):
        result.add(
            "WARNING",
            "Raw EU4 escape marker byte (0x10..0x13) detected in source translation file.",
            line_no=line_no,
            key=key,
        )

    # 1. Bracket tokens [...]
    bracket_err = _check_brackets_balanced(trans_val)
    if bracket_err:
        result.add("ERROR", f"Bracket syntax error: {bracket_err}.", line_no=line_no, key=key)

    orig_brackets = Counter(BRACKET_TOKEN_RE.findall(orig_val))
    trans_brackets = Counter(BRACKET_TOKEN_RE.findall(trans_val))

    for tok in sorted(trans_brackets):
        if tok not in orig_brackets:
            result.add(
                "ERROR",
                f"Unexpected or malformed bracket token {tok!r} not present in original.",
                line_no=line_no,
                key=key,
            )

    for tok in sorted(orig_brackets):
        o_cnt = orig_brackets[tok]
        t_cnt = trans_brackets.get(tok, 0)
        if t_cnt == 0:
            if is_pronoun_token(tok):
                result.add(
                    "WARNING",
                    f"English pronoun token {tok!r} omitted in translation.",
                    line_no=line_no,
                    key=key,
                )
            else:
                result.add(
                    "ERROR",
                    f"Required dynamic token {tok!r} is missing in translation.",
                    line_no=line_no,
                    key=key,
                )
        elif t_cnt != o_cnt and not is_pronoun_token(tok):
            result.add(
                "WARNING",
                f"Dynamic token {tok!r} count differs (orig: {o_cnt}, trans: {t_cnt}).",
                line_no=line_no,
                key=key,
            )

    # 2. Dollar variables $VAR$ / $VAR|fmt$
    orig_dollars = Counter(DOLLAR_TOKEN_RE.findall(orig_val))
    trans_dollars = Counter(DOLLAR_TOKEN_RE.findall(trans_val))
    leftover_dollar = DOLLAR_TOKEN_RE.sub("", trans_val)
    if "$" in leftover_dollar:
        result.add("ERROR", "Unbalanced or malformed '$' variable token.", line_no=line_no, key=key)

    for tok in sorted(trans_dollars):
        if tok not in orig_dollars:
            result.add(
                "ERROR",
                f"Unexpected '$' variable {tok!r} not present in original.",
                line_no=line_no,
                key=key,
            )
    for tok in sorted(orig_dollars):
        o_cnt = orig_dollars[tok]
        t_cnt = trans_dollars.get(tok, 0)
        if t_cnt == 0:
            result.add(
                "ERROR",
                f"Required '$' variable {tok!r} is missing in translation.",
                line_no=line_no,
                key=key,
            )
        elif t_cnt != o_cnt:
            result.add(
                "WARNING",
                f"'$' variable {tok!r} count differs (orig: {o_cnt}, trans: {t_cnt}).",
                line_no=line_no,
                key=key,
            )

    # 3. Color/formatting codes §X ... §!
    if trans_val.endswith("§"):
        result.add("ERROR", "Dangling '§' formatting prefix at end of value.", line_no=line_no, key=key)
    orig_sec = SECTION_CODE_RE.findall(orig_val)
    trans_sec = SECTION_CODE_RE.findall(trans_val)
    orig_open = sum(1 for c in orig_sec if c != "!")
    orig_close = sum(1 for c in orig_sec if c == "!")
    trans_open = sum(1 for c in trans_sec if c != "!")
    trans_close = sum(1 for c in trans_sec if c == "!")

    if orig_open > 0 and trans_open == 0:
        result.add(
            "ERROR",
            f"Color/formatting code '§...' from original is missing (orig had {orig_open}).",
            line_no=line_no,
            key=key,
        )
    if orig_close > 0 and trans_close == 0:
        result.add(
            "ERROR",
            "Closing formatting reset '§!' from original is missing.",
            line_no=line_no,
            key=key,
        )
    if trans_open > 0 and trans_close == 0 and orig_close >= orig_open:
        result.add(
            "ERROR",
            "Opened '§' color tag without matching '§!' reset.",
            line_no=line_no,
            key=key,
        )

    # 4. Icon codes £icon / £icon£
    leftover_pound = POUND_ICON_RE.sub("", trans_val)
    if "£" in leftover_pound:
        result.add("ERROR", "Malformed or bare '£' icon code.", line_no=line_no, key=key)

    orig_icons = Counter(POUND_ICON_RE.findall(orig_val))
    trans_icons = Counter(POUND_ICON_RE.findall(trans_val))
    for icon in sorted(orig_icons):
        if trans_icons.get(icon, 0) == 0:
            result.add(
                "ERROR",
                f"Required icon '£{icon}' is missing in translation.",
                line_no=line_no,
                key=key,
            )
    for icon in sorted(trans_icons):
        if icon not in orig_icons:
            result.add(
                "WARNING",
                f"Extra icon '£{icon}' not present in original.",
                line_no=line_no,
                key=key,
            )


def validate_files(
    orig_path: Path,
    src_path: Path,
    typo_mode: str = "strict",
) -> ValidationResult:
    """Validate translated file `src_path` against original file `orig_path`."""
    result = ValidationResult(orig_path=orig_path, src_path=src_path)

    if not orig_path.is_file():
        result.add("ERROR", f"Original localisation file not found: {orig_path}")
        return result
    if not src_path.is_file():
        result.add("ERROR", f"Translation file not found: {src_path}")
        return result

    orig_entries, orig_notes = parse_original_yml(orig_path)
    result.orig_key_count = len(orig_entries)
    for note in orig_notes:
        result.add("INFO", note)

    # 1. BOM & UTF-8 check
    raw_bytes = src_path.read_bytes()
    if not raw_bytes.startswith(b"\xef\xbb\xbf"):
        result.add("ERROR", "Missing UTF-8 BOM (EF BB BF) at start of translation file.", line_no=1)

    try:
        src_text = raw_bytes.decode("utf-8-sig")
    except UnicodeDecodeError as exc:
        result.add("ERROR", f"Translation file is not valid UTF-8: {exc}")
        return result

    lines = src_text.splitlines()
    if not lines:
        result.add("ERROR", "Translation file is empty.", line_no=1)
        return result

    # 2. First line check
    first_line = lines[0]
    if first_line.strip() != "l_english:":
        result.add(
            "ERROR",
            f"First line must be 'l_english:', got {first_line!r}.",
            line_no=1,
        )
    elif first_line != "l_english:":
        result.add(
            "WARNING",
            f"First line has extraneous whitespace around 'l_english:': {first_line!r}.",
            line_no=1,
        )

    # 3. Parse translation entries + syntax + duplicates
    src_entries: dict[str, LocEntry] = {}
    for idx, line in enumerate(lines[1:], start=2):
        stripped = line.strip()
        if not stripped or stripped.startswith("#"):
            continue
        m = KEY_HEADER_RE.match(line)
        if not m:
            result.add(
                "ERROR",
                f"Invalid localisation entry syntax: {line.strip()[:80]!r}",
                line_no=idx,
            )
            continue
        key, version, rest = m.groups()
        val, val_err = _parse_strict_quoted_value(rest.rstrip())
        if val_err:
            result.add("ERROR", val_err, line_no=idx, key=key)

        if key in src_entries:
            prev = src_entries[key]
            result.add(
                "ERROR",
                f"Duplicate key (first defined at line {prev.line_no}).",
                line_no=idx,
                key=key,
            )
            continue

        if val is not None:
            src_entries[key] = LocEntry(line_no=idx, key=key, version=version, value=val)

    result.src_key_count = len(src_entries)

    # 4. Key coverage + upstream typo handling
    handled_fixed_keys: set[str] = set()
    token_pairs: list[tuple[LocEntry, LocEntry]] = []

    for orig_key, orig_entry in orig_entries.items():
        fixed_key = KNOWN_TYPO_KEYS.get(orig_key)
        if orig_key in src_entries:
            token_pairs.append((orig_entry, src_entries[orig_key]))
            if fixed_key and fixed_key in src_entries:
                handled_fixed_keys.add(fixed_key)
                result.add(
                    "INFO",
                    f"Upstream typo key '{orig_key}' is preserved alongside fixed key '{fixed_key}'.",
                    line_no=src_entries[fixed_key].line_no,
                    key=fixed_key,
                )
                token_pairs.append((orig_entry, src_entries[fixed_key]))
        elif fixed_key and fixed_key in src_entries:
            handled_fixed_keys.add(fixed_key)
            if typo_mode == "allow-replace":
                result.add(
                    "INFO",
                    f"Upstream typo key '{orig_key}' replaced by fixed key '{fixed_key}'.",
                    line_no=src_entries[fixed_key].line_no,
                    key=fixed_key,
                )
            else:
                result.add(
                    "ERROR",
                    f"Missing original key '{orig_key}' (found fixed key '{fixed_key}'; "
                    "keep both keys or pass --typo-mode allow-replace).",
                    key=orig_key,
                )
            token_pairs.append((orig_entry, src_entries[fixed_key]))
        else:
            result.add(
                "ERROR",
                f"Missing key from original mod (orig L{orig_entry.line_no}).",
                key=orig_key,
            )

    for src_key, src_entry in src_entries.items():
        if src_key not in orig_entries and src_key not in handled_fixed_keys:
            result.add(
                "INFO",
                "Extra key not present in original mod.",
                line_no=src_entry.line_no,
                key=src_key,
            )

    # 5. Dynamic token & formatting checks
    for orig_entry, src_entry in token_pairs:
        _check_tokens(
            orig_val=orig_entry.value,
            trans_val=src_entry.value,
            line_no=src_entry.line_no,
            key=src_entry.key,
            result=result,
        )

    return result


def print_report(result: ValidationResult) -> None:
    print(f"Original : {result.orig_path} ({result.orig_key_count} keys)")
    print(f"Target   : {result.src_path} ({result.src_key_count} keys)")
    print(
        f"Summary  : {len(result.errors)} error(s), "
        f"{len(result.warnings)} warning(s), "
        f"{len(result.infos)} info(s)"
    )
    for issue in result.issues:
        print("  " + issue.format())
    if result.ok:
        print("Result   : PASS")
    else:
        print("Result   : FAIL")


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(
        description="Validate EU4 Religio Romana Japanese localisation .yml against original."
    )
    parser.add_argument(
        "target",
        nargs="?",
        type=Path,
        default=None,
        help=f"Translation .yml file (default: {DEFAULT_SRC})",
    )
    parser.add_argument(
        "--orig",
        type=Path,
        default=DEFAULT_ORIG,
        help=f"Original English .yml file (default: {DEFAULT_ORIG})",
    )
    parser.add_argument(
        "--src",
        type=Path,
        default=None,
        help=f"Translation .yml file (overrides positional target; default: {DEFAULT_SRC})",
    )
    parser.add_argument(
        "--typo-mode",
        choices=("strict", "allow-replace"),
        default="strict",
        help=(
            "How to handle known upstream typo key 'etate_pontiffs_reduce_war_exhaustion_desc': "
            "'strict' requires original key (keeping both orig+fixed passes); "
            "'allow-replace' accepts replacing it with 'estate_pontiffs_reduce_war_exhaustion_desc'."
        ),
    )
    parser.add_argument(
        "--strict-warnings",
        action="store_true",
        help="Exit with code 1 if any warnings are emitted.",
    )
    args = parser.parse_args(argv)

    src_path = args.src or args.target or DEFAULT_SRC
    result = validate_files(args.orig, src_path, typo_mode=args.typo_mode)
    print_report(result)

    if not result.ok:
        return 1
    if args.strict_warnings and result.warnings:
        return 1
    return 0


if __name__ == "__main__":
    sys.exit(main())
