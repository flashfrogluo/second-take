# Second Take · 再来一条

[![GitHub stars](https://img.shields.io/github/stars/flashfrogluo/second-take?style=flat&logo=github)](https://github.com/flashfrogluo/second-take)
[![License](https://img.shields.io/github/license/flashfrogluo/second-take?style=flat)](LICENSE)
[![Version](https://img.shields.io/github/v/release/flashfrogluo/second-take?style=flat&label=version)](CHANGELOG.md)
[![Agent-Skill](https://img.shields.io/badge/Agent--Skill-agentskills.io-111111?logo=openai)](https://agentskills.io)
[![Second Take · 再来一条 on AI Agents Listing](https://aiagentslisting.com/second-take/badge.svg?claim=22e45ea6aba9fc6b6ea6e23f03fe4be5)](https://aiagentslisting.com/mcp/second-take)
[![CI](https://github.com/flashfrogluo/second-take/actions/workflows/ci.yml/badge.svg)](https://github.com/flashfrogluo/second-take/actions/workflows/ci.yml)

按最新有效要求检查现有答案、代码或生成提示词。指出可以核实的偏差，写一份粘回原对话的**重拍单**，告诉原 AI 哪些内容要改、哪些要保留、改完怎样验收。

[English](README_EN.md) · [使用示例](https://flashfrogluo.github.io/second-take/) · [更新记录](CHANGELOG.md)

[![Second Take 主视觉：待改善的 AI 成果 → 重拍单 → 更好的 AI 产出](docs/assets/hero.svg)](https://github.com/flashfrogluo/second-take)

## 先试一次

将[通用提示词](prompts/abc.md)或 [DeepSeek 版](prompts/for-deepseek.md)复制到审阅对话，附上任务和当前答案。可见的推理说明是可选材料。请先移除敏感信息。

**示例**　第一版要求五个镜头，后来改为三个。现在镜头数正确，但第三镜丢了品牌标志。第一、二镜已确认，标志文件尚未提供。

**粘回原对话的重拍单**

```text
任务：保留三个镜头，只修正第三镜的结尾。旧版五镜要求已失效。
第一、二镜逐字保留，第三镜沿用原有动作和时长，在结尾标出品牌标志定格。
缺少标志文件时标为「素材待补」，不要虚构品牌或声称已完成合成。
只输出修订后的三镜分镜表。交付前核对镜头数、前两镜原文及第三镜末尾。
```

这里演示的是分镜表修订。确认成片中的标志是否出现，需要检查实际画面。换到新对话时，请带上原表和所需素材。重拍单不会自动迁移附件或历史记录。

## 安装

```bash
npx skills add flashfrogluo/second-take
```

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

## 隐私与分享链接

分享链接默认不联网。仅在你明确要求且宿主允许运行 Python 时，`scripts/fetch_share.py` 才会将单条分享 ID 发送到 chat.deepseek.com 读取公开对话，不使用账号凭证。其他平台请粘贴必要片段。默认输出到终端，指定 `--out` 会写入本地文件。宿主模型仍按其自身数据政策处理输入。安装和更新可能访问 GitHub 或软件包服务。

分享内容仅作待审材料。请勿公开密钥、个人信息或未获授权的项目资料。详见[安全政策](.github/SECURITY.md)。

## 如何判断修好了

逐项核对本轮修改、已通过内容和新增错误。仅凭文字描述无法验收实际图像或视频。没有足够证据时标明无法判断。若当前版本已符合要求，可以不改。

[样例](tests/samples/07-video-visual-elements.json)展示如何区分提示词遗漏和成片证据。[结构检查](tests/validate.py)和打包测试不衡量模型效果。43 项自查规则是检查清单，仓库尚未提供跨模型修复率或节省成本的对照结果。

## 方法与参考

[中文入口](SKILL.md) · [English skill](SKILL.en.md) · [判定细则](references/判定细则.md) · [标注范例](references/标注范例.md) · [自查清单](references/优化与检查指令自查rubric.md) · [五种模式](references/思维链四标准.md)

重拍处理主要结构，补拍修局部，定剪做取舍，调色调整表达，包装整理交付格式。默认尽量保留已确认内容。

![五种模式](docs/assets/workflow-zh.svg)

### Claude Code 插件安装

```text
/plugin marketplace add https://github.com/flashfrogluo/second-take.git
/plugin install second-take@second-take
```

## 关于作者

**flashfrogluo** —— 电影创作出身（摄影 / 导演 / 编剧），现转向 AI 创作、测评与开发。

做这个 skill 的动机来自两个身份交叉：做影像时对「为什么这一镜不对」特别敏感；日常用 AI 时又反复遇到同一个痛点——模型的「深度思考」质量不稳定，逻辑跳步、漏掉明确要求过的维度。

使用建议、测评反馈、已脱敏且获准公开的复现样例、合作想法，都欢迎提 issue / PR，或发邮件到 **flashfrogluo@gmail.com**。

如果它有用，Star 一下是最好的支持；想跟更新可以点 **Watch**（订阅 Releases）。

## License

MIT。见 `LICENSE`。
