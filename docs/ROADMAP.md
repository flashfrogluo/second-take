# 路线图 · Roadmap

> 主分支计划。已发布版本以 [Releases](https://github.com/flashfrogluo/second-take/releases) 为准。

## 已完成（近期）

- [x] 四标准质检框架 + 检查项 + 34 条硬约束
- [x] 11 个 references（标注范例 / 硬约束详解 / 判定细则 / 四标准真源 / 成稿自检 / 自生成 rubric / 重拍单自查 rubric / 画面描述 / 多场景适配 / 术语表 / 经验提炼）
- [x] 三类平台适配（A 完整推理 / B 只摘要 / C 无推理即提示词）
- [x] 精简应急版提示词（`prompts/for-deepseek.md`、`prompts/abc.md`）
- [x] 五种模式：重拍 / 补拍 / 定剪 / **调色** / **包装**
- [x] 英文说明书 + `README_EN.md` + 徽章 + 主视觉 + 最短演示
- [x] 治理文件（`.github/CONTRIBUTING.md` / `.github/SECURITY.md` / `docs/ROADMAP.md`）+ 安装更新脚本 + GitHub Pages
- [x] `tests/` 样例语料：7 个样例，覆盖 A/B/C 三类平台 + 文本/图像/视频，已人工修订；自动检查结构与原始指令完整性，不保证语义质量
- [x] SECURITY.md 版本支持表已同步到当前 v1.7.x

## 进行中（P2）
- [ ] 录屏 / 短视频演示

- [x] `validate.py` 增加负例断言：空壳 / 闲聊笔记会被拦下（覆盖已知空壳负例，不保证拒绝所有无效文本）

## 设想中（长期）

- [ ] 多语言 README（ja / ko）
- [ ] 商业授权 / Sponsor 文档
- [ ] 与更多 agent 平台的深度集成示例

欢迎在 issue 里投票或提新想法。
