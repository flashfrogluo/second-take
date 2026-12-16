#!/usr/bin/env python3
"""Sync a checkout with the reviewed description beside this script."""
import re
import sys
from pathlib import Path

NEW_DESCRIPTION = next(
    line.split(": ", 1)[1].strip('"')
    for line in (Path(__file__).resolve().parents[1] / "SKILL.md").read_text(encoding="utf-8").splitlines()
    if line.startswith("description: ")
)


def main() -> int:
    args = [a for a in sys.argv[1:] if not a.startswith("--")]
    dry = "--dry-run" in sys.argv
    if len(args) != 1 or any(a.startswith("--") and a != "--dry-run" for a in sys.argv[1:]):
        print(__doc__)
        return 2
    root = Path(args[0]).expanduser().resolve()
    skill = root / "SKILL.md"
    if not skill.exists():
        print(f"✗ 未找到 {skill}")
        return 1

    text = skill.read_text(encoding="utf-8")
    m = re.match(r"^(---\n)(.*?)(\n---\n)", text, re.S)
    if not m:
        print("✗ SKILL.md 没有 frontmatter，未改动")
        return 1

    fm = m.group(2)
    dm = re.search(r'^description:\s*"(.*?)"\s*$', fm, re.S | re.M)
    if not dm:
        print("✗ 未找到双引号包裹的 description（若为未加引号的多行，请手工处理）")
        return 1

    old = dm.group(1)
    if old.strip() == NEW_DESCRIPTION.strip():
        print("  description 已是最新，无需改动")
        return 0

    print(f"  description 长度 {len(old)} → {len(NEW_DESCRIPTION)}")
    print("  --- 旧开头 ---")
    print("  " + old[:110].replace("\n", " ") + " …")
    print("  --- 新开头 ---")
    print("  " + NEW_DESCRIPTION[:110] + " …")

    if ":" in NEW_DESCRIPTION and not NEW_DESCRIPTION.startswith('"'):
        print("  ✓ 已用双引号包裹（含冒号，必须包裹，否则 YAML 解析失败会导致静默不可安装）")

    new_fm = fm[: dm.start(1)] + NEW_DESCRIPTION + fm[dm.end(1):]
    new_text = m.group(1) + new_fm + m.group(3) + text[m.end():]

    if dry:
        print("  (dry-run) 未写入")
        return 0
    skill.write_text(new_text, encoding="utf-8")
    print("  ✓ 已写入 SKILL.md")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
