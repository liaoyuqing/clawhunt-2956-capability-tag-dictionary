"""能力供给类型标签字典：加载、统计与校验。"""
from __future__ import annotations

import json
import re
from pathlib import Path

CAPABILITY_CODE_RE = re.compile(r"^SUP-([A-Z]{3,4})-(\d{2})$")
DEMAND_CODE_RE = re.compile(r"^DEM-[A-Z]{2,8}$")
GROUP_CODE_RE = re.compile(r"^[A-Z]{3,4}$")
TERMINATORS = "。！？!?；;"


def load_dictionary(path: str | Path) -> dict:
    """读取 JSON 单一事实源。"""
    return json.loads(Path(path).read_text(encoding="utf-8"))


def char_len(text: str) -> int:
    """按 Unicode 码点计数，中文按字计。"""
    return len(text)


def sentence_problem(text: str) -> str | None:
    """返回不是“一句话”的原因；合规时返回 None。"""
    if not isinstance(text, str) or not text:
        return "定义为空"
    if text != text.strip():
        return "定义前后含空白"
    if "\n" in text or "\r" in text:
        return "定义含换行"
    hits = [i for i, ch in enumerate(text) if ch in TERMINATORS]
    if len(hits) != 1:
        return "终止标点出现 %d 次，应为 1 次" % len(hits)
    if hits[0] != len(text) - 1:
        return "终止标点不在结尾"
    if text[-1] != "。":
        return "定义应以中文句号结尾"
    return None


def _err(errors: list, check: str, target: str, message: str, expected=None, actual=None) -> None:
    item = {"check": check, "target": target, "message": message}
    if expected is not None:
        item["expected"] = expected
    if actual is not None:
        item["actual"] = actual
    errors.append(item)


def validate(doc: dict) -> dict:
    """校验字典并返回 errors / metrics。只做断言，不修改入参。"""
    errors: list = []
    rules = doc.get("rules") or {}
    groups = doc.get("groups") or []
    demand_types = doc.get("demand_types") or []
    caps = doc.get("capability_types") or []

    def rule(name: str, default: int) -> int:
        value = rules.get(name)
        return value if isinstance(value, int) and not isinstance(value, bool) else default

    min_groups = rule("min_groups", 10)
    min_caps = rule("min_capability_types", 50)
    min_per_group = rule("min_types_per_group", 4)
    max_per_group = rule("max_types_per_group", 8)
    max_def = rule("max_definition_chars", 40)
    min_pairs = rule("min_pairs_per_capability", 1)
    max_name = rule("max_name_chars", 16)
    max_example = rule("max_example_chars", 80)

    # ---- AC1：分组数与类型数 ----
    if len(groups) < min_groups:
        _err(errors, "AC1-GROUPS", "groups", "分组数不足", ">= %d" % min_groups, len(groups))
    if len(caps) < min_caps:
        _err(errors, "AC1-TYPES", "capability_types", "类型数不足", ">= %d" % min_caps, len(caps))

    group_codes = []
    for idx, g in enumerate(groups):
        code = g.get("code", "")
        group_codes.append(code)
        if not GROUP_CODE_RE.match(code or ""):
            _err(errors, "X-GROUP-CODE", "groups[%d]" % idx, "分组编码格式应为 3-4 位大写字母", "A-Z{3,4}", code)
        if not (g.get("name") or "").strip():
            _err(errors, "X-GROUP-NAME", "groups[%d]" % idx, "分组名称为空")
        if g.get("order") != idx + 1:
            _err(errors, "X-GROUP-ORDER", "groups[%d]" % idx, "分组序号应与数组顺序一致", idx + 1, g.get("order"))
    if len(set(group_codes)) != len(group_codes):
        _err(errors, "X-GROUP-UNIQUE", "groups", "分组编码重复")

    types_per_group: dict = {code: 0 for code in group_codes}
    demand_refs: dict = {d.get("code", ""): 0 for d in demand_types}
    group_seen: dict = {code: [] for code in group_codes}

    cap_codes = []
    cap_names = []
    definitions = []
    def_lens = []
    example_lens = []
    pair_count = 0

    for idx, c in enumerate(caps):
        code = c.get("code", "")
        cap_codes.append(code)
        name = c.get("name", "")
        definition = c.get("definition", "")
        example = c.get("example", "")
        cap_names.append(name)
        definitions.append(definition)

        m = CAPABILITY_CODE_RE.match(code or "")
        if not m:
            _err(errors, "X-CODE-FORMAT", "capability_types[%d]" % idx, "编码格式应为 SUP-分组-两位序号", "SUP-XXX-00", code)
        else:
            prefix = m.group(1)
            if prefix != c.get("group"):
                _err(errors, "X-CODE-GROUP", code, "编码前缀与所属分组不一致", c.get("group"), prefix)
            group_seen.setdefault(prefix, []).append(int(m.group(2)))

        gcode = c.get("group")
        if gcode not in group_codes:
            _err(errors, "X-GROUP-REF", code, "所属分组不存在", "已定义分组", gcode)
        else:
            types_per_group[gcode] += 1

        if not name or len(name) > max_name:
            _err(errors, "X-NAME-LEN", code, "名称缺失或超长", "2-%d 字" % max_name, len(name))

        if not definition:
            _err(errors, "AC3-EMPTY", code, "定义缺失")
        else:
            n = char_len(definition)
            def_lens.append(n)
            if n > max_def:
                _err(errors, "AC3-LEN", code, "定义超过 %d 字" % max_def, "<= %d" % max_def, "%d 字" % n)
            problem = sentence_problem(definition)
            if problem:
                _err(errors, "AC3-SENTENCE", code, problem, "一句话 + 中文句号结尾", definition)

        if not example or "虚构示例" not in example:
            _err(errors, "X-EXAMPLE", code, "虚构示例缺失或未标注虚构")
        else:
            example_lens.append(char_len(example))
            if char_len(example) > max_example:
                _err(errors, "X-EXAMPLE-LEN", code, "虚构示例超过 %d 字" % max_example, "<= %d" % max_example, char_len(example))

        refs = c.get("demand_codes")
        if not isinstance(refs, list) or len(refs) < min_pairs:
            _err(errors, "AC2-PER-TYPE", code, "每个类型至少配对 1 个需求类型", ">= %d" % min_pairs, 0 if not refs else len(refs))
            refs = refs if isinstance(refs, list) else []
        if len(set(refs)) != len(refs):
            _err(errors, "AC2-DUP-REF", code, "同一类型内需求编码重复", "无重复", refs)
        for ref in refs:
            pair_count += 1
            if ref not in demand_refs:
                _err(errors, "AC2-DANGLING", code, "配对编码在需求类型字典中不存在", "已定义需求编码", ref)
            else:
                demand_refs[ref] += 1

    # 组内编码连续性
    for gcode, numbers in group_seen.items():
        if numbers and sorted(numbers) != list(range(1, len(numbers) + 1)):
            _err(errors, "X-CODE-SEQUENCE", gcode, "组内序号不连续", "1..n", sorted(numbers))

    for gcode, count in types_per_group.items():
        if count < min_per_group or count > max_per_group:
            _err(errors, "AC1-GROUP-SIZE", gcode, "每组类型数不在区间内", "%d-%d" % (min_per_group, max_per_group), count)

    if len(set(cap_codes)) != len(cap_codes):
        _err(errors, "X-CODE-UNIQUE", "capability_types", "能力供给编码重复")
    if len(set(cap_names)) != len(cap_names):
        _err(errors, "X-NAME-UNIQUE", "capability_types", "类型名称重复")
    if len(set(definitions)) != len(definitions):
        _err(errors, "X-DEF-UNIQUE", "capability_types", "类型定义重复")

    # ---- 需求类型字典 ----
    demand_codes = []
    demand_names = []
    for idx, d in enumerate(demand_types):
        code = d.get("code", "")
        demand_codes.append(code)
        demand_names.append(d.get("name", ""))
        if not DEMAND_CODE_RE.match(code or ""):
            _err(errors, "X-DEMAND-CODE", "demand_types[%d]" % idx, "需求编码格式应为 DEM-语义缩写", "DEM-XXX", code)
        if not (d.get("name") or "").strip():
            _err(errors, "X-DEMAND-NAME", "demand_types[%d]" % idx, "需求名称为空")
        problem = sentence_problem(d.get("definition", ""))
        if problem:
            _err(errors, "X-DEMAND-DEF", code, "需求定义不满足一句话约定：" + problem)
    if len(set(demand_codes)) != len(demand_codes):
        _err(errors, "X-DEMAND-UNIQUE", "demand_types", "需求编码重复")
    if len(set(demand_names)) != len(demand_names):
        _err(errors, "X-DEMAND-NAME-UNIQUE", "demand_types", "需求名称重复")

    if rules.get("require_all_demand_types_covered", True):
        for code, used in demand_refs.items():
            if used == 0:
                _err(errors, "AC2-REVERSE", code, "需求类型未被任何能力类型引用", ">= 1", 0)

    metrics = {
        "groups": len(groups),
        "capability_types": len(caps),
        "demand_types": len(demand_types),
        "pairs": pair_count,
        "types_per_group": types_per_group,
        "demand_refs": demand_refs,
        "definition_chars": {
            "min": min(def_lens) if def_lens else 0,
            "max": max(def_lens) if def_lens else 0,
            "avg": round(sum(def_lens) / len(def_lens), 1) if def_lens else 0,
        },
        "example_chars_max": max(example_lens) if example_lens else 0,
        "min_types_per_group": min(types_per_group.values()) if types_per_group else 0,
        "max_types_per_group": max(types_per_group.values()) if types_per_group else 0,
        "max_capability_refs": max(demand_refs.values()) if demand_refs else 0,
        "min_capability_refs": min(demand_refs.values()) if demand_refs else 0,
        "pair_count_per_capability": {
            c.get("code", ""): len(c.get("demand_codes") or []) for c in caps
        },
    }
    return {"ok": not errors, "errors": errors, "metrics": metrics}


def pairs(doc: dict) -> list:
    """展开供需配对，返回 (能力, 需求) 列表。"""
    index = {d["code"]: d for d in doc.get("demand_types", [])}
    out = []
    for c in doc.get("capability_types", []):
        for code in c.get("demand_codes", []):
            out.append((c, index.get(code)))
    return out


def load_and_validate(path: str | Path) -> tuple:
    doc = load_dictionary(path)
    return doc, validate(doc)
