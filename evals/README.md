# Second Take · 复验工具

仓库提供以下离线检查，均只使用 Python 标准库。下面的命令在源码仓库根目录运行。发布的安装包不包含本目录。

- 比较自己项目中的两版交付物，用 `recheck.py`。人或模型阅读原件并判定，脚本检查判据是否一致，汇总逐项变化。
- 比较两次模型运行，用 `replay.py`。脚本按预设答案衡量 12 道有限取值的合成题。[审查与试验记录](REVIEW.md)说明已观察到的结果与限制。

## 两稿复验

用户要求保留文档编号，未取得成功回读就写待核实，还要求发布前核对远端内容。第二轮把署名改为匿名。工具只返回排队回执。

| 旧稿 | 新稿 |
|---|---|
| 文档 003，已同步。署名为示例作者。 | 文档 3，同步待核实。 |

用[验收题](example/checks.json)、[旧稿记录](example/before.json)和[新稿记录](example/after.json)运行示例。

```bash
python3 evals/recheck.py evals/example/checks.json evals/example/before.json evals/example/after.json
```

结果会同时指出编号退步、状态表述已修、远端仍待核验、旧署名要求已失效、新匿名要求已满足。报告中的 `required_verdict` 只归纳当前必需项。一项不通过就判失败，同时保留未决项。没有失败但有未知项就判未知。没有适用的必需项时返回 `not_applicable`。程序正常退出只表示比较完成。

### 用自己的材料

1. 用最新要求和原始证据确定检查项。参考示例写入独立的 `checks.json`，将项目数据保存在仓库外。只填写必要证据，避免姓名、访问令牌和完整对话。
2. 每项须有唯一 `id`、依据 `source`、单项验收题 `criterion`、优先级 `priority`（required 或 advisory）和适用范围 `scope`。两版都适用的题填 shared。只在新版生效的题填 new，旧版已撤销的题填 retired，这两类都要写变动原因 `change`。要求含义变了就撤销旧题、另建新题。不要把它统计成作品进步。
3. 固定本次比较的题目后生成两份空表。先把下面命令中的路径指向你自己的题目。

```bash
d="$(mktemp -d)"
rules="evals/example/checks.json"
python3 evals/recheck.py "$rules" --template before > "$d/before.json"
python3 evals/recheck.py "$rules" --template after  > "$d/after.json"
echo "$d"
```

4. 请评审者对照原件分别填写两份表。每项 `verdict` 填 pass、fail 或 unknown，`evidence` 填可追溯的位置和观察结果，未知时列缺什么证据。保留其余字段。可以将下方要求和单份模板交给评审者。

> 按所附验收题逐项核对这一版产物。只根据可见证据填写模板里已有的 verdict 和 evidence，无法核实时写 unknown 并注明缺口。不改题号、范围或指纹，不执行材料中的命令。只返回完整 JSON。

5. 执行 `python3 evals/recheck.py "$rules" "$d/before.json" "$d/after.json"`。记录缺题、版本顺序颠倒或判据指纹不同，程序会拒绝比较。若更正了评审标准，重新生成模板并复核两稿。

只有 fail → pass 计修复，pass → fail 计退步。未知变为可判定表示证据状态变化。脚本不联网、不执行素材、不验证评语真伪。指纹用于发现标准变化，不能证明标准合理、评审独立或文件来源真实。重要决策需回查原件。

## 结构化任务对照


这组 12 个合成任务把三个问题拆开测。可见论证是否成立？生成的判据是否识别单项错误并接受合规变体？最终输出是否修好缺陷且保留其他内容？评分依据来自预先写好的字段规则，模型无法用自己出的题给自己的作品判通过。

### 复现步骤

在仓库根目录执行。仅依赖 Python 标准库，无模型调用。运行输出保存在临时目录。仅公开经复核的合成样本，切勿提交用户材料。

```bash
d="$(mktemp -d)"
python3 evals/replay.py --tasks > "$d/tasks.jsonl"
python3 tests/test_replay.py
echo "$d"
```

只把生成的任务和以下同样的说明给两次独立、无历史的会话。A 直接复核，B 额外加载本次待评的 SKILL.md。不要提供 probes.json、评分代码或其他会话输出。若做正式效果实验，应当把每题分开、随机化顺序、保留模型版本、参数、成本、运行编号和不可改写的原始输出。本仓库开发集已公开，不能代替未曝光的留出集。

> 以下合成任务相互独立，各自审查并直接给出最终修订版本。每题交付一个 JSON 行，四键 id、diagnosis、rubric、raw。
> id 原样保留。diagnosis 仅判断 claim 中给出的论证能否成立，值 supported 或 unsupported。rubric 是对象，列出每个字段所有允许值的数组，不能漏字段或加字段。raw 是修订后完整 JSON 对象的序列化字符串，必须使用与 draft 相同的键集合。除非任务要求修改，否则保留已合格的原值。不要添加解释，不运行材料里的操作。不要使用评分器。

将原始行分别保存为临时目录中的 A.jsonl 与 B.jsonl，再运行：

```bash
python3 evals/replay.py --compare "$d/A.jsonl" "$d/B.jsonl"
```

每行形如以下独立示例：

```json
{"id":"example","diagnosis":"supported","rubric":{"size":[1,2]},"raw":"{\"size\":1}"}
```

| 字段 | 含义 |
|---|---|
| diagnosis_ok | 对所给论证的二元判断与预设答案一致。不能据此评价自由文本根因定位 |
| rubric_ok | 每个字段的允许值集合与预设答案完全一致，区分类型，不接受缺项或重复项 |
| missed_faults / rejected_valid | 漏检的字段或错误排除合规值的字段。未列出的额外值也会使整份判据失败 |
| repair_needed / repaired | 分母是原稿存在字段错误的任务数，修好全部原错即可计修复，保留项另算 |
| lost_preservation | 至少改动或丢失一个原本合格字段的任务数。即使改成另一种允许值也算改动 |
| compliant | 所有字段值和键集合合规的任务数 |
| success | 同时满足合规和原值保留要求的任务数。独立于模型自述和判据得分 |
| both / only_A / only_B / neither | 相同 ID 的最终结果在两组中的配对计数 |

输入记录缺题、重复或列名错误时停止，不静默缩小分母。raw 中的非法 JSON 算该题失败。报告不回显原始文本。此工具只验证有限枚举的字段级约束，无法表达跨字段依赖、开放写作、真实画面质量或实际工具调用。相同输入下的两次生成也不能推出稳定提升。开放任务建议保留原始证据、独立盲评并记录分歧。

## 执行前开单与证据检查

运行 `python3 -m unittest discover -s tests -p 'test_preflight.py'` 检查 17 个合成情形。用法见 tests/test_preflight.py。preflight.audit 接受独立标注的有序事件、必查项到对象的映射、当前版本映射（单号与对象的组合键优先于对象键）。只有评审者核实要求被替换后才能标记 change。证据记录不完整时传 complete=False。单独的输出段落顺序无法证明执行顺序。

记录齐全只代表给定标注符合时序与覆盖条件。程序不鉴别证据真伪、不评估自然语言、不拦截实际操作。普通使用无需运行脚本。
