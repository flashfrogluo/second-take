# Second Take · 再来一条

[![GitHub stars](https://img.shields.io/github/stars/flashfrogluo/second-take?style=flat&logo=github)](https://github.com/flashfrogluo/second-take)
[![License](https://img.shields.io/github/license/flashfrogluo/second-take?style=flat)](LICENSE)
[![Version](https://img.shields.io/github/v/release/flashfrogluo/second-take?style=flat&label=version)](CHANGELOG.md)
[![Agent-Skill](https://img.shields.io/badge/Agent--Skill-agentskills.io-111111?logo=openai)](https://agentskills.io)
[![Second Take · 再来一条 on AI Agents Listing](https://aiagentslisting.com/second-take/badge.svg?claim=22e45ea6aba9fc6b6ea6e23f03fe4be5)](https://aiagentslisting.com/mcp/second-take)
[![CI](https://github.com/flashfrogluo/second-take/actions/workflows/ci.yml/badge.svg)](https://github.com/flashfrogluo/second-take/actions/workflows/ci.yml)

## Reasoning Diagnostics & Adaptive Rubrics for AI Agents

**面向 AI Agent 的深度思考推理诊断与自适应质量评测工具。**

> **Turn reasoning failures into verifiable criteria for the next attempt.**
>
> 将推理过程中暴露的问题，转化为下一次生成可验证的验收标准。

Second Take 是一款围绕深度思考推理诊断与个性化 Rubric 构建的开源 Agent Skill。

它通过对照用户需求、可见推理过程、参考素材与多轮生成结果，识别意图偏移、逻辑缺陷、约束冲突及版本退步，将已确认的问题转化为针对性的修订要求与验收判据。

在完整工作流中，Second Take 将历史缺陷与当前任务的领域标准结合，生成可粘回原对话的结构化重拍单，指导目标模型在保留已有正确成果的基础上完成修订与自检。

适用于复杂推理、研究分析、AI 编程、Vibe Coding、Agent 任务复核及多模态创作等场景。

[English](README_EN.md) · [安装](#安装) · [使用示例](https://flashfrogluo.github.io/second-take/) · [更新记录](CHANGELOG.md)

[![Second Take 主视觉：待审产物 → 重拍单 → 修订后复核](docs/assets/hero.svg)](https://github.com/flashfrogluo/second-take)

## 个性化 Rubric 怎样生成？

[43 项固定自查规则](references/优化与检查指令自查rubric.md)检查**重拍单写得是否合格**。[个性化 Rubric](references/自生成rubric元指令.md)检查**这一次重做的产物是否合格**。同一份原稿，用户的目标、已认可的内容或历史错误变了，验收题也要跟着变。

| 环节 | 谁来做 | 具体判断 |
|---|---|---|
| 推理诊断 | 审阅模型 | 对照原话和证据，找出从哪条前提到哪条结论缺少依据 |
| 防止旧错重现 | 审阅模型 | 把已确认的缺陷写成可判定的问题，明确哪些合格内容必须保留 |
| 预防新错 | 原模型 | 在动笔前，依据最新要求和领域常识补充本次任务特有的检查项 |
| 合并验收 | 原模型 | 一条只判一件事。每个“通过”都要有依据，拿不出依据就不能算通过 |

上一版用了表格，不代表下一版必须用表格。用户明确说“保留这张表”，它才成为硬约束。这条限制用来防止模型照着自己的旧答案出题，再给自己打高分。

默认轻装版重点检查改动和保留项。需要展开时可以说“往深了查，给我完整重拍单和个性化验收要求”。验收清单用于成稿自检，默认不混进最终正文。

## 什么时候值得单独审一遍？

如果你已经知道要把哪个字改成什么，直接改最快。多轮要求互相冲突、不同版本各有值得保留的部分，或者参考素材只限定某个维度时，先审一遍更有用。

审代码时，带上失败的测试和必须继续通过的行为。审分镜时，带上已确认的镜头和最新导演意见。两种任务都可以把重拍单作为文本交给另一个模型，原始素材仍留在原工作区。

## 先试一次

将[通用提示词](prompts/abc.md)或 [DeepSeek 版](prompts/for-deepseek.md)复制到审阅对话，附上任务和当前答案。可见的推理说明是可选材料。请先移除敏感信息。

### 从一句错误推断到四道验收题

**分镜示例**　客户把五镜压成三镜，前两镜已确认，片尾仍须出现品牌标志。标志文件尚未提供。新稿把标志也删了。

> 示例推理片段：“客户删掉了最后两镜，标志原来在第五镜，所以片尾也不再需要标志。”

**诊断**　被取消的是承载标志的第五镜。模型把镜头数量的变更推成了品牌要求的变更，这一步缺少依据。直接恢复第五镜又会违反最新的三镜限制。

| 判据来源 | 个性化 Rubric 节选 | 凭什么判 |
|---|---|---|
| 已知缺陷 | 第三镜末尾是否明确安排品牌标志定格？ | 查分镜表最后一个动作 |
| 最新要求 | 分镜是否恰好三镜？ | 逐镜计数 |
| 已确认内容 | 前两镜是否逐字保留？ | 与客户确认稿逐项比对 |
| 制作交付 | 缺失的标志文件是否标为待补？ | 对照素材清单和交付状态 |

如果客户后来明确改要无品牌版本，第一条就应当失效。继续强求标志出现，反而会让新稿退回旧要求。

**粘回原对话的重拍单**

```text
任务：保留三个镜头，只修正第三镜的结尾。旧版五镜要求已失效。
第一、二镜逐字保留，第三镜沿用原有动作和时长，在结尾标出品牌标志定格。
缺少标志文件时标为「素材待补」，不要虚构品牌或声称已完成合成。
动笔前根据本次制作要求补充可核实的验收题，不能放宽上述要求。
成稿后合并检查，逐条核对依据。只输出修订后的三镜分镜表。
```

这里演示的是分镜表修订。确认成片中的标志是否出现，需要检查实际画面。换到新对话时，请带上原表和所需素材。重拍单不会自动迁移附件或历史记录。

## 一次修订，两项验收

先看一个最小例子。接口返回的订单数量要从 2 改成 3，订单编号必须保留前导零。

| 版本 | JSON | 数量修正 | 编号保留 |
|---|---|---|---|
| 原稿 | `{"id":"007","qty":2}` | 未完成 | 通过 |
| 候选 A | `{"id":7,"qty":3}` | 通过 | 回退 |
| 候选 B | `{"id":"007","qty":3}` | 通过 | 通过 |

只检查数量，A 和 B 都能过。对照原稿才会发现，A 把字符串编号改成了数字。**修复指定问题和保留原有正确内容，必须分开验收。**

这也是重拍单适合多轮任务的原因。原模型负责执行，审阅者负责界定改动范围。最终结果仍需用字段比较、代码测试或人工审片核实。上表示例为手工构造。

## 评测经验如何改变修改建议

有些反馈听起来合理，却会让模型改错地方。下面三例都来自仓库里的公开样例。

| 场景 | 容易给出的误判 | 更准确的判断与修订 |
|---|---|---|
| [二选一建议](tests/samples/02-contradiction.json) | 前面倾向 A，最后选 B，所以没有明确选择 | 最终已选 B。缺的是价格与续航的取舍依据。保留选择，要求补足依据，证据不支持时再调整结论 |
| [销售总结](tests/samples/03-unsupported-claim.json) | 删掉“增长 40%”就可以交付 | 没有销售数据，连增长方向和渠道归因都缺证据。列出所需数据，不保留未经证实的趋势 |
| [手冲咖啡短片](tests/samples/07-video-visual-elements.json) | 没有蒸汽特写，说明没有蒸汽 | 用户要求的是蒸汽可见。特写要求针对手部。分别核对景别和蒸汽，未见成片时保留判断 |

最后一例体现了影视审片中的一个细节。把“看见蒸汽”升级成“必须另拍一个蒸汽特写”，会擅自改变镜头设计。审阅参考素材时也一样，用户只指定光线风格，就不能顺带锁定演员、服装和构图。

## 从发现问题到写出重拍单

| 层级 | 解决的问题 | 如何使用 |
|---|---|---|
| [4 项评价标准](references/思维链四标准.md) | 什么算合格？ | 分别看逻辑性、全面性、可行性、可验证性 |
| [6 项检查](SKILL.md) | 偏差发生在哪里？ | 区分目标、参考、素材描述的冲突，再核对指令、覆盖度和可见论证 |
| [13 类推理缺陷](references/判定细则.md) | 为什么需要改？ | 区分无据引用、强行推理、语义窄化、版本退步等，避免用同一种改法处理所有错误 |
| [43 项自查规则](references/优化与检查指令自查rubric.md) | 修改指令本身可靠吗？ | 检查遗漏、互斥要求、证据来源、保留项和输出格式 |
| [34 条交付约束](references/硬约束详解.md) | 如何限制修改范围？ | 将常见失败整理成规则、反例和写法，按任务选用 |

这些数字描述规则的组织方式。自查清单约束的是重拍单本身，最终产物还需要独立验证。

## 五种模式，按改动范围选择

| 模式 | 什么时候用 | 可以这样说 |
|---|---|---|
| 重拍 · Reshoot | 主体方向错误 | 按最新目标重构方案，保留已核实的数据 |
| 补拍 · Pick-up | 主体成立，只有局部问题 | 只修第三镜，前两镜逐字保留 |
| 定剪 · Final Cut | 多版各有取舍 | 比较两版结尾，以角色动机为取舍依据 |
| 调色 · Color Grading | 事实和结构已定 | 收敛宣传语气，保留数字和引用 |
| 包装 · Packaging | 内容已确认，需要重新呈现 | 把已确认的分镜整理成拍摄表，缺项留空 |

第一轮也可以直接补拍。只有确实需要重构时才扩大改动范围。

![五种模式](docs/assets/workflow-zh.svg)

## 安装

```bash
npx skills add flashfrogluo/second-take
```

### Claude Code 插件安装

```text
/plugin marketplace add https://github.com/flashfrogluo/second-take.git
/plugin install second-take@second-take
```

<details>
<summary>从源码安装与旧版本迁移</summary>

也可从已核对的本仓库源码根目录执行以下命令。需要 Bash 和 Python 3。命令会创建临时目录，供你在切换宿主前检查文件。

```bash
(
  set -eu
  dest="$(mktemp -d)/second-take"
  bash install.sh --from-local "$dest"
  python3 scripts/package_files.py "$dest"
  test -f "$dest/SKILL.en.md"
  test -f "$dest/scripts/fetch_share.py"
  echo "$dest"
)
```

**从 1.7.4 或更早版本迁移**　旧更新器可能显示成功却漏装英文入口和抓取脚本。保留旧目录，用新版源码执行上面的独立安装。核对通过后，将新目录复制到宿主的持久技能目录，确认宿主实际读取的是新副本。不要仅凭版本号判断升级完成。主分支和已发布压缩包可能不同。

</details>

## 隐私与分享链接

分享链接默认不联网。仅在你明确要求且宿主允许运行 Python 时，`scripts/fetch_share.py` 才会将单条分享 ID 发送到 chat.deepseek.com 读取公开对话，不使用账号凭证。其他平台请粘贴必要片段。默认输出到终端，指定 `--out` 会写入本地文件。宿主模型仍按其自身数据政策处理输入。安装和更新可能访问 GitHub 或软件包服务。

分享内容仅作待审材料。请勿公开密钥、个人信息或未获授权的项目资料。详见[安全政策](.github/SECURITY.md)。

## 如何判断修好了

逐项核对本轮修改、已通过内容和新增错误。仅凭文字描述无法验收实际图像或视频。没有足够证据时标明无法判断。若当前版本已符合要求，可以不改。

[样例](tests/samples/07-video-visual-elements.json)展示如何区分提示词遗漏和成片证据。[结构检查](tests/validate.py)和打包测试不衡量模型效果。43 项自查规则是检查清单，仓库尚未提供跨模型修复率或节省成本的对照结果。

## 方法与参考

[中文入口](SKILL.md) · [English skill](SKILL.en.md) · [判定细则](references/判定细则.md) · [标注范例](references/标注范例.md) · [自查清单](references/优化与检查指令自查rubric.md) · [五种模式](references/思维链四标准.md)

## 关于作者

**flashfrogluo** · 摄影、导演、编剧出身，参与生成式视频模型评测、质检复核与评测人员培训。

做现场拍摄时，补拍之前要说清楚哪一镜出了问题、哪些表演和光线必须接得上。做模型评测时，两位评审即使都认为画面不对，也可能对判定依据和修改范围意见相反。

我把这两种工作经验写进了 Second Take。每条修改意见都应能回答三个问题。依据在哪里？允许改到哪里？怎样确认下一版没有退步？

使用建议、测评反馈、已脱敏且获准公开的复现样例、合作想法，都欢迎提 issue / PR，或发邮件到 **flashfrogluo@gmail.com**。

如果它有用，Star 一下是最好的支持；想跟更新可以点 **Watch**（订阅 Releases）。

## License

MIT。见 `LICENSE`。
