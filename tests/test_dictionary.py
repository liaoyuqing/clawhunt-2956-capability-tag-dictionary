"""验收断言、产物一致性与反向对照测试。"""
from __future__ import annotations

import copy
import io
import json
import sys
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT / "scripts"))

from dictionary_lib import load_dictionary, pairs, validate  # noqa: E402
from render_dictionary import render_text_artifacts, render_xlsx  # noqa: E402

DATA = ROOT / "data" / "capability_dictionary.json"


class BaseCase(unittest.TestCase):
    @classmethod
    def setUpClass(cls) -> None:
        cls.doc = load_dictionary(DATA)
        cls.report = validate(cls.doc)

    def checks(self, doc) -> set:
        return {e["check"] for e in validate(doc)["errors"]}

    def mutated(self) -> dict:
        return copy.deepcopy(self.doc)


class TestAcceptanceCriteria(BaseCase):
    def test_ac1_group_count_at_least_ten(self) -> None:
        self.assertGreaterEqual(self.report["metrics"]["groups"], 10)
        self.assertEqual(self.report["metrics"]["groups"], len({g["code"] for g in self.doc["groups"]}))

    def test_ac1_capability_count_at_least_fifty(self) -> None:
        self.assertGreaterEqual(self.report["metrics"]["capability_types"], 50)

    def test_ac1_each_group_has_four_to_eight_types(self) -> None:
        for code, count in self.report["metrics"]["types_per_group"].items():
            self.assertGreaterEqual(count, 4, code)
            self.assertLessEqual(count, 8, code)

    def test_ac2_every_capability_has_a_demand_type(self) -> None:
        for cap in self.doc["capability_types"]:
            self.assertTrue(cap["demand_codes"], cap["code"])

    def test_ac2_no_dangling_demand_code(self) -> None:
        defined = {d["code"] for d in self.doc["demand_types"]}
        used = {code for cap in self.doc["capability_types"] for code in cap["demand_codes"]}
        self.assertEqual(used - defined, set())
        self.assertNotIn("AC2-DANGLING", {e["check"] for e in self.report["errors"]})

    def test_ac2_every_demand_type_is_referenced(self) -> None:
        for code, used in self.report["metrics"]["demand_refs"].items():
            self.assertGreaterEqual(used, 1, code)

    def test_ac3_definitions_are_single_sentence_within_forty_chars(self) -> None:
        for cap in self.doc["capability_types"]:
            text = cap["definition"]
            self.assertLessEqual(len(text), 40, cap["code"])
            self.assertTrue(text.endswith("。"), cap["code"])
            self.assertEqual(sum(1 for ch in text if ch in "。！？!?；;"), 1, cap["code"])

    def test_report_has_no_errors(self) -> None:
        self.assertEqual(self.report["errors"], [])
        self.assertTrue(self.report["ok"])


class TestIntegrity(BaseCase):
    def test_codes_follow_convention_and_match_group(self) -> None:
        for cap in self.doc["capability_types"]:
            prefix, number = cap["code"].split("-")[1], cap["code"].split("-")[2]
            self.assertEqual(prefix, cap["group"])
            self.assertRegex(number, r"^\d{2}$")

    def test_codes_are_unique(self) -> None:
        codes = [c["code"] for c in self.doc["capability_types"]]
        self.assertEqual(len(codes), len(set(codes)))

    def test_names_and_definitions_are_unique(self) -> None:
        names = [c["name"] for c in self.doc["capability_types"]]
        defs = [c["definition"] for c in self.doc["capability_types"]]
        self.assertEqual(len(names), len(set(names)))
        self.assertEqual(len(defs), len(set(defs)))

    def test_examples_are_fictional_and_present(self) -> None:
        for cap in self.doc["capability_types"]:
            self.assertIn("虚构示例", cap["example"], cap["code"])

    def test_pair_index_has_no_missing_side(self) -> None:
        for cap, need in pairs(self.doc):
            self.assertIsNotNone(need, cap["code"])

    def test_metrics_match_source_arrays(self) -> None:
        expected_pairs = sum(len(c["demand_codes"]) for c in self.doc["capability_types"])
        self.assertEqual(self.report["metrics"]["pairs"], expected_pairs)
        self.assertEqual(self.report["metrics"]["demand_types"], len(self.doc["demand_types"]))


class TestGeneratedArtifacts(BaseCase):
    def test_text_artifacts_are_up_to_date(self) -> None:
        for rel, payload in render_text_artifacts(self.doc).items():
            target = ROOT / rel
            self.assertTrue(target.exists(), rel)
            self.assertEqual(target.read_bytes(), payload, "%s 与渲染结果不一致，请重跑渲染脚本" % rel)

    def test_xlsx_sheets_and_row_counts(self) -> None:
        from openpyxl import load_workbook

        wb = load_workbook(io.BytesIO(render_xlsx(self.doc)))
        self.assertEqual(wb.sheetnames, ["说明", "能力供给类型", "供需配对", "需求类型", "分组统计"])
        self.assertEqual(wb["能力供给类型"].max_row, 1 + len(self.doc["capability_types"]))
        self.assertEqual(wb["供需配对"].max_row, 1 + self.report["metrics"]["pairs"])
        self.assertEqual(wb["需求类型"].max_row, 1 + len(self.doc["demand_types"]))
        self.assertEqual(wb["分组统计"].max_row, 1 + len(self.doc["groups"]))

    def test_committed_xlsx_is_readable(self) -> None:
        from openpyxl import load_workbook

        target = ROOT / "exports" / "capability-type-dictionary.xlsx"
        wb = load_workbook(target)
        self.assertEqual(wb["能力供给类型"].max_row, 1 + len(self.doc["capability_types"]))

    def test_csv_row_counts(self) -> None:
        caps_csv = (ROOT / "exports" / "capability-types.csv").read_text(encoding="utf-8-sig").strip().splitlines()
        pairs_csv = (ROOT / "exports" / "demand-capability-pairs.csv").read_text(encoding="utf-8-sig").strip().splitlines()
        self.assertEqual(len(caps_csv), 1 + len(self.doc["capability_types"]))
        self.assertEqual(len(pairs_csv), 1 + self.report["metrics"]["pairs"])

    def test_seed_sql_contains_every_code(self) -> None:
        sql = (ROOT / "exports" / "capability_tag_seed.sql").read_text(encoding="utf-8")
        for cap in self.doc["capability_types"]:
            self.assertIn("'%s'" % cap["code"], sql)


class TestNegativeControls(BaseCase):
    """故意破坏单一事实源，确认校验会变红。"""

    def test_reject_fewer_than_ten_groups(self) -> None:
        doc = self.mutated()
        removed = {g["code"] for g in doc["groups"][9:]}
        doc["groups"] = doc["groups"][:9]
        doc["capability_types"] = [c for c in doc["capability_types"] if c["group"] not in removed]
        self.assertIn("AC1-GROUPS", self.checks(doc))

    def test_reject_fewer_than_fifty_types(self) -> None:
        doc = self.mutated()
        doc["capability_types"] = doc["capability_types"][:49]
        self.assertIn("AC1-TYPES", self.checks(doc))

    def test_reject_group_with_three_types(self) -> None:
        doc = self.mutated()
        code = doc["groups"][0]["code"]
        kept, dropped = [], 0
        for cap in doc["capability_types"]:
            if cap["group"] == code and dropped < 3:
                dropped += 1
                continue
            kept.append(cap)
        doc["capability_types"] = kept
        self.assertIn("AC1-GROUP-SIZE", self.checks(doc))

    def test_reject_dangling_demand_code(self) -> None:
        doc = self.mutated()
        doc["capability_types"][0]["demand_codes"].append("DEM-NOT-EXIST")
        self.assertIn("AC2-DANGLING", self.checks(doc))

    def test_reject_capability_without_demand_type(self) -> None:
        doc = self.mutated()
        doc["capability_types"][0]["demand_codes"] = []
        self.assertIn("AC2-PER-TYPE", self.checks(doc))

    def test_reject_duplicate_demand_reference(self) -> None:
        doc = self.mutated()
        doc["capability_types"][0]["demand_codes"] = ["DEM-SOFT", "DEM-SOFT"]
        self.assertIn("AC2-DUP-REF", self.checks(doc))

    def test_reject_unreferenced_demand_type(self) -> None:
        doc = self.mutated()
        doc["demand_types"].append({"code": "DEM-NEW", "name": "新需求", "family": "测试族", "definition": "用于反向覆盖断言的需求类型。"})
        self.assertIn("AC2-REVERSE", self.checks(doc))

    def test_reject_definition_over_forty_chars(self) -> None:
        doc = self.mutated()
        doc["capability_types"][0]["definition"] = "甲" * 40 + "。"
        self.assertIn("AC3-LEN", self.checks(doc))

    def test_reject_two_sentence_definition(self) -> None:
        doc = self.mutated()
        doc["capability_types"][0]["definition"] = "先做需求梳理。再交付原型。"
        self.assertIn("AC3-SENTENCE", self.checks(doc))

    def test_reject_missing_full_stop(self) -> None:
        doc = self.mutated()
        doc["capability_types"][0]["definition"] = "按业务需求设计并开发定制软件系统"
        self.assertIn("AC3-SENTENCE", self.checks(doc))

    def test_reject_duplicate_name(self) -> None:
        doc = self.mutated()
        doc["capability_types"][1]["name"] = doc["capability_types"][0]["name"]
        self.assertIn("X-NAME-UNIQUE", self.checks(doc))

    def test_reject_code_group_mismatch(self) -> None:
        doc = self.mutated()
        doc["capability_types"][0]["code"] = "SUP-ZZZ-01"
        self.assertIn("X-CODE-GROUP", self.checks(doc))

    def test_negative_controls_do_not_leak_into_source(self) -> None:
        self.assertTrue(validate(load_dictionary(DATA))["ok"])


if __name__ == "__main__":
    unittest.main(verbosity=2)
