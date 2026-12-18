#!/usr/bin/env python3
from __future__ import annotations

import argparse
import difflib
import json
import math
import re
import statistics
import sys
from pathlib import Path
from typing import Any

SCHEMA_VERSION = 1
MAX_OVERLAP_CANDIDATES = 50
UNIT_RE = re.compile(
    r"[\u3400-\u4dbf\u4e00-\u9fff\uf900-\ufaff]"
    r"|[A-Za-z]+(?:['’][A-Za-z]+)?"
    r"|\d+(?:[.,]\d+)*"
)
SENTENCE_BOUNDARY_RE = re.compile(
    r"(?:。+|！+|？+|[!?]+|……|…+|\.{3,}|\.(?=\s|$|[”’」』\"']))[”’」』\"'）)]*"
)
QUOTE_RE = re.compile(
    r"“[^”]*”|「[^」]*」|『[^』]*』|‘[^’\r\n]*’|\"[^\"\r\n]*\"",
    re.DOTALL,
)
PUNCTUATION_RES = {
    "comma": re.compile(r"[，,]"),
    "period": re.compile(r"。|(?<!\.)(?<!\d)\.(?!\d|\.)"),
    "question": re.compile(r"[？?]"),
    "exclamation": re.compile(r"[！!]"),
    "semicolon": re.compile(r"[；;]"),
    "colon": re.compile(r"[：:]"),
    "dash": re.compile(r"——|—|--"),
    "ellipsis": re.compile(r"……|…|\.{3,}"),
}
PRONOUN_RE = re.compile(r"咱们|我们|你们|他们|她们|它们|咱|我|你|您|他|她|它")


def units(text: str) -> list[str]:
    return UNIT_RE.findall(text)


def paragraphs(text: str) -> list[str]:
    return [line.strip() for line in text.splitlines() if line.strip()]


def sentences(text: str) -> list[str]:
    result = []
    for paragraph in paragraphs(text):
        start = 0
        for match in SENTENCE_BOUNDARY_RE.finditer(paragraph):
            sentence = paragraph[start:match.end()].strip()
            if units(sentence):
                result.append(sentence)
            start = match.end()
        tail = paragraph[start:].strip()
        if units(tail):
            result.append(tail)
    return result


def percentile(values: list[int], fraction: float) -> float:
    ordered = sorted(values)
    position = (len(ordered) - 1) * fraction
    lower = math.floor(position)
    upper = math.ceil(position)
    if lower == upper:
        return float(ordered[lower])
    weight = position - lower
    return ordered[lower] * (1 - weight) + ordered[upper] * weight


def rounded(value: float | None) -> float | None:
    return None if value is None else round(value, 3)


def distribution(values: list[int]) -> dict[str, Any]:
    if not values:
        return {
            "count": 0,
            "min": None,
            "max": None,
            "mean": None,
            "median": None,
            "stdev": None,
            "cv": None,
            "p10": None,
            "p90": None,
        }
    mean = statistics.fmean(values)
    stdev = statistics.pstdev(values) if len(values) > 1 else 0.0
    return {
        "count": len(values),
        "min": min(values),
        "max": max(values),
        "mean": rounded(mean),
        "median": rounded(statistics.median(values)),
        "stdev": rounded(stdev),
        "cv": rounded(stdev / mean) if mean else None,
        "p10": rounded(percentile(values, 0.1)),
        "p90": rounded(percentile(values, 0.9)),
    }


def rate(count: int, unit_count: int) -> float | None:
    return rounded(count * 1000 / unit_count) if unit_count else None


def analyze_text(text: str) -> dict[str, Any]:
    paragraph_list = paragraphs(text)
    sentence_list = sentences(text)
    paragraph_units = [len(units(paragraph)) for paragraph in paragraph_list]
    sentence_units = [len(units(sentence)) for sentence in sentence_list]
    unit_count = len(units(text))
    quoted_units = sum(len(units(match.group())) for match in QUOTE_RE.finditer(text))
    single_sentence_count = sum(
        len(sentences(paragraph)) == 1 for paragraph in paragraph_list
    )
    punctuation = {}
    for name, pattern in PUNCTUATION_RES.items():
        count = len(pattern.findall(text))
        punctuation[name] = {
            "count": count,
            "per_1000_units": rate(count, unit_count),
        }
    pronoun_counts: dict[str, int] = {}
    for match in PRONOUN_RE.finditer(text):
        pronoun = match.group()
        pronoun_counts[pronoun] = pronoun_counts.get(pronoun, 0) + 1
    pronouns = {
        pronoun: {
            "count": count,
            "per_1000_units": rate(count, unit_count),
        }
        for pronoun, count in sorted(pronoun_counts.items())
    }
    return {
        "units": unit_count,
        "paragraph_count": len(paragraph_list),
        "sentence_count": len(sentence_list),
        "sentence_length": distribution(sentence_units),
        "paragraph_length": distribution(paragraph_units),
        "single_sentence_paragraph_ratio": rounded(
            single_sentence_count / len(paragraph_list)
        ) if paragraph_list else None,
        "quoted_unit_ratio": rounded(quoted_units / unit_count) if unit_count else None,
        "punctuation": punctuation,
        "pronouns": pronouns,
    }


def read_text(path: str) -> str:
    return Path(path).read_text(encoding="utf-8-sig")


def sample_entry(path: str) -> dict[str, Any]:
    return {"path": path, "metrics": analyze_text(read_text(path))}


def nested_value(data: dict[str, Any], path: str) -> float | int | None:
    value: Any = data
    for part in path.split("."):
        if not isinstance(value, dict) or part not in value:
            return None
        value = value[part]
    return value if isinstance(value, (int, float)) else None


def compare_metrics(draft: dict[str, Any], samples: dict[str, Any]) -> dict[str, Any]:
    paths = [
        "sentence_length.mean",
        "sentence_length.median",
        "sentence_length.stdev",
        "sentence_length.cv",
        "sentence_length.p10",
        "sentence_length.p90",
        "paragraph_length.mean",
        "paragraph_length.median",
        "paragraph_length.cv",
        "single_sentence_paragraph_ratio",
        "quoted_unit_ratio",
    ]
    paths.extend(
        f"punctuation.{name}.per_1000_units" for name in PUNCTUATION_RES
    )
    result = {}
    for path in paths:
        draft_value = nested_value(draft, path)
        sample_value = nested_value(samples, path)
        result[path] = {
            "draft": draft_value,
            "samples": sample_value,
            "delta": rounded(draft_value - sample_value)
            if draft_value is not None and sample_value is not None
            else None,
        }
    return result


def normalized(text: str) -> str:
    return "".join(text.split())


def overlap_candidates(
    draft_path: str,
    draft_text: str,
    sample_paths: list[str],
    min_characters: int,
) -> dict[str, Any]:
    normalized_draft = normalized(draft_text)
    candidates = []
    for sample_path in sample_paths:
        normalized_sample = normalized(read_text(sample_path))
        matcher = difflib.SequenceMatcher(
            None,
            normalized_sample,
            normalized_draft,
            autojunk=False,
        )
        for block in matcher.get_matching_blocks():
            if block.size < min_characters:
                continue
            candidates.append(
                {
                    "sample": sample_path,
                    "draft": draft_path,
                    "sample_start": block.a,
                    "draft_start": block.b,
                    "characters": block.size,
                    "text": normalized_draft[block.b:block.b + block.size],
                }
            )
    candidates.sort(
        key=lambda item: (
            -item["characters"],
            item["sample"],
            item["sample_start"],
            item["draft_start"],
        )
    )
    return {
        "normalization": "all_whitespace_removed",
        "offset_unit": "zero_based_normalized_character",
        "min_characters": min_characters,
        "candidate_count": len(candidates),
        "returned_candidate_count": min(len(candidates), MAX_OVERLAP_CANDIDATES),
        "candidates": candidates[:MAX_OVERLAP_CANDIDATES],
        "note": "候选仅供人工复查；必要引文、固定术语和专有名称可能命中，未命中也不排除近仿。",
    }


def run_analyze(args: argparse.Namespace) -> dict[str, Any]:
    entries = [sample_entry(path) for path in args.samples]
    combined_text = "\n\n".join(read_text(path) for path in args.samples)
    return {
        "schema_version": SCHEMA_VERSION,
        "mode": "analyze",
        "samples": entries,
        "aggregate": analyze_text(combined_text),
        "note": "指标是观察锚点，不是风格评分或生成达标线。",
    }


def run_compare(args: argparse.Namespace) -> dict[str, Any]:
    draft_text = read_text(args.draft)
    draft_metrics = analyze_text(draft_text)
    combined_samples = "\n\n".join(read_text(path) for path in args.samples)
    sample_metrics = analyze_text(combined_samples)
    overlaps = overlap_candidates(
        args.draft,
        draft_text,
        args.samples,
        args.min_overlap,
    )
    args.overlap_found = overlaps["candidate_count"] > 0
    return {
        "schema_version": SCHEMA_VERSION,
        "mode": "compare",
        "draft": {"path": args.draft, "metrics": draft_metrics},
        "samples": {"paths": args.samples, "aggregate": sample_metrics},
        "comparison": compare_metrics(draft_metrics, sample_metrics),
        "overlap": overlaps,
        "note": "差值用于定位复查，不代表越接近零越好。",
    }


def positive_integer(value: str) -> int:
    parsed = int(value)
    if parsed < 1:
        raise argparse.ArgumentTypeError("必须是正整数")
    return parsed


def build_parser() -> argparse.ArgumentParser:
    parser = argparse.ArgumentParser(
        description="文学风格统计与连续文本重合候选检查（只读输入，不联网）。"
    )
    subparsers = parser.add_subparsers(dest="command", required=True)

    analyze_parser = subparsers.add_parser("analyze", help="分析一个或多个 UTF-8 文本")
    analyze_parser.add_argument("samples", nargs="+", help="样本文件路径")
    analyze_parser.add_argument("--output", "-o", help="JSON 输出路径，默认写到终端")
    analyze_parser.set_defaults(handler=run_analyze)

    compare_parser = subparsers.add_parser("compare", help="对照新稿与样本并检查重合")
    compare_parser.add_argument("draft", help="新稿文件路径")
    compare_parser.add_argument("samples", nargs="+", help="样本文件路径")
    compare_parser.add_argument("--output", "-o", help="JSON 输出路径，默认写到终端")
    compare_parser.add_argument(
        "--min-overlap",
        type=positive_integer,
        default=16,
        help="重合候选的最小连续字符数，默认 16",
    )
    compare_parser.add_argument(
        "--fail-on-overlap",
        action="store_true",
        help="存在重合候选时返回退出码 2",
    )
    compare_parser.set_defaults(handler=run_compare)
    return parser


def input_paths(args: argparse.Namespace) -> list[str]:
    if args.command == "compare":
        return [args.draft, *args.samples]
    return list(args.samples)


def main() -> int:
    for stream in (sys.stdout, sys.stderr):
        if hasattr(stream, "reconfigure"):
            stream.reconfigure(encoding="utf-8")
    parser = build_parser()
    args = parser.parse_args()
    args.overlap_found = False
    try:
        if args.output:
            output_path = Path(args.output).resolve()
            if any(Path(path).resolve() == output_path for path in input_paths(args)):
                raise ValueError("输出路径不能与输入文件相同")
        result = args.handler(args)
        payload = json.dumps(result, ensure_ascii=False, indent=2) + "\n"
        if args.output:
            output_path = Path(args.output)
            output_path.parent.mkdir(parents=True, exist_ok=True)
            output_path.write_text(payload, encoding="utf-8")
        else:
            sys.stdout.write(payload)
    except (OSError, UnicodeError, ValueError) as error:
        print(f"错误：{error}", file=sys.stderr)
        return 1
    return 2 if getattr(args, "fail_on_overlap", False) and args.overlap_found else 0


if __name__ == "__main__":
    raise SystemExit(main())
