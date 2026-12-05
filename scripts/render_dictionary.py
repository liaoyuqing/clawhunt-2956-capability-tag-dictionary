"""把单一事实源渲染为 Markdown、CSV、XLSX 与 SQL 种子。"""
from __future__ import annotations

import argparse
import csv
import io
import sys
import uuid
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))

from dictionary_lib import load_dictionary, pairs, validate  # noqa: E402

ROOT = Path(__file__).resolve().parent.parent
DEFAULT_DATA = ROOT / "data" / "capability_dictionary.json"


def _cell(text) -> str:
    return str(text).replace("|", "\\|").replace("\n", " ")


def render_capability_markdown(doc: dict, metrics: dict) -> str:
    rules = doc.get("rules", {})
    lines = [
        "# 能力供给类型标签字典",
        "",
        "> 单一事实源：`data/capability_dictionary.json`。本文件由 `scripts/render_dictionary.py` 生成，请勿手工编辑；改动请修改 JSON 后重跑脚本与校验。",
        "",
        "## 1. 概览",
        "",
        "| 统计项 | 数值 | 口径 |",
        "| --- | --- | --- |",
        "| 分组数 | %d | 不少于 %d 个 |" % (metrics["groups"], rules.get("min_groups", 10)),
        "| 能力供给类型数 | %d | 不少于 %d 个 |" % (metrics["capability_types"], rules.get("min_capability_types", 50)),
        "| 每组类型数 | %d - %d | 每组 %d - %d 个 |" % (metrics["min_types_per_group"], metrics["max_types_per_group"], rules.get("min_types_per_group", 4), rules.get("max_types_per_group", 8)),
        "| 需求类型数 | %d | 配对表引用的需求类型全集 |" % metrics["demand_types"],
        "| 供需配对条目 | %d | 每个类型至少 %d 条 |" % (metrics["pairs"], rules.get("min_pairs_per_capability", 1)),
        "| 定义字数 | %d - %d | 单句，不超过 %d 字 |" % (metrics["definition_chars"]["min"], metrics["definition_chars"]["max"], rules.get("max_definition_chars", 40)),
        "| 定义平均字数 | %.1f | 按 Unicode 码点计 |" % metrics["definition_chars"]["avg"],
        "",
        "字段约定：编码 `SUP-{分组编码}-{两位序号}`，定义为一句话并以中文句号结尾，虚构示例仅用于说明用法。",
        "",
        "## 2. 分组索引",
        "",
        "| 序号 | 分组编码 | 分组名称 | 类型数 | 说明 |",
        "| --- | --- | --- | --- | --- |",
    ]
    for g in doc["groups"]:
        lines.append("| %d | %s | %s | %d | %s |" % (g["order"], g["code"], g["name"], metrics["types_per_group"].get(g["code"], 0), _cell(g.get("description", ""))))
    lines += ["", "## 3. 类型明细", ""]
    index = {d["code"]: d for d in doc["demand_types"]}
    for g in doc["groups"]:
        caps = [c for c in doc["capability_types"] if c["group"] == g["code"]]
        lines.append("### 3.%d %s（%s，%d 个类型）" % (g["order"], g["name"], g["code"], len(caps)))
        lines.append("")
        lines.append("| 编码 | 类型名称 | 定义 | 对应需求类型 | 虚构示例 |")
        lines.append("| --- | --- | --- | --- | --- |")
        for c in caps:
            refs = "；".join("%s %s" % (code, index[code]["name"]) for code in c["demand_codes"])
            lines.append("| %s | %s | %s | %s | %s |" % (c["code"], _cell(c["name"]), _cell(c["definition"]), _cell(refs), _cell(c["example"])))
        lines.append("")
    lines += [
        "## 4. 维护方式",
        "",
        "1. 修改 `data/capability_dictionary.json`：新增类型时同步补齐 `demand_codes`，并把新需求类型登记到 `demand_types`。",
        "2. 运行 `python scripts/validate_dictionary.py`，要求输出 `结论: PASS` 且退出码为 0。",
        "3. 运行 `python scripts/render_dictionary.py` 重新生成本目录 Markdown 与 `exports/` 下的 CSV、XLSX、SQL。",
        "4. 运行 `python -m unittest discover -s tests -v`，确认验收断言与反向对照全部通过。",
        "",
    ]
    return "\n".join(lines)


def render_demand_types_markdown(doc: dict, metrics: dict) -> str:
    lines = [
        "# 需求类型字典（配对表的被引用侧）",
        "",
        "> 本文件由 `scripts/render_dictionary.py` 生成。需求类型是能力供给类型的配对目标，编码格式 `DEM-{语义缩写}`。",
        "",
        "| 序号 | 编码 | 名称 | 所属族 | 定义 | 被引用次数 |",
        "| --- | --- | --- | --- | --- | --- |",
    ]
    for i, d in enumerate(doc["demand_types"], start=1):
        lines.append("| %d | %s | %s | %s | %s | %d |" % (i, d["code"], _cell(d["name"]), _cell(d.get("family", "")), _cell(d["definition"]), metrics["demand_refs"].get(d["code"], 0)))
    lines += ["", "共 %d 个需求类型，全部至少被 1 个能力供给类型引用。" % metrics["demand_types"], ""]
    return "\n".join(lines)


def render_mapping_markdown(doc: dict, metrics: dict) -> str:
    index = {d["code"]: d for d in doc["demand_types"]}
    lines = [
        "# 能力供给与需求类型配对表",
        "",
        "> 本文件由 `scripts/render_dictionary.py` 生成，配对关系源自 `data/capability_dictionary.json` 的 `capability_types[].demand_codes`。",
        "",
        "配对共 %d 条，覆盖 %d 个能力供给类型与 %d 个需求类型；无悬空编码（每一条 `demand_code` 都能在需求类型字典中命中）。" % (metrics["pairs"], metrics["capability_types"], metrics["demand_types"]),
        "",
        "## 1. 配对总表",
        "",
        "| 序号 | 供给编码 | 供给名称 | 需求编码 | 需求名称 | 需求族 |",
        "| --- | --- | --- | --- | --- | --- |",
    ]
    for i, (cap, need) in enumerate(pairs(doc), start=1):
        lines.append("| %d | %s | %s | %s | %s | %s |" % (i, cap["code"], _cell(cap["name"]), need["code"], _cell(need["name"]), _cell(need.get("family", ""))))
    lines += ["", "## 2. 按需求类型反查", "", "| 需求编码 | 需求名称 | 引用它的供给编码 | 供给数 |", "| --- | --- | --- | --- |"]
    for d in doc["demand_types"]:
        refs = [c["code"] for c in doc["capability_types"] if d["code"] in c["demand_codes"]]
        lines.append("| %s | %s | %s | %d |" % (d["code"], _cell(d["name"]), "、".join(refs), len(refs)))
    lines += ["", "## 3. 一致性口径", "", "- 悬空编码：指配对表中出现、但需求类型字典中不存在的编码；校验脚本按 `AC2-DANGLING` 断言其数量为 0。", "- 反向覆盖：每个需求类型至少被 1 个能力供给类型引用，校验脚本按 `AC2-REVERSE` 断言。", ""]
    return "\n".join(lines)


def render_capability_csv(doc: dict) -> bytes:
    index = {d["code"]: d for d in doc["demand_types"]}
    out = io.StringIO()
    writer = csv.writer(out, lineterminator="\n")
    writer.writerow(["编码", "分组编码", "分组名称", "类型名称", "定义", "定义字数", "需求编码", "需求名称", "虚构示例"])
    group_names = {g["code"]: g["name"] for g in doc["groups"]}
    for c in doc["capability_types"]:
        writer.writerow([
            c["code"], c["group"], group_names.get(c["group"], ""), c["name"], c["definition"], len(c["definition"]),
            ";".join(c["demand_codes"]),
            ";".join(index[code]["name"] for code in c["demand_codes"]),
            c["example"],
        ])
    return ("\ufeff" + out.getvalue()).encode("utf-8")


def render_pairs_csv(doc: dict) -> bytes:
    out = io.StringIO()
    writer = csv.writer(out, lineterminator="\n")
    writer.writerow(["序号", "供给编码", "供给名称", "需求编码", "需求名称", "需求族"])
    for i, (cap, need) in enumerate(pairs(doc), start=1):
        writer.writerow([i, cap["code"], cap["name"], need["code"], need["name"], need.get("family", "")])
    return ("\ufeff" + out.getvalue()).encode("utf-8")


def _sql_str(text) -> str:
    return "'" + str(text).replace("'", "''") + "'"


def render_seed_sql(doc: dict) -> bytes:
    def uid(kind: str, code: str) -> str:
        return str(uuid.uuid5(uuid.NAMESPACE_URL, "urn:clawhunt:%s:%s" % (kind, code)))

    group_names = {g["code"]: g["name"] for g in doc["groups"]}
    lines = [
        "-- 能力供给类型标签字典种子数据（PostgreSQL 16）",
        "-- 由 scripts/render_dictionary.py 根据 data/capability_dictionary.json 生成，请勿手工编辑。",
        "-- 主键使用 uuid5 确定性生成，重复执行不会产生新行。",
        "BEGIN;",
        "",
        "CREATE TABLE IF NOT EXISTS capability_tag (",
        "    id uuid PRIMARY KEY,",
        "    org_id uuid,",
        "    site_id uuid,",
        "    code text NOT NULL UNIQUE,",
        "    group_code text NOT NULL,",
        "    group_name text NOT NULL,",
        "    name text NOT NULL,",
        "    definition text NOT NULL,",
        "    example text,",
        "    created_at timestamptz NOT NULL DEFAULT now(),",
        "    created_by uuid,",
        "    updated_at timestamptz NOT NULL DEFAULT now(),",
        "    deleted_at timestamptz",
        ");",
        "",
        "CREATE TABLE IF NOT EXISTS capability_demand_pair (",
        "    id uuid PRIMARY KEY,",
        "    org_id uuid,",
        "    site_id uuid,",
        "    capability_code text NOT NULL REFERENCES capability_tag (code),",
        "    demand_code text NOT NULL,",
        "    created_at timestamptz NOT NULL DEFAULT now(),",
        "    created_by uuid,",
        "    updated_at timestamptz NOT NULL DEFAULT now(),",
        "    deleted_at timestamptz,",
        "    UNIQUE (capability_code, demand_code)",
        ");",
        "",
        "INSERT INTO capability_tag (id, code, group_code, group_name, name, definition, example) VALUES",
    ]
    rows = []
    for c in doc["capability_types"]:
        rows.append("  (%s, %s, %s, %s, %s, %s, %s)" % (
            _sql_str(uid("capability", c["code"])), _sql_str(c["code"]), _sql_str(c["group"]),
            _sql_str(group_names.get(c["group"], "")), _sql_str(c["name"]), _sql_str(c["definition"]), _sql_str(c["example"])))
    lines.append(",\n".join(rows) + "")
    lines += ["ON CONFLICT (code) DO NOTHING;", "", "INSERT INTO capability_demand_pair (id, capability_code, demand_code) VALUES"]
    prow = []
    for cap, need in pairs(doc):
        key = "%s|%s" % (cap["code"], need["code"])
        prow.append("  (%s, %s, %s)" % (_sql_str(uid("pair", key)), _sql_str(cap["code"]), _sql_str(need["code"])))
    lines.append(",\n".join(prow))
    lines += ["ON CONFLICT (capability_code, demand_code) DO NOTHING;", "", "COMMIT;", ""]
    return ("\n".join(lines)).encode("utf-8")


def render_text_artifacts(doc: dict) -> dict:
    report = validate(doc)
    metrics = report["metrics"]
    return {
        "docs/capability-dictionary.md": render_capability_markdown(doc, metrics).encode("utf-8"),
        "docs/demand-types.md": render_demand_types_markdown(doc, metrics).encode("utf-8"),
        "docs/demand-mapping.md": render_mapping_markdown(doc, metrics).encode("utf-8"),
        "exports/capability-types.csv": render_capability_csv(doc),
        "exports/demand-capability-pairs.csv": render_pairs_csv(doc),
        "exports/capability_tag_seed.sql": render_seed_sql(doc),
    }


def render_xlsx(doc: dict) -> bytes:
    from openpyxl import Workbook
    from openpyxl.styles import Alignment, Border, Font, PatternFill, Side
    from openpyxl.utils import get_column_letter

    report = validate(doc)
    metrics = report["metrics"]
    rules = doc.get("rules", {})
    header_fill = PatternFill("solid", fgColor="1F4E5A")
    header_font = Font(color="FFFFFF", bold=True, size=11)
    thin = Side(style="thin", color="B7C4C8")
    border = Border(left=thin, right=thin, top=thin, bottom=thin)
    wrap = Alignment(vertical="top", wrap_text=True)

    wb = Workbook()

    def style_sheet(ws, widths) -> None:
        for idx, width in enumerate(widths, start=1):
            ws.column_dimensions[get_column_letter(idx)].width = width
        for cell in ws[1]:
            cell.fill = header_fill
            cell.font = header_font
            cell.alignment = Alignment(vertical="center", horizontal="center", wrap_text=True)
            cell.border = border
        for row in ws.iter_rows(min_row=2):
            for cell in row:
                cell.alignment = wrap
                cell.border = border
        ws.freeze_panes = "A2"
        ws.auto_filter.ref = ws.dimensions

    ws = wb.active
    ws.title = "说明"
    meta = doc.get("meta", {})
    info = [
        ("字典名称", meta.get("name", "")),
        ("版本", meta.get("version", "")),
        ("适用阶段", meta.get("stage", "")),
        ("工单", meta.get("ticket", "")),
        ("用途", meta.get("purpose", "")),
        ("生成方式", "python scripts/render_dictionary.py（数据源 data/capability_dictionary.json）"),
        ("生成时校验", "PASS" if report["ok"] else "FAIL（%d 条）" % len(report["errors"])),
        ("分组数", metrics["groups"]),
        ("能力供给类型数", metrics["capability_types"]),
        ("需求类型数", metrics["demand_types"]),
        ("供需配对条目", metrics["pairs"]),
        ("定义字数区间", "%d - %d（上限 %d）" % (metrics["definition_chars"]["min"], metrics["definition_chars"]["max"], rules.get("max_definition_chars", 40))),
        ("每组类型数区间", "%d - %d" % (metrics["min_types_per_group"], metrics["max_types_per_group"])),
    ]
    ws.append(["项目", "内容"])
    for key, value in info:
        ws.append([key, value])
    style_sheet(ws, [18, 96])

    ws = wb.create_sheet("能力供给类型")
    ws.append(["序号", "编码", "分组编码", "分组名称", "类型名称", "定义", "定义字数", "需求编码", "需求名称", "虚构示例"])
    group_names = {g["code"]: g["name"] for g in doc["groups"]}
    index = {d["code"]: d for d in doc["demand_types"]}
    for i, c in enumerate(doc["capability_types"], start=1):
        ws.append([
            i, c["code"], c["group"], group_names.get(c["group"], ""), c["name"], c["definition"], len(c["definition"]),
            "；".join(c["demand_codes"]),
            "；".join(index[code]["name"] for code in c["demand_codes"]),
            c["example"],
        ])
    style_sheet(ws, [6, 14, 10, 16, 22, 44, 10, 26, 30, 46])

    ws = wb.create_sheet("供需配对")
    ws.append(["序号", "供给编码", "供给名称", "需求编码", "需求名称", "需求族"])
    for i, (cap, need) in enumerate(pairs(doc), start=1):
        ws.append([i, cap["code"], cap["name"], need["code"], need["name"], need.get("family", "")])
    style_sheet(ws, [6, 14, 24, 14, 22, 16])

    ws = wb.create_sheet("需求类型")
    ws.append(["序号", "编码", "名称", "所属族", "定义", "被引用次数"])
    for i, d in enumerate(doc["demand_types"], start=1):
        ws.append([i, d["code"], d["name"], d.get("family", ""), d["definition"], metrics["demand_refs"].get(d["code"], 0)])
    style_sheet(ws, [6, 14, 22, 16, 46, 12])

    ws = wb.create_sheet("分组统计")
    ws.append(["分组编码", "分组名称", "类型数", "是否满足每组区间", "说明"])
    for g in doc["groups"]:
        count = metrics["types_per_group"].get(g["code"], 0)
        ok = rules.get("min_types_per_group", 4) <= count <= rules.get("max_types_per_group", 8)
        ws.append([g["code"], g["name"], count, "是" if ok else "否", g.get("description", "")])
    style_sheet(ws, [10, 18, 8, 18, 40])

    buffer = io.BytesIO()
    wb.save(buffer)
    return buffer.getvalue()


def _xlsx_same_values(path: Path, payload: bytes) -> bool:
    """逐单元格比较已存在的 XLSX 与新渲染结果，用于避免无意义重写。"""
    try:
        from openpyxl import load_workbook

        new = load_workbook(io.BytesIO(payload))
        old = load_workbook(path)
    except Exception:
        return False
    if new.sheetnames != old.sheetnames:
        return False
    for name in new.sheetnames:
        a, b = old[name], new[name]
        if a.max_row != b.max_row or a.max_column != b.max_column:
            return False
        for row_a, row_b in zip(a.iter_rows(values_only=True), b.iter_rows(values_only=True)):
            if row_a != row_b:
                return False
    return True


def write_all(doc: dict, root: Path) -> list:
    written = []
    for rel, payload in render_text_artifacts(doc).items():
        target = root / rel
        target.parent.mkdir(parents=True, exist_ok=True)
        target.write_bytes(payload)
        written.append((rel, len(payload)))
    xlsx = render_xlsx(doc)
    target = root / "exports" / "capability-type-dictionary.xlsx"
    target.parent.mkdir(parents=True, exist_ok=True)
    if target.exists() and _xlsx_same_values(target, xlsx):
        written.append(("exports/capability-type-dictionary.xlsx", target.stat().st_size))
    else:
        target.write_bytes(xlsx)
        written.append(("exports/capability-type-dictionary.xlsx", len(xlsx)))
    return written


def main(argv=None) -> int:
    parser = argparse.ArgumentParser(description="渲染能力供给类型标签字典产物")
    parser.add_argument("--data", default=str(DEFAULT_DATA))
    parser.add_argument("--root", default=str(ROOT))
    args = parser.parse_args(argv)
    doc = load_dictionary(args.data)
    report = validate(doc)
    if not report["ok"]:
        print("校验未通过，拒绝渲染：%d 条失败项" % len(report["errors"]))
        for e in report["errors"]:
            print("[%s] %s :: %s" % (e["check"], e["target"], e["message"]))
        return 1
    for rel, size in write_all(doc, Path(args.root)):
        print("写出 %-46s %8d 字节" % (rel, size))
    m = report["metrics"]
    print("渲染完成：%d 分组 / %d 类型 / %d 需求类型 / %d 配对" % (m["groups"], m["capability_types"], m["demand_types"], m["pairs"]))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
