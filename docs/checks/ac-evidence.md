# 验收标准与证据对照

所有数字由仓库内脚本现场计算，命令与输出原样保存在同目录日志。

| 验收标准 | 判据命令 | 期望值 | 实测值 | 证据文件 |
| --- | --- | --- | --- | --- |
| AC1 不少于 10 个分组 | `python scripts/validate_dictionary.py` | `分组数 >= 10` | 14 | `docs/checks/validate.log`、`docs/checks/measure.log` |
| AC1 不少于 50 个类型 | `python scripts/validate_dictionary.py` | `类型数 >= 50` | 72 | 同上 |
| AC1 每组 4 - 8 个类型 | `python scripts/validate_dictionary.py` | 每组 4 - 8 | 4 - 6（TECH 6、MFG 6、LEGL 6、DAIA 6，CAPI 4、LOGI 4，其余 5） | `docs/checks/validate.log` 分组明细 |
| AC2 每个类型至少 1 个需求类型 | `python scripts/validate_dictionary.py` | 每类型配对数 >= 1 | 最少 1、最多 2，共 99 条 | `docs/checks/measure.log` 第 9 行 |
| AC2 配对表无悬空编码 | `python scripts/validate_dictionary.py` | `AC2-DANGLING` 命中 0 条 | 0 条 | `docs/checks/validate.log` 失败项 |
| AC2 每个需求类型都被引用 | `python scripts/validate_dictionary.py` | `AC2-REVERSE` 命中 0 条 | 0 条（25 个需求类型全部覆盖） | `docs/checks/validate.log` |
| AC3 定义为一句话 | `python scripts/validate_dictionary.py` | 全串仅 1 个终止标点且在结尾 | 72 / 72 通过 | `docs/checks/validate.log`；反向对照见 `docs/checks/unittest.log` |
| AC3 定义不超过 40 字 | `python scripts/validate_dictionary.py` | 最长 <= 40 | 最长 20 字（最短 16、平均 18.2） | `docs/checks/measure.log` 第 6 行 |
| 回归一致性 | `python -m unittest discover -s tests -v` | `Ran 32 tests`、`OK` | 32 项全部通过 | `docs/checks/unittest.log` |
| 仓库卫生 | `python scripts/hygiene_check.py` | 命中 0 条 | 0 条（扫描 15 个文本文件，`docs/checks` 日志目录除外） | `docs/checks/hygiene.log` |

## 反向对照（故意改坏数据，要求校验变红）

`tests/test_dictionary.py::TestNegativeControls` 共 13 项，每项在内存副本上制造一种缺陷，断言对应断言编号出现：

| 制造的问题 | 期望命中的断言 |
| --- | --- |
| 分组只剩 9 个 | `AC1-GROUPS` |
| 类型只剩 49 个 | `AC1-TYPES` |
| 某组只留 3 个类型 | `AC1-GROUP-SIZE` |
| 配对填入不存在的需求编码 | `AC2-DANGLING` |
| 某类型需求配对清空 | `AC2-PER-TYPE` |
| 同一类型重复引用同一需求 | `AC2-DUP-REF` |
| 新增一个没人引用的需求类型 | `AC2-REVERSE` |
| 定义写到 41 字 | `AC3-LEN` |
| 定义写成两句话 | `AC3-SENTENCE` |
| 定义缺句号 | `AC3-SENTENCE` |
| 两个类型重名 | `X-NAME-UNIQUE` |
| 编码前缀与分组不符 | `X-CODE-GROUP` |
| 反向对照结束后回读原文件 | 原文件仍为 PASS |

## 复跑顺序

```bash
python scripts/validate_dictionary.py
python scripts/render_dictionary.py
python -m unittest discover -s tests -v
python scripts/measure.py
python scripts/hygiene_check.py
```

前四条命令的退出码均应为 0；最后一条应为 0（无命中）。渲染脚本在覆盖 `docs/` 与 `exports/` 后，`TestGeneratedArtifacts` 会比对文本产物与实时渲染结果，不一致即失败。
