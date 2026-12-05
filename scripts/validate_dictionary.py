"""命令行校验入口：打印阈值、实测值与逐项结论。"""
from __future__ import annotations

import argparse
import json
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))

from dictionary_lib import load_dictionary, validate  # noqa: E402

ROOT = Path(__file__).resolve().parent.parent
DEFAULT_DATA = ROOT / "data" / "capability_dictionary.json"


def fmt_row(name: str, actual, expected: str, ok: bool) -> str:
    return "%-26s %-10s %-12s %s" % (name, actual, expected, "PASS" if ok else "FAIL")


def main(argv=None) -> int:
    parser = argparse.ArgumentParser(description="校验能力供给类型标签字典")
    parser.add_argument("--data", default=str(DEFAULT_DATA), help="单一事实源 JSON 路径")
    parser.add_argument("--json", dest="json_out", default=None, help="把校验结论写入 JSON 文件")
    args = parser.parse_args(argv)

    path = Path(args.data)
    doc = load_dictionary(path)
    report = validate(doc)
    m = report["metrics"]
    rules = doc.get("rules", {})

    try:
        shown = path.resolve().relative_to(ROOT).as_posix()
    except ValueError:
        shown = path.name
    print("数据源: %s" % shown)
    print("字典: %s v%s" % (doc.get("meta", {}).get("name"), doc.get("meta", {}).get("version")))
    print()
    print("== 验收判据与实测 ==")
    rows = [
        ("AC1 分组数", m["groups"], ">= %d" % rules.get("min_groups", 10)),
        ("AC1 能力类型数", m["capability_types"], ">= %d" % rules.get("min_capability_types", 50)),
        ("AC1 每组类型数上限", m["max_types_per_group"], "<= %d" % rules.get("max_types_per_group", 8)),
        ("AC1 每组类型数下限", m["min_types_per_group"], ">= %d" % rules.get("min_types_per_group", 4)),
        ("AC2 配对条目数", m["pairs"], ">= %d" % m["capability_types"]),
        ("AC2 每类型最少配对", min(m["pair_count_per_capability"].values()) if m["pair_count_per_capability"] else 0, ">= 1"),
        ("AC2 每需求被引用下限", m["min_capability_refs"], ">= 1"),
        ("AC3 定义最长字数", m["definition_chars"]["max"], "<= %d" % rules.get("max_definition_chars", 40)),
        ("AC3 定义最短字数", m["definition_chars"]["min"], ">= 1"),
        ("需求类型数", m["demand_types"], "参考值"),
    ]
    for name, actual, expected in rows:
        print("%-26s %-10s %-12s" % (name, actual, expected))

    print()
    print("== 分组明细（每组类型数） ==")
    for g in doc.get("groups", []):
        count = m["types_per_group"].get(g["code"], 0)
        flag = "PASS" if rules.get("min_types_per_group", 4) <= count <= rules.get("max_types_per_group", 8) else "FAIL"
        print("%-6s %-12s %2d  %s" % (g["code"], g["name"], count, flag))

    print()
    print("== 需求类型被引用次数 ==")
    for d in doc.get("demand_types", []):
        print("%-14s %-16s %2d" % (d["code"], d["name"], m["demand_refs"].get(d["code"], 0)))

    print()
    print("== 定义字数 ==")
    print("min=%d max=%d avg=%.1f 上限=%d" % (m["definition_chars"]["min"], m["definition_chars"]["max"], m["definition_chars"]["avg"], rules.get("max_definition_chars", 40)))
    print()
    if report["errors"]:
        print("== 失败项 %d 条 ==" % len(report["errors"]))
        for e in report["errors"]:
            print("[%s] %s :: %s (expected=%s actual=%s)" % (e["check"], e["target"], e["message"], e.get("expected"), e.get("actual")))
        print()
        print("结论: FAIL")
        code = 1
    else:
        print("== 失败项 0 条 ==")
        print("结论: PASS（%d 分组 / %d 类型 / %d 需求类型 / %d 配对，定义 %d-%d 字）" % (
            m["groups"], m["capability_types"], m["demand_types"], m["pairs"],
            m["definition_chars"]["min"], m["definition_chars"]["max"]))
        code = 0

    if args.json_out:
        out = Path(args.json_out)
        out.parent.mkdir(parents=True, exist_ok=True)
        out.write_text(json.dumps({"ok": report["ok"], "errors": report["errors"], "metrics": m}, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
        print("JSON 结论: %s" % out.as_posix())
    return code


if __name__ == "__main__":
    raise SystemExit(main())
