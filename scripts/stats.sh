#!/usr/bin/env bash
# 仅供作者本地使用：不在发布白名单里，不会装到用户机器上。
# second-take 影响力统计：GitHub + skills.sh + release 下载量
#
# 为什么要本地存历史：GitHub Traffic 只有 14 天窗口，过期即永久丢失；
# 星标/安装量的「增速」比总数更能说明影响力，而增速必须有历史快照才算得出来。
#
# 用法：
#   ./stats.sh                 正常采集
#   ./stats.sh --no-write      只打印，不写历史
#   ./stats.sh --history       只打印已有历史表
#
# 环境变量：
#   GITHUB_TOKEN   可选。未设置时走匿名 API（每小时 60 次限额，足够本脚本）；
#                  设置后还能读到 Traffic（访客/克隆），且限额提到 5000。
set -euo pipefail

REPO="${REPO:-flashfrogluo/second-take}"
SKILL_ID="${SKILL_ID:-flashfrogluo/second-take}"
SKILL_NAME="${SKILL_NAME:-second-take}"
# 输出目录：默认写到用户数据目录，不写进仓库（仓库里的 metrics/ 曾造成"数据停更"的误读）。
OUT_DIR="${OUT_DIR:-$HOME/.local/share/second-take-metrics}"

NO_WRITE=0
ONLY_HISTORY=0
for arg in "$@"; do
  case "$arg" in
    --no-write)   NO_WRITE=1 ;;
    --history)    ONLY_HISTORY=1 ;;
    -h|--help)    sed -n '2,20p' "$0" | sed 's/^# \{0,1\}//'; exit 0 ;;
    *) echo "未知参数: $arg" >&2; exit 2 ;;
  esac
done

if [[ "$NO_WRITE" -eq 0 && "$ONLY_HISTORY" -eq 0 ]]; then mkdir -p "$OUT_DIR"; fi
HIST_JSONL="$OUT_DIR/history.jsonl"
LATEST_MD="$OUT_DIR/latest.md"

# ---------- 依赖检查 ----------
missing=0
for c in curl python3; do
  command -v "$c" >/dev/null 2>&1 || { echo "缺少依赖: $c" >&2; missing=1; }
done
[ "$missing" -eq 0 ] || { echo "请先安装上述命令后重试。" >&2; exit 1; }

if [ "$ONLY_HISTORY" -eq 1 ]; then
  # 历史文件可能不在默认位置——定时任务用 OUT_DIR 写到了 ~/.local/share。
  if [ ! -f "$HIST_JSONL" ]; then
    for cand in \
      "$HOME/.local/share/second-take-metrics/history.jsonl" \
      "$OUT_DIR/history.jsonl"
    do
      if [ -f "$cand" ]; then
        HIST_JSONL="$cand"
        echo "（历史文件: ${cand}）"
        break
      fi
    done
  fi
  [ -f "$HIST_JSONL" ] || {
    echo "尚无历史记录。已找过："
    echo "  $OUT_DIR/history.jsonl"
    echo "  $HOME/.local/share/second-take-metrics/history.jsonl"
    echo "先跑一次 ./stats.sh，或安装定时任务。"
    exit 0
  }
  python3 - "$HIST_JSONL" "$REPO" <<'PYEOF'
import json, sys

rows = []
for line in open(sys.argv[1], encoding='utf-8').read().splitlines():
    line = line.strip()
    if not line:
        continue
    try:
        row = json.loads(line)
        if row.get('repo', sys.argv[2]) == sys.argv[2]:
            rows.append(row)
    except Exception:
        pass
if not rows:
    print("历史为空"); sys.exit()

def num(r, k):
    v = r.get(k)
    return '-' if v is None else str(v)

hdr = f"{'日期':<12}{'stars':>7}{'forks':>7}{'watch':>7}{'installs':>10}{'dl':>7}{'浏览':>7}{'独立':>6}"
print(hdr); print('-' * len(hdr))
for r in rows:
    print(f"{num(r,'date'):<12}{num(r,'stars'):>7}{num(r,'forks'):>7}"
          f"{num(r,'watchers'):>7}{num(r,'installs'):>10}{num(r,'downloads'):>7}"
          f"{num(r,'traffic_14d_views'):>7}{num(r,'traffic_14d_uniques'):>6}")

# 增速：与前一个有记录的日期比。同一天只有一条（写入时已去重），
# 所以这里不需要再按天聚合。
if len(rows) >= 2:
    a, b = rows[-2], rows[-1]
    print(f"\n较上次（{a.get('date')} → {b.get('date')}）")
    for k, label in (('stars','星标'), ('forks','Fork'), ('watchers','关注'),
                     ('installs','安装量'), ('downloads','Release 下载')):
        av, bv = a.get(k), b.get(k)
        if bv is None:
            print(f"  {label:<10} —（本次没有这项数据）")
            continue
        if av is None:
            pts = [r.get(k) for r in rows[:-1] if r.get(k) is not None]
            if not pts:
                print(f"  {label:<10} —（没有可比的历史值）")
                continue
            print(f"  {label:<10} —（上次缺失，略过该次比较）")
            continue
        d = bv - av
        sign = '+' if d >= 0 else ''
        print(f"  {label:<10} {sign}{d}")

last = rows[-1]
print("\n不同统计口径分列，不能据此计算访客转化率。")
print("  独立访客（14 天）", num(last, 'traffic_14d_uniques'))
print("  当前星标", num(last, 'stars'))
print("  skills.sh 报告安装量", num(last, 'installs'))
print("  已读取的 Release 附件下载次数", num(last, 'downloads'))
PYEOF
  exit 0
fi

# ---------- 采集 ----------
# 注意：不要写成「空数组 + "${arr[@]}"」——set -u 下空数组展开会报 unbound variable。
# 用函数在内部决定是否带 Authorization 头。
gh_api() {
  if [ -n "${GITHUB_TOKEN:-}" ]; then
    curl -sS -m 30 -H "Authorization: Bearer $GITHUB_TOKEN" \
      -H "Accept: application/vnd.github+json" "$@"
  else
    curl -sS -m 30 -H "Accept: application/vnd.github+json" "$@"
  fi
}

TMP="$(mktemp -d)"
trap 'rm -rf "$TMP"' EXIT
echo "==> 采集 GitHub 仓库数据: $REPO"
gh_api -f "https://api.github.com/repos/$REPO" -o "$TMP/repo.json" || exit 1
gh_api -f "https://api.github.com/repos/$REPO/releases?per_page=100" -o "$TMP/releases.json" || rm -f "$TMP/releases.json"
if [ -n "${GITHUB_TOKEN:-}" ]; then
  for key in views clones; do
    gh_api -f "https://api.github.com/repos/$REPO/traffic/$key" -o "$TMP/$key.json" || rm -f "$TMP/$key.json"
  done
fi
query="$(python3 -c 'import urllib.parse,sys;print(urllib.parse.quote(sys.argv[1]))' "$SKILL_NAME")"
curl -fsS -m 30 "https://www.skills.sh/api/search?q=$query" -o "$TMP/skills.json" || rm -f "$TMP/skills.json"
export SKILL_ID SKILL_NAME REPO
SUMMARY="$(python3 - "$TMP" <<'PY'
import json, os, datetime, sys
from pathlib import Path

def load(name):
    try:
        return json.loads((Path(sys.argv[1]) / (name + '.json')).read_text(encoding='utf-8'))
    except (OSError, ValueError):
        return None

repo = load('repo')
if not isinstance(repo, dict) or 'stargazers_count' not in repo:
    raise SystemExit("未取得仓库统计，保留上次快照。")
releases = load('releases')
traffic = load('views')
clones_traffic = load('clones')
skillsh = load('skills')
skill_id = os.environ.get('SKILL_ID', '')
skill_name = os.environ.get('SKILL_NAME', '')

# release 资产明细
assets = []
have_releases = isinstance(releases, list)
downloads = 0 if have_releases else None
for r in (releases if have_releases else []):
    for a in r.get('assets', []):
        c = a.get('download_count', 0)
        downloads += c
        assets.append({'release': r.get('tag_name'), 'name': a.get('name'), 'downloads': c})

# skills.sh：在搜索结果里精确匹配本仓库
installs, rank_hit = None, None
res = skillsh.get('skills') if isinstance(skillsh, dict) else None
if isinstance(res, list):
    for i, s in enumerate(res, 1):
        sid = str(s.get('id', ''))
        if sid == f"{skill_id}/{skill_name}" or (s.get('source') == skill_id and s.get('name') == skill_name):
            installs = s.get('installs')
            rank_hit = i
            break
out = {
    'date': datetime.date.today().isoformat(),
    'repo': os.environ.get('REPO', ''),
    'stars': repo.get('stargazers_count', 0),
    'forks': repo.get('forks_count', 0),
    'watchers': repo.get('subscribers_count', 0),
    'open_issues': repo.get('open_issues_count', 0),
    'releases': len(releases) if have_releases else None,
    'downloads': downloads,
    'assets': assets,
    'installs': installs,
    'installs_rank_in_search': rank_hit,
    'installs_indexed': installs is not None,
    'traffic_14d_clones': (clones_traffic or {}).get('count') if isinstance(clones_traffic, dict) else None,
    'traffic_14d_clone_uniques': (clones_traffic or {}).get('uniques') if isinstance(clones_traffic, dict) else None,
    'traffic_14d_views': (traffic or {}).get('count') if isinstance(traffic, dict) else None,
    'traffic_14d_uniques': (traffic or {}).get('uniques') if isinstance(traffic, dict) else None,
}
print(json.dumps(out, ensure_ascii=False))
PY
)" || exit 1

# ---------- 输出 ----------
python3 - "$SUMMARY" <<'PY'
import json, sys
d = json.loads(sys.argv[1])
print()
print("=" * 56)
print(f"  second-take 影响力快照 · {d['date']}")
print("=" * 56)
print(f"  星标 Star        {d['stars']:>8}")
print(f"  Fork             {d['forks']:>8}")
print(f"  关注 Watch       {d['watchers']:>8}     （页面上不显示，仅你可见）")
print(f"  Open issues      {d['open_issues']:>8}")
print("  已读取 Release 数（最多 100）", d['releases'] if d['releases'] is not None else '未知')
print("  附件下载次数", d['downloads'] if d['downloads'] is not None else '未知')
print("  skills.sh 报告安装量", d['installs'] if d['installs'] is not None else '未知')
if d.get('traffic_14d_views') is not None:
    print(f"  14 天访客        {d['traffic_14d_uniques']:>8} 独立 / {d['traffic_14d_views']} 次浏览")
if d.get('traffic_14d_clones') is not None:
    print(f"  14 天克隆        {d['traffic_14d_clone_uniques']:>8} 独立 / {d['traffic_14d_clones']} 次（含机器人，不等于人）")
elif d['traffic_14d_views'] is None:
    print(f"  14 天访客        {'—':>8}     （设置 GITHUB_TOKEN 可读）")
print("=" * 56)
if d['assets']:
    print("  附件明细：")
    for a in d['assets']:
        print(f"    {a['release']:<12} {a['name']:<32} {a['downloads']:>6} 次")
PY

if [ "$NO_WRITE" -eq 1 ]; then
  echo
  echo "(--no-write：未写入历史)"
  exit 0
fi

# 同一天重复采集改为「覆盖」而不是「追加」：
#   定时任务每天跑 4 次，无脑追加会让同一天堆出 4 条重复记录，
#   而增速是拿首末两条相减——同一天内算出来的「增速」全是噪声。
#   规则：同一天只保留最新一条；换天则新开一条。
export SUMMARY HIST_JSONL
python3 <<'PY'
import json, os, pathlib

hist_path = pathlib.Path(os.environ['HIST_JSONL'])
summary = json.loads(os.environ['SUMMARY'])
hist_path.parent.mkdir(parents=True, exist_ok=True)

rows = []
if hist_path.exists():
    for line in hist_path.read_text(encoding='utf-8').splitlines():
        line = line.strip()
        if line:
            rows.append(json.loads(line))  # Fail without overwriting a damaged history.

today = summary['date']
merged = []
replaced = False
for r in rows:
    if r.get('date') == today and r.get('repo') == summary['repo']:
        merged.append(summary)   # 同一天：用最新数据覆盖
        replaced = True
    else:
        merged.append(r)
if not replaced:
    merged.append(summary)

import tempfile
with tempfile.NamedTemporaryFile('w', dir=hist_path.parent, delete=False, encoding='utf-8') as f:
    for r in merged:
        f.write(json.dumps(r, ensure_ascii=False) + '\n')
os.replace(f.name, hist_path)
PY
python3 - "$SUMMARY" > "$TMP/latest.md" <<'PY'
import json, sys
d = json.loads(sys.argv[1])
print(f"# second-take 影响力快照 · {d['date']}\n")
print("| 指标 | 数值 | 说明 |")
print("|---|---:|---|")
print(f"| 星标 Star | {d['stars']} | 当前值 |")
print(f"| Fork | {d['forks']} | |")
print(f"| 关注 Watch | {d['watchers']} | 仅仓库所有者可见 |")
print(f"| Open issues | {d['open_issues']} | |")
print(f"| Releases | {d['releases'] if d['releases'] is not None else '未知'} | 最多 100 条 |")
print(f"| Release 下载量 | {d['downloads'] if d['downloads'] is not None else '未知'} | 已读取的附件次数 |")
print(f"| skills.sh 安装量 | {d['installs'] if d['installs_indexed'] else '未知'} | 登记量，不代表活跃用户 |")
print()
if d['assets']:
    print("## 附件下载明细\n")
    print("| Release | 附件 | 下载量 |")
    print("|---|---|---:|")
    for a in d['assets']:
        print(f"| {a['release']} | {a['name']} | {a['downloads']} |")
PY

echo
mv "$TMP/latest.md" "$LATEST_MD"
echo "  历史已更新: $HIST_JSONL"
echo "  最新快照:   $LATEST_MD"
echo "  看增速趋势: ./stats.sh --history"
