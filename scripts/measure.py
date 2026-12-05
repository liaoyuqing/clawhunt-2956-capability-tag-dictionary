"""输出可复算的实测值清单（供交付正文与证据使用）。"""
from __future__ import annotations

import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))

from dictionary_lib import load_dictionary, validate  # noqa: E402

ROOT = Path(__file__).resolve().parent.parent
DATA = ROOT / "data" / "capability_dictionary.json"
ARTIFACTS = [
    "docs/capability-dictionary.md",
    "docs/demand-types.md",
    "docs/demand-mapping.md",
    "exports/capability-types.csv",
    "exports/demand-capability-pairs.csv",
    "exports/capability_tag_seed.sql",
    "exports/capability-type-dictionary.xlsx",
]


def main() -> int:
    doc = load_dictionary(DATA)
    report = validate(doc)
    m = report["metrics"]
    print("数据源: %s" % DATA.relative_to(ROOT).as_posix())
    print("分组数: %d" % m["groups"])
    print("能力供给类型数: %d" % m["capability_types"])
    print("需求类型数: %d" % m["demand_types"])
    print("配对条目数: %d" % m["pairs"])
    print("定义字数: min=%d max=%d avg=%.1f" % (m["definition_chars"]["min"], m["definition_chars"]["max"], m["definition_chars"]["avg"]))
    print("每组类型数: min=%d max=%d" % (m["min_types_per_group"], m["max_types_per_group"]))
    print("每需求被引用次数: min=%d max=%d" % (m["min_capability_refs"], m["max_capability_refs"]))
    print("每类型配对次数: min=%d max=%d" % (min(m["pair_count_per_capability"].values()), max(m["pair_count_per_capability"].values())))
    print("名称去重后: %d / %d" % (len({c["name"] for c in doc["capability_types"]}), m["capability_types"]))
    print("定义去重后: %d / %d" % (len({c["definition"] for c in doc["capability_types"]}), m["capability_types"]))
    print("校验结论: %s（失败项 %d 条）" % ("PASS" if report["ok"] else "FAIL", len(report["errors"])))
    print()
    print("分组明细:")
    group_names = {g["code"]: g["name"] for g in doc["groups"]}
    for code, count in m["types_per_group"].items():
        print("  %-5s %-10s %d" % (code, group_names.get(code, ""), count))
    print()
    print("产物字节数:")
    total = 0
    for rel in ARTIFACTS:
        size = (ROOT / rel).stat().st_size
        total += size
        print("  %-46s %8d" % (rel, size))
    print("  %-46s %8d" % ("合计", total))
    from openpyxl import load_workbook

    wb = load_workbook(ROOT / "exports" / "capability-type-dictionary.xlsx")
    print()
    print("XLSX 工作表行数（含表头）:")
    for name in wb.sheetnames:
        print("  %-12s %3d 行 x %2d 列" % (name, wb[name].max_row, wb[name].max_column))
    return 0 if report["ok"] else 1


if __name__ == "__main__":
    raise SystemExit(main())
