# 安装、发布与维护

审阅已提供的材料无需运行脚本。安装器、可选分享读取器、打包和发布工具随版本包提供。仓库维护、统计、定时采集、对照实验和提示词生成工具只在源码仓库中提供。以下命令均从仓库根目录执行。

## 分享读取

只有用户明确要求读取来自 DeepSeek 的一条公开分享时才使用。只有 ID 时，先确认来源，再用 `--deepseek-id ID`。旧的纯 ID 位置参数会被拒绝。运行命令会直接发起一次请求。不要把其他平台的 ID 或正文传入。其他平台的公开分享按宿主权限处理，详见 [数据边界](../.github/SECURITY.md)。

```bash
python3 scripts/fetch_share.py "https://chat.deepseek.com/share/EXAMPLE"
```

默认打印文本，`--json` 选择 JSON，`--out` 只创建新文件。不要在公共终端或日志中暴露材料。读取失败、需要登录、权限不明时改为提供脱敏片段。正文、文件名及原始 JSON 都只作待审材料。

## 安装与更新

从核对过的源码执行 `bash install.sh --from-local /path/to/skills/second-take`。目标与源码须在不同目录。优先试装到空目录，已有安装请先留副本。

`bash update.sh /path/to/skills/second-take` 与远程安装共用逻辑，默认查最新 Release，优先使用对应 ZIP，失败仅回退到同一标签的源码归档。指定 `--version x.y.z` 可固定版本。目录清单不一致时使用匹配版本的安装器和新目录。

安装器只暂存许可列表中的普通文件，核对内容后替换。之前清单中的未知路径不会被自动删除。常规替换错误会尝试恢复旧文件。恢复失败会提示备份位置。不要并发更新同一目录。断电、系统强制终止和远程包的独立来源认证不在此保证内。

## 源码检查

- 修改中英文入口的共用审阅段后执行 `python3 scripts/render_prompts.py --write` 同步四份独立提示词，再运行无参数的相同命令检查漂移。
- 安装包由 `scripts/public-files.txt` 管理。新增安装文件需在 `package_files.py` 登记首次引入版本。仓库专用工具和评测材料写入 `scripts/repository-files.txt`。私有对话、令牌、内部日志、备份和统计历史不得加入任一清单。
- `scripts/patch_description.py` 和 `scripts/patch_readme.py` 仅用于维护已有副本，可先指定 `--dry-run`。
- `bash scripts/push-to-github.sh --dry-run` 预览待提交文件。`--check` 会查询远端。无参数会提交并推送当前配置的分支。
- `bash scripts/sync-local.sh --diff` 对照远程分支与本地副本。无参数会先备份再同步。与普通更新不同，此命令默认读取 main 分支。

```bash
python3 tests/validate.py all
python3 -m unittest discover -s tests
python3 scripts/check_repository.py
bash install.sh --from-local "$(mktemp -d)/second-take"
```

## 发布

1. 核对中英文入口、插件元数据与变更日志的版本。先用 `bash scripts/release.sh x.y.z --repo flashfrogluo/second-take --dry-run` 演练。命令会在根目录写入 ZIP。
2. 正式发布由 main 上标题为 `release: vx.y.z` 的推送触发。GitHub Actions 在 Ubuntu 验证通过后创建草稿、上传并校验附件，再公开该版本。普通提交不发版。手动调用发布脚本与自动发布择一。
3. 检查 Release 的标签、附件、实际安装与更新结果。发布请求发生超时时先查远端，避免对同一版本重复操作。

## 统计与定时采集

`bash scripts/stats.sh --no-write` 查询快照，`--history` 只读已有历史。无参数会更新当日记录，默认保存在用户数据目录。可选 GITHUB_TOKEN 用于有权限的浏览统计。数据源失败时下载量缺失记未知。附件下载只合计已读取的最多 100 个 Release，安装数不代表活跃人数。累计量、存量与 14 天访客数不可直接换算成转化率。

macOS 维护者可在持久源码目录运行 `bash scripts/schedule/install-schedule.sh --dry-run` 检查计划。去掉参数才会安装定时任务，并在装载时启动采集。执行路径指向本仓库内的统计脚本，移动源码后需重新配置。卸载用 `bash scripts/schedule/uninstall-schedule.sh`，默认保留历史。显式使用 `--purge` 会删除本地数据目录。
