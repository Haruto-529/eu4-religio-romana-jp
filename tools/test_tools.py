#!/usr/bin/env python3
"""Comprehensive automated unit test suite for tools/ (eu4_escape, validate_loc, build_mod)."""

from __future__ import annotations

import re
import sys
import tempfile
import unittest
from pathlib import Path

TOOLS_DIR = Path(__file__).resolve().parent
REPO_ROOT = TOOLS_DIR.parent
ORIG_YML = REPO_ROOT / "2986242001" / "localisation" / "hellenic_l_english.yml"

if str(TOOLS_DIR) not in sys.path:
    sys.path.insert(0, str(TOOLS_DIR))

import build_mod  # noqa: E402
import eu4_escape  # noqa: E402
import validate_loc  # noqa: E402


class TestEU4Escape(unittest.TestCase):
    def test_builtin_self_tests(self) -> None:
        self.assertTrue(eu4_escape.run_self_tests())

    def test_file_roundtrip_cli_preserves_bom_and_crlf(self) -> None:
        sample = (
            "l_english:\r\n"
            " # ローマ宗教テスト\r\n"
            ' jupiter: "ユピテル（最高神）"\r\n'
            ' fmt_key: "§Y警告§!: [Root.GetName]は$VAL$£adm を消費「テスト」『引用』、。・"\r\n'
        )
        with tempfile.TemporaryDirectory() as tmp:
            tmp_dir = Path(tmp)
            src = tmp_dir / "in.yml"
            enc = tmp_dir / "enc.yml"
            dec = tmp_dir / "dec.yml"

            with open(src, "w", encoding="utf-8-sig", newline="") as f:
                f.write(sample)

            self.assertEqual(eu4_escape.main(["encode", str(src), str(enc)]), 0)
            self.assertEqual(eu4_escape.main(["decode", str(enc), str(dec)]), 0)

            self.assertTrue(enc.read_bytes().startswith(b"\xef\xbb\xbf"))
            self.assertTrue(dec.read_bytes().startswith(b"\xef\xbb\xbf"))
            self.assertEqual(dec.read_bytes(), src.read_bytes())

            enc_text = enc.read_text(encoding="utf-8-sig")
            self.assertIn("§Y", enc_text)
            self.assertIn("§!", enc_text)
            self.assertIn("£adm ", enc_text)
            self.assertIn("[Root.GetName]", enc_text)
            self.assertIn("$VAL$", enc_text)
            self.assertNotIn("ユピテル", enc_text)

    def test_error_conditions(self) -> None:
        # Non-BMP emoji
        with self.assertRaises(ValueError):
            eu4_escape.encode_text("ローマ🏛")
        # Truncated escape sequence
        with self.assertRaises(ValueError):
            eu4_escape.decode_text("\x10A")
        # Unescaped non-CP1252 char in decode_text
        with self.assertRaises(ValueError):
            eu4_escape.decode_text("日本語")


class TestValidateLoc(unittest.TestCase):
    def _make_full_translation_from_orig(self, orig_path: Path) -> str:
        """Build a valid Japanese mock translation covering all 298 keys of the original mod."""
        orig_entries, _ = validate_loc.parse_original_yml(orig_path)
        lines = ["l_english:"]
        for key, entry in orig_entries.items():
            # Keep all non-pronoun bracket tokens, intentionally omit pronoun tokens to verify warning-only
            req_tokens = [
                t
                for t in validate_loc.BRACKET_TOKEN_RE.findall(entry.value)
                if not validate_loc.is_pronoun_token(t)
            ]
            token_str = " ".join(req_tokens)
            val = f"日本語訳「{key}」 {token_str}".strip()
            lines.append(f' {key}: "{val}"')
        return "\r\n".join(lines) + "\r\n"

    def test_real_orig_full_coverage_passes_with_pronoun_warnings(self) -> None:
        self.assertTrue(ORIG_YML.is_file(), f"Missing original mod file: {ORIG_YML}")
        full_jp = self._make_full_translation_from_orig(ORIG_YML)
        with tempfile.TemporaryDirectory() as tmp:
            src = Path(tmp) / "hellenic_l_english.yml"
            with open(src, "w", encoding="utf-8-sig", newline="") as f:
                f.write(full_jp)

            res = validate_loc.validate_files(ORIG_YML, src, typo_mode="strict")
            self.assertEqual(res.orig_key_count, 298)
            self.assertEqual(res.src_key_count, 298)
            self.assertTrue(res.ok, [i.format() for i in res.errors])
            # Pronoun omissions should produce warnings, not errors
            self.assertGreater(len(res.warnings), 0)
            self.assertTrue(
                all("pronoun" in w.message.lower() for w in res.warnings),
                [w.format() for w in res.warnings],
            )

    def test_bom_and_header_checks(self) -> None:
        with tempfile.TemporaryDirectory() as tmp:
            tmp_dir = Path(tmp)
            orig = tmp_dir / "orig.yml"
            src = tmp_dir / "src.yml"
            orig.write_text('l_english:\n k1: "Hello"\n', encoding="utf-8-sig")

            # Missing BOM + wrong first line
            src.write_text('l_japanese:\n k1: "こんにちは"\n', encoding="utf-8")
            res = validate_loc.validate_files(orig, src)
            self.assertFalse(res.ok)
            msgs = " ".join(e.message for e in res.errors)
            self.assertIn("BOM", msgs)
            self.assertIn("l_english:", msgs)

    def test_syntax_unescaped_quotes_and_duplicates(self) -> None:
        with tempfile.TemporaryDirectory() as tmp:
            tmp_dir = Path(tmp)
            orig = tmp_dir / "orig.yml"
            src = tmp_dir / "src.yml"
            orig.write_text(
                'l_english:\n k1: "One"\n k2: "Two"\n k3: "Three"\n',
                encoding="utf-8-sig",
            )
            src.write_text(
                "l_english:\n"
                ' k1: "未エスケープ "引用" テスト"\n'
                ' k2: "エスケープ \\"引用\\" はOK"\n'
                ' k2: "重複キー"\n'
                ' k3: "三つ目" # コメント\n'
                ' extra_key: "追加キー"\n',
                encoding="utf-8-sig",
            )
            res = validate_loc.validate_files(orig, src)
            self.assertFalse(res.ok)
            err_keys = [(e.key, e.message) for e in res.errors]
            self.assertTrue(any(k == "k1" and "Unescaped" in m for k, m in err_keys), err_keys)
            self.assertTrue(any(k == "k2" and "Duplicate" in m for k, m in err_keys), err_keys)
            self.assertTrue(any(i.key == "extra_key" for i in res.infos))

    def test_typo_key_modes(self) -> None:
        orig_content = (
            "l_english:\n"
            ' etate_pontiffs_reduce_war_exhaustion_desc: "The glorious work of Mars has been done."\n'
        )
        with tempfile.TemporaryDirectory() as tmp:
            tmp_dir = Path(tmp)
            orig = tmp_dir / "orig.yml"
            orig.write_text(orig_content, encoding="utf-8-sig")

            # Case 1: Both keys present -> PASS in strict mode
            src_both = tmp_dir / "both.yml"
            src_both.write_text(
                "l_english:\n"
                ' etate_pontiffs_reduce_war_exhaustion_desc: "マルスの偉業は成し遂げられた。"\n'
                ' estate_pontiffs_reduce_war_exhaustion_desc: "マルスの偉業は成し遂げられた。"\n',
                encoding="utf-8-sig",
            )
            res_both = validate_loc.validate_files(orig, src_both, typo_mode="strict")
            self.assertTrue(res_both.ok, [e.format() for e in res_both.errors])
            self.assertTrue(any("preserved alongside" in i.message for i in res_both.infos))

            # Case 2: Replaced only -> FAIL in strict, PASS in allow-replace
            src_rep = tmp_dir / "rep.yml"
            src_rep.write_text(
                "l_english:\n"
                ' estate_pontiffs_reduce_war_exhaustion_desc: "マルスの偉業は成し遂げられた。"\n',
                encoding="utf-8-sig",
            )
            res_strict = validate_loc.validate_files(orig, src_rep, typo_mode="strict")
            self.assertFalse(res_strict.ok)

            res_allow = validate_loc.validate_files(orig, src_rep, typo_mode="allow-replace")
            self.assertTrue(res_allow.ok, [e.format() for e in res_allow.errors])
            self.assertTrue(any("replaced by" in i.message for i in res_allow.infos))

    def test_dynamic_tokens_formatting_and_icons(self) -> None:
        orig_content = (
            "l_english:\n"
            ' t_req: "[Root.GetName] led by [Root.Monarch.GetTitle] [Root.Monarch.GetName] in [Root.Capital.GetCapitalName] and [agenda_province.GetName]."\n'
            ' t_pro: "[Root.Monarch.GetName] used [Root.Monarch.GetHerHis] power as [Root.Monarch.GetSheHe] saw [Root.Monarch.GetHerselfHimself] and [Root.Monarch.GetHerHim]."\n'
            ' t_fmt: "§YCost§!: $AMOUNT|Y$ £ducat "\n'
        )
        with tempfile.TemporaryDirectory() as tmp:
            tmp_dir = Path(tmp)
            orig = tmp_dir / "orig.yml"
            orig.write_text(orig_content, encoding="utf-8-sig")

            # Good translation (pronouns omitted -> warnings only, PASS)
            good = tmp_dir / "good.yml"
            good.write_text(
                "l_english:\n"
                ' t_req: "[Root.GetName]の[Root.Monarch.GetTitle][Root.Monarch.GetName]は[Root.Capital.GetCapitalName]と[agenda_province.GetName]を治める。"\n'
                ' t_pro: "[Root.Monarch.GetName]は自らの力を行使した。"\n'
                ' t_fmt: "§Y費用§!: $AMOUNT|Y$ £ducat "\n',
                encoding="utf-8-sig",
            )
            res_good = validate_loc.validate_files(orig, good)
            self.assertTrue(res_good.ok, [e.format() for e in res_good.errors])
            self.assertEqual(len(res_good.warnings), 4)

            # Broken tokens -> ERRORS
            bad = tmp_dir / "bad.yml"
            bad.write_text(
                "l_english:\n"
                ' t_req: "[Root.GetNam]の[Root.Monarch.GetTitle]は[Root.Capital.GetCapitalName]を治める。"\n'
                ' t_pro: "[Root.Monarch.GetName は壊れた括弧"\n'
                ' t_fmt: "§Y費用: $WRONG$ 金額"\n',
                encoding="utf-8-sig",
            )
            res_bad = validate_loc.validate_files(orig, bad)
            self.assertFalse(res_bad.ok)
            msgs = "\n".join(e.format() for e in res_bad.errors)
            self.assertIn("[Root.GetNam]", msgs)
            self.assertIn("[Root.GetName]", msgs)
            self.assertIn("Bracket syntax error", msgs)
            self.assertIn("$AMOUNT|Y$", msgs)
            self.assertIn("§!", msgs)
            self.assertIn("£ducat", msgs)


class TestBuildMod(unittest.TestCase):
    def test_metadata_generation(self) -> None:
        with tempfile.TemporaryDirectory() as tmp:
            dist = Path(tmp) / "dist"
            rc = build_mod.main(["--metadata-only", "--dist-dir", str(dist)])
            self.assertEqual(rc, 0)

            outer = dist / "religio_romana_jp.mod"
            inner = dist / "religio_romana_jp" / "descriptor.mod"
            self.assertTrue(outer.is_file())
            self.assertTrue(inner.is_file())

            outer_text = outer.read_text(encoding="utf-8")
            inner_text = inner.read_text(encoding="utf-8")

            for expected in (
                'version="1.0.0"',
                '"Translation"',
                'name="Religio Romana 日本語化"',
                '"Religio Romana"',
                'supported_version="v1.37.*"',
            ):
                self.assertIn(expected, outer_text)
                self.assertIn(expected, inner_text)

            self.assertIn('path="mod/religio_romana_jp"', outer_text)
            self.assertNotIn("path=", inner_text)

    def test_merge_parts_and_build_escape_and_utf8(self) -> None:
        with tempfile.TemporaryDirectory() as tmp:
            tmp_dir = Path(tmp)
            parts_dir = tmp_dir / "src" / "localisation" / "parts"
            parts_dir.mkdir(parents=True)
            merged_src = tmp_dir / "src" / "localisation" / "hellenic_l_english.yml"
            dist_escape = tmp_dir / "dist_escape"
            dist_utf8 = tmp_dir / "dist_utf8"
            orig = tmp_dir / "orig.yml"

            orig.write_text(
                'l_english:\n jupiter: "Jupiter"\n juno: "Juno [Root.GetName]"\n',
                encoding="utf-8-sig",
            )

            # Part 1 has BOM + l_english: header; Part 2 has no BOM and no header
            (parts_dir / "01_jupiter.yml").write_text(
                'l_english:\n # 神々\n jupiter: "ユピテル"\n',
                encoding="utf-8-sig",
            )
            (parts_dir / "02_juno.yml").write_text(
                ' juno: "ユノ（[Root.GetName]の守護神）"\n',
                encoding="utf-8",
            )

            # Merge + validate + build escape
            rc = build_mod.main([
                "--merge-parts",
                "--validate",
                "--mode", "escape",
                "--parts-dir", str(parts_dir),
                "--src", str(merged_src),
                "--dist-dir", str(dist_escape),
                "--orig", str(orig),
            ])
            self.assertEqual(rc, 0)

            merged_bytes = merged_src.read_bytes()
            self.assertTrue(merged_bytes.startswith(b"\xef\xbb\xbf"))
            merged_text = merged_bytes.decode("utf-8-sig")
            self.assertEqual(len(re.findall(r"(?m)^l_english:\s*$", merged_text)), 1)

            out_esc = dist_escape / "religio_romana_jp" / "localisation" / "replace" / "hellenic_l_english.yml"
            self.assertTrue(out_esc.is_file())
            out_esc_bytes = out_esc.read_bytes()
            self.assertTrue(out_esc_bytes.startswith(b"\xef\xbb\xbf"))
            esc_text = out_esc_bytes.decode("utf-8-sig")
            self.assertNotIn("ユピテル", esc_text)
            self.assertEqual(eu4_escape.decode_text(esc_text), merged_text)

            # Build raw UTF-8 mode
            rc_utf8 = build_mod.main([
                "--mode", "utf8",
                "--src", str(merged_src),
                "--dist-dir", str(dist_utf8),
            ])
            self.assertEqual(rc_utf8, 0)
            out_utf8 = dist_utf8 / "religio_romana_jp" / "localisation" / "replace" / "hellenic_l_english.yml"
            out_utf8_bytes = out_utf8.read_bytes()
            self.assertTrue(out_utf8_bytes.startswith(b"\xef\xbb\xbf"))
            self.assertEqual(out_utf8_bytes.decode("utf-8-sig"), merged_text)


if __name__ == "__main__":
    unittest.main(verbosity=2)
