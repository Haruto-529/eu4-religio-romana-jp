#!/usr/bin/env python3
"""Build script for the Religio Romana Japanese localisation sub-mod.

Features:
  - Optional `--merge-parts`: merges `src/localisation/parts/*.yml` into
    `src/localisation/hellenic_l_english.yml` (UTF-8 with BOM, single `l_english:` header).
  - Builds `dist/religio_romana_jp/localisation/replace/hellenic_l_english.yml`
    in either:
      * `--mode escape` (default): EU4dll special-escaped UTF-8 BOM + round-trip self-verification
      * `--mode utf8`: raw UTF-8 BOM (for latest AUTO_UTF8_CONVERSION environment)
  - Automatically generates and synchronizes:
      * `dist/religio_romana_jp.mod` (includes `path="mod/religio_romana_jp"`)
      * `dist/religio_romana_jp/descriptor.mod` (without `path=`)
  - Optional `--metadata-only`: generates only `.mod` and `descriptor.mod` scaffolding.
  - Optional `--validate`: runs `validate_loc.py` before building `dist/`.

Usage:
    python tools/build_mod.py
    python tools/build_mod.py --merge-parts --mode escape
    python tools/build_mod.py --mode utf8
    python tools/build_mod.py --metadata-only
"""

from __future__ import annotations

import argparse
import sys
from pathlib import Path

# Allow running both as `python tools/build_mod.py` and `import tools.build_mod`
_TOOLS_DIR = Path(__file__).resolve().parent
if str(_TOOLS_DIR) not in sys.path:
    sys.path.insert(0, str(_TOOLS_DIR))

import eu4_escape  # noqa: E402
import validate_loc  # noqa: E402

MOD_SLUG = "religio_romana_jp"
MOD_METADATA = {
    "version": "1.0.0",
    "tags": ["Translation"],
    "name": "Religio Romana 日本語化",
    "dependencies": ["Religio Romana"],
    "supported_version": "v1.37.*",
    "path": f"mod/{MOD_SLUG}",
}

DEFAULT_SRC = Path("src/localisation/hellenic_l_english.yml")
DEFAULT_PARTS_DIR = Path("src/localisation/parts")
DEFAULT_DIST_DIR = Path("dist")
DEFAULT_ORIG = Path("2986242001/localisation/hellenic_l_english.yml")


def render_mod_descriptor(*, include_path: bool) -> str:
    """Render Paradox .mod / descriptor.mod metadata content."""
    tags_block = "\n".join(f'\t"{t}"' for t in MOD_METADATA["tags"])
    deps_block = "\n".join(f'\t"{d}"' for d in MOD_METADATA["dependencies"])
    lines = [
        f'version="{MOD_METADATA["version"]}"',
        "tags={",
        tags_block,
        "}",
        f'name="{MOD_METADATA["name"]}"',
        "dependencies={",
        deps_block,
        "}",
        f'supported_version="{MOD_METADATA["supported_version"]}"',
    ]
    if include_path:
        lines.append(f'path="{MOD_METADATA["path"]}"')
    return "\n".join(lines) + "\n"


def write_mod_metadata(dist_dir: Path) -> tuple[Path, Path]:
    """Generate and synchronize outer .mod and inner descriptor.mod files."""
    mod_dir = dist_dir / MOD_SLUG
    mod_dir.mkdir(parents=True, exist_ok=True)

    outer_mod = dist_dir / f"{MOD_SLUG}.mod"
    inner_desc = mod_dir / "descriptor.mod"

    outer_mod.write_text(render_mod_descriptor(include_path=True), encoding="utf-8", newline="\n")
    inner_desc.write_text(render_mod_descriptor(include_path=False), encoding="utf-8", newline="\n")
    return outer_mod, inner_desc


def merge_parts(parts_dir: Path, output_src: Path) -> list[Path]:
    """Merge sorted `parts/*.yml` files into a single UTF-8 BOM localisation file."""
    if not parts_dir.is_dir():
        raise FileNotFoundError(f"Parts directory not found: {parts_dir}")

    part_files = sorted(p for p in parts_dir.glob("*.yml") if p.is_file())
    if not part_files:
        raise FileNotFoundError(f"No .yml files found in parts directory: {parts_dir}")

    merged_lines: list[str] = ["l_english:"]
    for part_path in part_files:
        text = part_path.read_text(encoding="utf-8-sig")
        lines = text.splitlines()
        # Strip leading blank lines and optional `l_english:` header from each part
        start_idx = 0
        while start_idx < len(lines) and not lines[start_idx].strip():
            start_idx += 1
        if start_idx < len(lines) and lines[start_idx].strip() == "l_english:":
            start_idx += 1
        body = lines[start_idx:]
        # Trim leading/trailing empty lines around part boundary for clean joining
        while body and not body[0].strip():
            body.pop(0)
        while body and not body[-1].strip():
            body.pop()
        if body:
            merged_lines.append("")
            merged_lines.extend(body)

    output_src.parent.mkdir(parents=True, exist_ok=True)
    content = "\r\n".join(merged_lines) + "\r\n"
    with open(output_src, "w", encoding="utf-8-sig", newline="") as f:
        f.write(content)
    return part_files


def build_localisation(src_path: Path, dist_dir: Path, mode: str = "escape") -> Path:
    """Build the sub-mod localisation file into `dist/` and self-verify output."""
    if not src_path.is_file():
        raise FileNotFoundError(f"Source localisation file not found: {src_path}")

    out_path = dist_dir / MOD_SLUG / "localisation" / "replace" / "hellenic_l_english.yml"
    out_path.parent.mkdir(parents=True, exist_ok=True)

    with open(src_path, "r", encoding="utf-8-sig", newline="") as f:
        src_text = f.read()

    if mode == "escape":
        out_text = eu4_escape.encode_text(src_text)
    elif mode == "utf8":
        out_text = src_text
    else:
        raise ValueError(f"Unsupported build mode: {mode!r}")

    with open(out_path, "w", encoding="utf-8-sig", newline="") as f:
        f.write(out_text)

    # Self-verification: confirm UTF-8 BOM and exact round-trip fidelity
    written_bytes = out_path.read_bytes()
    if not written_bytes.startswith(b"\xef\xbb\xbf"):
        raise RuntimeError(f"Build verification failed: missing UTF-8 BOM in {out_path}")

    with open(out_path, "r", encoding="utf-8-sig", newline="") as f:
        written_text = f.read()

    if mode == "escape":
        decoded = eu4_escape.decode_text(written_text)
        if decoded != src_text:
            raise RuntimeError(
                f"Build verification failed: round-trip decode mismatch for {out_path}"
            )
    else:
        if written_text != src_text:
            raise RuntimeError(
                f"Build verification failed: UTF-8 output mismatch for {out_path}"
            )

    return out_path


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(
        description="Build the Religio Romana Japanese localisation sub-mod."
    )
    parser.add_argument(
        "--mode",
        choices=("escape", "utf8"),
        default="escape",
        help="Output encoding mode: 'escape' (EU4dll special escape, default) or 'utf8' (raw UTF-8 BOM).",
    )
    parser.add_argument(
        "--merge-parts",
        action="store_true",
        help="Merge src/localisation/parts/*.yml into src/localisation/hellenic_l_english.yml before building.",
    )
    parser.add_argument(
        "--merge-only",
        action="store_true",
        help="Only merge parts into src/localisation/hellenic_l_english.yml and exit.",
    )
    parser.add_argument(
        "--metadata-only",
        action="store_true",
        help="Only generate/sync dist/religio_romana_jp.mod and descriptor.mod.",
    )
    parser.add_argument(
        "--validate",
        action="store_true",
        help="Run validate_loc.py on the source localisation file before building.",
    )
    parser.add_argument(
        "--typo-mode",
        choices=("strict", "allow-replace"),
        default="strict",
        help="Typo handling mode passed to validate_loc.py when --validate is enabled.",
    )
    parser.add_argument("--src", type=Path, default=DEFAULT_SRC, help=f"Source .yml (default: {DEFAULT_SRC})")
    parser.add_argument(
        "--parts-dir",
        type=Path,
        default=DEFAULT_PARTS_DIR,
        help=f"Parts directory for --merge-parts (default: {DEFAULT_PARTS_DIR})",
    )
    parser.add_argument("--dist-dir", type=Path, default=DEFAULT_DIST_DIR, help=f"Output dist dir (default: {DEFAULT_DIST_DIR})")
    parser.add_argument("--orig", type=Path, default=DEFAULT_ORIG, help=f"Original mod .yml for --validate (default: {DEFAULT_ORIG})")

    args = parser.parse_args(argv)

    if args.metadata_only:
        outer_mod, inner_desc = write_mod_metadata(args.dist_dir)
        print(f"[OK] Generated metadata:\n  - {outer_mod}\n  - {inner_desc}")
        return 0

    if args.merge_parts or args.merge_only:
        parts = merge_parts(args.parts_dir, args.src)
        print(f"[OK] Merged {len(parts)} part(s) -> {args.src}")
        if args.merge_only:
            return 0

    if args.validate:
        res = validate_loc.validate_files(args.orig, args.src, typo_mode=args.typo_mode)
        validate_loc.print_report(res)
        if not res.ok:
            print("[ERROR] Aborting build due to localisation validation errors.", file=sys.stderr)
            return 1

    outer_mod, inner_desc = write_mod_metadata(args.dist_dir)
    out_loc = build_localisation(args.src, args.dist_dir, mode=args.mode)
    print(f"[OK] Built Religio Romana JP sub-mod (mode={args.mode}):")
    print(f"  - {outer_mod}")
    print(f"  - {inner_desc}")
    print(f"  - {out_loc} (BOM + round-trip verified)")
    return 0


if __name__ == "__main__":
    sys.exit(main())
