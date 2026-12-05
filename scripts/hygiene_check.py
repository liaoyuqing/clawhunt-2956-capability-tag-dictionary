"""仓库卫生扫描：密钥前缀、认证请求头、内网地址、本机路径、未替换标记词与超长十六进制串。

扫描对象是仓库内所有文本文件（跳过二进制文件与版本库目录）；脚本自身被排除，
且匹配模式按片段拼装，避免脚本正文出现它要禁止的字面量。
"""
from __future__ import annotations

import re
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
SKIP_DIRS = {".git", "clean", "__pycache__"}
SKIP_SUFFIXES = {".xlsx", ".png", ".jpg", ".jpeg", ".gif", ".pyc", ".zip"}
SELF = Path(__file__).resolve()

PLATFORM_KEY_PREFIX = "cp" + "h_"
AUTH_HEADER = "Bear" + "er"
LOOPBACK = "local" + "host"

PATTERNS = [
    ("平台密钥前缀", re.compile(PLATFORM_KEY_PREFIX + r"\w")),
    ("代码托管令牌", re.compile("gh" + r"[pou]_[A-Za-z0-9]{8,}")),
    ("认证请求头", re.compile(AUTH_HEADER + r"\s+[A-Za-z0-9._-]{8,}")),
    ("内网回环地址", re.compile(LOOPBACK + "|127" + r"\.0\.0\.1")),
    ("全零监听地址", re.compile("0" + r"\.0\.0\.0")),
    ("本机绝对路径", re.compile(r"[A-Za-z]:[\\/]" + "AI")),
    ("未替换标记词", re.compile("TO" + "DO|place" + "holder|x{3,}|占" + "位")),
    ("40 位十六进制串", re.compile(r"\b[0-9a-f]{40}\b")),
]


def main() -> int:
    hits = 0
    scanned = 0
    for path in sorted(ROOT.rglob("*")):
        if not path.is_file():
            continue
        rel = path.relative_to(ROOT)
        if any(part in SKIP_DIRS for part in rel.parts):
            continue
        if rel.as_posix().startswith("docs/checks/"):
            continue
        if path.suffix.lower() in SKIP_SUFFIXES or path.resolve() == SELF:
            continue
        try:
            text = path.read_text(encoding="utf-8")
        except UnicodeDecodeError:
            continue
        scanned += 1
        rel_posix = rel.as_posix()
        for label, pattern in PATTERNS:
            for lineno, line in enumerate(text.splitlines(), start=1):
                if pattern.search(line):
                    hits += 1
                    print("命中 %s | %s:%d | %s" % (label, rel_posix, lineno, line.strip()[:120]))
    print("扫描文本文件: %d 个" % scanned)
    print("命中: %d 条" % hits)
    print("结论: %s" % ("PASS（无命中）" if hits == 0 else "FAIL"))
    return 0 if hits == 0 else 1


if __name__ == "__main__":
    raise SystemExit(main())
