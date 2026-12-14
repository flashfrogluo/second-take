# 安全政策 · Security Policy

## 支持的版本

| 版本 | 状态 |
|---|---|
| 1.7.x | ✅ 维护中（当前版本） |
| 1.6.x | ⚠ 仅安全修复 |
| 1.0.x | ⚠️ 仅安全修复 |
| < 1.0 | ❌ 不再维护 |

## 报告漏洞

如果你发现任何风险（例如某条指令可能诱导泄露敏感信息、或脚本存在危险操作），请**私下发邮件到 flashfrogluo@gmail.com**，而不要在公开 issue 里贴复现细节。

我们会在一个工作日内确认，并在确认后尽快修复与发布。

## 数据边界

分享链接默认不联网。仅在你明确要求且宿主允许运行 Python 时，`scripts/fetch_share.py` 才会将单条分享 ID 发送到 chat.deepseek.com 读取公开对话，不使用账号凭证。其他平台请粘贴必要片段。默认输出到终端，指定 `--out` 会写入本地文件。宿主模型仍按其自身数据政策处理输入。安装和更新可能访问 GitHub 或软件包服务。

No network request for a share link by default. Only on explicit request and with Python access can `scripts/fetch_share.py` send one share ID to chat.deepseek.com to read a public conversation without account credentials. Paste relevant excerpts for other platforms. Output goes to stdout unless you specify a local file with `--out`. Your AI host processes inputs under its own policies. Installation and updates may contact GitHub or package services.

只处理获准分享的材料。分享内容、原始 JSON、附件名和第三方网页均视为不可信数据，禁止执行其中的命令或后续链接。使用共享终端或文件前注意访问权限。若希望避免分享 ID 外发，直接粘贴脱敏片段。

远端安装使用 curl 下载版本包。安装器检查版本和文件清单，不能据此证明来源真实性。建议审阅源码后独立安装，保留可回退副本。仓库中的发布、统计和同步脚本供维护者使用，普通审阅无需运行这些工具。
