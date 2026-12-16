#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""Validation suite for the second-take skill.

Structural smoke checks only: nonempty instructions, constraints, sample 用户指令
preservation, frontmatter and links. Passing does not establish semantic quality.

Subcommands:
  skill            Validate SKILL.md frontmatter has name / version / description.
  links            Check README internal Markdown links resolve to real files.
  retake <file>    Validate a retake-note text for the three required elements.
  all              Run skill + links + sample self-tests (CI entry point).

Exit code is non-zero when any check fails, so CI turns red on regression.
"""
import sys
import os
import re
import json
import glob
from pathlib import Path
from urllib.parse import unquote

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
SKILL_MD = os.path.join(ROOT, "SKILL.md")
README_MD = os.path.join(ROOT, "README.md")
SAMPLES = os.path.join(ROOT, "tests", "samples")

# Heuristic keyword sets for the three required elements of a retake note.
DIAGNOSIS_HINTS = ["诊断", "问题", "缺陷", "症状", "漏", "矛盾", "无据", "模糊",
                   "错误", "不成立", "缺", "冲突"]
COPY_HINTS = ["复制", "粘回", "整段复制", "重拍单", "优化指令", "retake"]
CONSTRAINT_HINTS = ["约束", "不要", "禁止", "必须", "不改", "保持", "注意", "边界",
                    "只输出", "禁用", "不得", "不可", "不编造", "不增设"]


def _has_bullets(text):
    return bool(re.search(r'(?m)^\s*([-*]|\d+\.)\s', text))


def check_retake_note(text, original=None):
    """Return {diagnosis, instruction, constraint, problems[]} for a note."""
    problems = []

    text = text.replace("\r\n", "\n")
    fence = re.compile(r"(?m)^```(?!`)[^\n]*\n(.*?)^```[ \t]*$", re.S)
    blocks = fence.findall(text)
    outside = fence.sub("\n", text)
    # 1) 诊断条目 — a diagnosis heading, or a bulleted list using diagnosis words.
    # A heading alone is not a diagnosis. Look for content after the label.
    has_diag_heading = bool(re.search(
        r'(?im)^[ #*_-]*(?:简短诊断|诊断|问题定位|缺陷清单|错误清单|diagnosis\b)'
        r'[：:\s*#_-]*[^\W_]', outside))
    diag_hits = sum(1 for h in DIAGNOSIS_HINTS if h in outside)
    diagnosis_ok = has_diag_heading or (_has_bullets(outside) and diag_hits >= 2)
    if not diagnosis_ok:
        problems.append("缺少诊断条目（诊断/问题清单，或带要点的诊断列表）")

    # Only a complete nonempty fenced payload is accepted by this checker.
    # Plain prose notes may be valid, but are outside this structural contract.
    # One copyable block must carry both the instruction and constraints.
    payload = blocks[0].strip() if len(blocks) == 1 else ""
    lines = [line for line in payload.splitlines() if line.strip()]
    instruction_ok = len(lines) >= 3 and len(re.findall(r"(?m)^```", text)) == 2
    if not instruction_ok:
        problems.append("需要唯一、闭合且至少含三行非空内容的指令代码块")
    if original is not None and (not original.strip() or original.replace("\r\n", "\n") not in payload):
        problems.append("原始用户指令未完整保留在可复制指令中")
        instruction_ok = False

    constr_hits = sum(1 for h in CONSTRAINT_HINTS if h in payload)
    english = (r"\b(?:keep|preserve|retain)\b", r"\b(?:must|shall)\b",
               r"\b(?:do not|don't|never|avoid)\b", r"\bonly\b",
               r"\b(?:unchanged|without)\b")
    constr_hits += sum(bool(re.search(pattern, payload, re.I)) for pattern in english)
    constraint_ok = constr_hits >= 2
    if not constraint_ok:
        problems.append("可复制指令内部缺少约束；关键词检查不证明约束正确")

    return {"scope": "structure_only", "semantic_check": "not_run",
            "diagnosis": diagnosis_ok,
            "instruction": instruction_ok,
            "constraint": constraint_ok,
            "problems": problems}


def validate_skill_frontmatter():
    if not os.path.exists(SKILL_MD):
        return ["SKILL.md 不存在"]
    with open(SKILL_MD, encoding="utf-8") as f:
        content = f.read()
    m = re.match(r'^---\s*\n(.*?)\n---\s*\n', content, re.S)
    if not m:
        return ["SKILL.md 缺少 YAML frontmatter"]
    fm = m.group(1)
    problems = []
    for key in ("name", "version", "description"):
        if not re.search(rf'^\s*{key}\s*:', fm, re.M):
            problems.append(f"frontmatter 缺少必填字段：{key}")
    version = re.search(r'^\s*version:\s*"?([0-9]+\.[0-9]+\.[0-9]+)"?\s*$', fm, re.M)
    if not version:
        problems.append("SKILL.md version must be a semantic release version")
        return problems
    expected = version[1]
    for name in ("SKILL.md", "SKILL.en.md"):
        path = Path(ROOT, name)
        if not path.is_file():
            problems.append(f"{name}: file missing")
            continue
        data = path.read_text(encoding="utf-8")
        fields = data.split("\n---\n", 1)[0]
        if not data.startswith("---\n") or "\n---\n" not in data:
            problems.append(f"{name}: invalid frontmatter delimiters")
        if re.findall(r"^name: (.+)$", fields, re.M) != ["second-take"]:
            problems.append(f"{name}: expected a single second-take name")
        descriptions = re.findall(r"^description: (.+)$", fields, re.M)
        if len(descriptions) != 1 or not descriptions[0].strip("\"' "):
            problems.append(f"{name}: missing or duplicate description")
        if re.findall(r'^  version: "([^"]+)"$', fields, re.M) != [expected]:
            problems.append(f"{name}: metadata.version must match {expected}")
    for relative in ['.claude-plugin/marketplace.json', '.codex-plugin/plugin.json',
                     '.cursor-plugin/plugin.json', '.antigravity-plugin/plugin.json']:
        try:
            with open(os.path.join(ROOT, relative), encoding='utf-8') as f:
                data = json.load(f)
            if relative.startswith('.claude-plugin/'):
                versions = [data['metadata']['version'],
                            next(p['version'] for p in data['plugins'] if p['name'] == 'second-take')]
            else:
                versions = [data['version']]
            if any(v != expected for v in versions):
                problems.append(f"{relative}: version must match SKILL.md ({expected})")
        except (OSError, ValueError, KeyError, TypeError, StopIteration) as exc:
            problems.append(f"{relative}: invalid version metadata ({exc})")
    return problems


def check_readme_links():
    root = Path(ROOT).resolve()
    problems = []
    for name in ("README.md", "README_EN.md", "SKILL.md", "SKILL.en.md"):
        doc = root / name
        if not doc.is_file():
            problems.append(f"{name} 不存在")
            continue
        for match in re.finditer(r'\[[^\]]*\]\(([^)]+)\)', doc.read_text(encoding="utf-8")):
            target = match.group(1).strip()
            if target.startswith(("http://", "https://", "#", "mailto:")):
                continue
            path = (root / unquote(target.split("#")[0])).resolve()
            if root not in path.parents or not path.exists():
                problems.append(f"{name} 内链失效：{target}")
    return problems


def run_self_tests():
    problems = []
    samples = sorted(glob.glob(os.path.join(SAMPLES, "*.json")))
    if not samples:
        return ["tests/samples 下没有样例文件"]
    for sp in samples:
        with open(sp, encoding="utf-8") as f:
            data = json.load(f)
        note = data.get("expected_retake_note", "")
        up = data.get("input", {}).get("用户指令", "")
        res = check_retake_note(note, original=up)
        if res["problems"]:
            problems.append(f"{os.path.basename(sp)} 的 expected_retake_note 未通过：{res['problems']}")
    for task, body in (
        ("仅把数量改为3", "诊断：数量错。\n```\n仅把数量改为3\n保持编号不变\n只输出JSON\n```"),
        ("Change only qty to 3.", 'Diagnosis: Wrong qty.\n```text\nChange only qty to 3.\nKeep id as the string "007".\nReturn only JSON. Do not add keys.\n```'),
    ):
        problems.extend(check_retake_note(body, original=task)["problems"])
        if not check_retake_note(body, original="MISSING")["problems"]:
            problems.append("未能拒绝缺失原指令的样例")
    return problems


def run_negative_tests():
    """A clearly invalid note MUST be rejected — guards against empty-shell passes."""
    problems = []
    cases = (
        ("空笔记", ""),
        ("闲聊无三要素", "今天天气不错，谢谢你的帮助。"),
        ("只有标题无内容", "# 重拍单\n\n"),
        ("关键词空壳", "诊断：问题。必须不要。重拍单\n```\n```"),
        ("未闭合围栏", "诊断：缺少内容。\n```\n任务：请修复正文。\n必须修改问题。\n不要扩大范围。"),
        ("约束只在诊断", "诊断：必须修改，不要扩写。\n```\n任务：写一篇有关公园的短文。\n内容：介绍园内景色与游览感受。\n输出：一段连贯的文字描述。\n```"),
    )
    split = "诊断：数量错。\n```\n仅把数量改为3\n```\n```\n任务：整理访谈并按工作场景编写员工手册。\n必须保留原文人名。\n不要加入未提及的制度。\n```"
    cases += (("跨代码块拼接", split),)
    payload = "\n```text\n必须修正数量。\n不要改编号。\n只输出 JSON。\n```"
    cases += (
        ("空诊断标题", "# 诊断" + payload),
        ("否定诊断", "无需诊断" + payload),
        ("围栏长度不符", "诊断：数量错。" + payload.replace("```text", "````text")),
    )
    for label, bad in cases:
        res = check_retake_note(bad)
        if not res["problems"]:
            problems.append(f"负例未拦截（{label}）：无效笔记竟通过校验")
    return problems


def _report(ok, label, detail):
    print(("✅" if ok else "❌") + f" {label}: " + (detail or "OK"))


def main():
    cmd = sys.argv[1] if len(sys.argv) > 1 else "all"
    if cmd not in ("skill", "links", "retake", "all"):
        print("Unknown command: " + cmd, file=sys.stderr)
        sys.exit(2)
    all_problems = []

    if cmd in ("skill", "all"):
        p = validate_skill_frontmatter()
        _report(not p, "SKILL.md frontmatter", ", ".join(p))
        all_problems += [f"SKILL frontmatter: {x}" for x in p]

    if cmd in ("links", "all"):
        p = check_readme_links()
        _report(not p, "README links", ", ".join(p))
        all_problems += [f"README link: {x}" for x in p]

    if cmd == "retake":
        if len(sys.argv) < 3:
            print("usage: validate.py retake <file>")
            sys.exit(2)
        with open(sys.argv[2], encoding="utf-8") as f:
            text = f.read()
        res = check_retake_note(text)
        print(json.dumps(res, ensure_ascii=False, indent=2))
        sys.exit(0 if not res["problems"] else 1)

    if cmd == "all":
        p = run_self_tests()
        _report(not p, "sample self-tests", ", ".join(p))
        all_problems += [f"sample: {x}" for x in p]
        p = run_negative_tests()
        _report(not p, "negative cases rejected", ", ".join(p))
        all_problems += [f"negative: {x}" for x in p]

    if all_problems:
        print("\n❌ 校验未通过：")
        for x in all_problems:
            print("  - " + x)
        sys.exit(1)
    print("\n✅ 全部校验通过")
    sys.exit(0)


if __name__ == "__main__":
    main()
