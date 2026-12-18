#!/usr/bin/env python3
"""style_tool.py 的标准库自测。运行：python scripts/test_style_tool.py"""
from __future__ import annotations

import json
import subprocess
import sys
import tempfile
import unittest
from pathlib import Path

import style_tool

SCRIPT = Path(__file__).with_name("style_tool.py")


class UnitAndSentenceTests(unittest.TestCase):
    def test_units_mixed_text(self) -> None:
        self.assertEqual(
            style_tool.units("AI 与 3.14，don't"),
            ["AI", "与", "3.14", "don't"],
        )

    def test_sentences_chinese_quotes(self) -> None:
        self.assertEqual(
            style_tool.sentences("他说：“好。”然后走了。"),
            ["他说：“好。”", "然后走了。"],
        )

    def test_sentences_english_period(self) -> None:
        self.assertEqual(
            style_tool.sentences('He ran fast. She said "Hi." Then left.'),
            ["He ran fast.", 'She said "Hi."', "Then left."],
        )

    def test_decimal_not_sentence_boundary(self) -> None:
        self.assertEqual(
            style_tool.sentences("圆周率约 3.14，保留两位。下一句。"),
            ["圆周率约 3.14，保留两位。", "下一句。"],
        )


class MetricsTests(unittest.TestCase):
    def test_sentence_length_distribution(self) -> None:
        metrics = style_tool.analyze_text("短句。这是一个稍微长一点的句子。")
        self.assertEqual(metrics["sentence_length"]["count"], 2)
        self.assertEqual(metrics["sentence_length"]["min"], 2)
        self.assertEqual(metrics["sentence_length"]["max"], 12)
        self.assertEqual(metrics["sentence_length"]["mean"], 7.0)

    def test_period_excludes_decimal_and_ellipsis(self) -> None:
        metrics = style_tool.analyze_text("3.14 和……好. 结束。")
        self.assertEqual(metrics["punctuation"]["period"]["count"], 2)
        self.assertEqual(metrics["punctuation"]["ellipsis"]["count"], 1)

    def test_quoted_ratio_includes_single_curly_quotes(self) -> None:
        metrics = style_tool.analyze_text("“你好”和‘再见’")
        self.assertEqual(metrics["quoted_unit_ratio"], 0.8)

    def test_pronouns_prefer_longest_match(self) -> None:
        metrics = style_tool.analyze_text("我们和他们以及咱们，咱")
        counts = {name: item["count"] for name, item in metrics["pronouns"].items()}
        self.assertEqual(counts, {"咱们": 1, "他们": 1, "咱": 1, "我们": 1})

    def test_single_sentence_paragraph_ratio(self) -> None:
        metrics = style_tool.analyze_text("第一段。\n\n第二段一句。\n\n两句。另一句。")
        self.assertEqual(metrics["paragraph_count"], 3)
        self.assertEqual(metrics["single_sentence_paragraph_ratio"], 0.667)

    def test_compare_metrics_delta(self) -> None:
        draft = style_tool.analyze_text("短句。")
        samples = style_tool.analyze_text("这是一个稍微长一点的句子。")
        comparison = style_tool.compare_metrics(draft, samples)
        entry = comparison["sentence_length.mean"]
        self.assertEqual(entry["delta"], round(entry["draft"] - entry["samples"], 3))


class OverlapTests(unittest.TestCase):
    def setUp(self) -> None:
        self.tmp = tempfile.TemporaryDirectory()
        self.dir = Path(self.tmp.name)
        self.sample = self.dir / "sample.txt"
        self.sample.write_text("一二三四五六七八九十甲乙丙丁戊己庚辛壬癸", encoding="utf-8")

    def tearDown(self) -> None:
        self.tmp.cleanup()

    def test_whitespace_insensitive_overlap(self) -> None:
        draft = "开头 一二三四五 六七八九十甲乙丙丁戊己 结尾\n"
        result = style_tool.overlap_candidates(
            "draft.txt", draft, [str(self.sample)], 16
        )
        self.assertEqual(result["candidate_count"], 1)
        self.assertEqual(result["candidates"][0]["characters"], 16)

    def test_threshold_filters_short_overlap(self) -> None:
        draft = "开头 一二三四五 六七八九十甲乙丙丁戊己 结尾\n"
        result = style_tool.overlap_candidates(
            "draft.txt", draft, [str(self.sample)], 17
        )
        self.assertEqual(result["candidate_count"], 0)


class CliTests(unittest.TestCase):
    def setUp(self) -> None:
        self.tmp = tempfile.TemporaryDirectory()
        self.dir = Path(self.tmp.name)
        self.sample = self.dir / "sample.txt"
        self.sample.write_text("一二三四五六七八九十甲乙丙丁戊己庚辛壬癸", encoding="utf-8")
        self.draft = self.dir / "draft.txt"
        self.draft.write_text("新的开头一二三四五六七八九十甲乙丙丁戊己新的结尾", encoding="utf-8")

    def tearDown(self) -> None:
        self.tmp.cleanup()

    def run_cli(self, *arguments: str) -> subprocess.CompletedProcess[str]:
        return subprocess.run(
            [sys.executable, str(SCRIPT), *arguments],
            capture_output=True,
            text=True,
            encoding="utf-8",
        )

    def test_fail_on_overlap_exit_code(self) -> None:
        hit = self.run_cli(
            "compare", str(self.draft), str(self.sample),
            "--min-overlap", "16", "--fail-on-overlap",
        )
        self.assertEqual(hit.returncode, 2, hit.stderr)
        miss = self.run_cli(
            "compare", str(self.draft), str(self.sample),
            "--min-overlap", "100", "--fail-on-overlap",
        )
        self.assertEqual(miss.returncode, 0, miss.stderr)

    def test_output_file_created(self) -> None:
        output = self.dir / "review.json"
        result = self.run_cli(
            "compare", str(self.draft), str(self.sample), "--output", str(output)
        )
        self.assertEqual(result.returncode, 0, result.stderr)
        data = json.loads(output.read_text(encoding="utf-8"))
        self.assertEqual(data["mode"], "compare")

    def test_output_cannot_overwrite_input(self) -> None:
        result = self.run_cli(
            "analyze", str(self.sample), "--output", str(self.sample)
        )
        self.assertEqual(result.returncode, 1)
        self.assertEqual(
            self.sample.read_text(encoding="utf-8"),
            "一二三四五六七八九十甲乙丙丁戊己庚辛壬癸",
        )


if __name__ == "__main__":
    unittest.main()
