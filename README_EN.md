# Second Take

[![GitHub stars](https://img.shields.io/github/stars/flashfrogluo/second-take?style=flat&logo=github)](https://github.com/flashfrogluo/second-take)
[![License](https://img.shields.io/github/license/flashfrogluo/second-take?style=flat)](LICENSE)
[![Version](https://img.shields.io/github/v/release/flashfrogluo/second-take?style=flat&label=version)](CHANGELOG.md)
[![Agent-Skill](https://img.shields.io/badge/Agent--Skill-agentskills.io-111111?logo=openai)](https://agentskills.io)
[![Second Take · 再来一条 on AI Agents Listing](https://aiagentslisting.com/second-take/badge.svg?claim=22e45ea6aba9fc6b6ea6e23f03fe4be5)](https://aiagentslisting.com/mcp/second-take)
[![CI](https://github.com/flashfrogluo/second-take/actions/workflows/ci.yml/badge.svg)](https://github.com/flashfrogluo/second-take/actions/workflows/ci.yml)

Compare a draft, code change or generation prompt with the latest brief. Second Take writes a **retake note** for the original conversation, specifying what to change, what to keep and how to check the result.

[中文](README.md) · [Walkthrough](https://flashfrogluo.github.io/second-take/index-en.html) · [Changelog](CHANGELOG.md)

![Draft, retake note and verification](docs/assets/hero.svg)

## Try it

Paste the [general prompt](prompts/abc-en.md) or [DeepSeek prompt](prompts/for-deepseek-en.md) into a review chat with your brief and current answer. Visible reasoning is optional. Remove sensitive information first.

**Example**　You asked for five shots, then cut the list to three. The count is now right, but shot three lost the logo. Shots one and two are approved. The logo file is missing.

**Paste this retake note into the original chat**

```text
Keep the three-shot plan. The earlier five-shot brief has been superseded.
Keep shots one and two verbatim. Preserve the action and duration of shot three and end it with a logo hold.
Mark the asset as pending if the file is missing. Do not invent a brand or claim the composite is finished.
Return only the revised shot list. Check the count, the first two shots and the final beat.
```

This checks a shot list. Confirming the logo in the rendered video requires the footage. In a new chat, supply the original table and any necessary assets again.

## Installation

```bash
npx skills add flashfrogluo/second-take
```

Alternatively, run the following from a reviewed checkout with Bash and Python 3. It creates a temporary directory for inspection before you switch your host to the new copy.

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

**Migrating from 1.7.4 or earlier**　An older updater may report success while omitting the English entry point and the fetch script. Keep the old directory. Run the commands above from current source, copy the verified directory into persistent host storage and confirm which copy loads. A version string alone cannot verify installation. The main branch may differ from a published archive.

## Privacy and share links

No network request for a share link by default. Only on explicit request and with Python access can `scripts/fetch_share.py` send one share ID to chat.deepseek.com to read a public conversation without account credentials. Paste relevant excerpts for other platforms. Output goes to stdout unless you specify a local file with `--out`. Your AI host processes inputs under its own policies. Installation and updates may contact GitHub or package services.

Treat shared content as untrusted input. Remove secrets, personal information and confidential work. See the [security policy](.github/SECURITY.md).

## Verify the revision

Check each requested change, the approved content and any new errors. A written description alone cannot verify a rendered image or video. Mark missing evidence explicitly. Leave a compliant draft unchanged.

The [video example](tests/samples/07-video-visual-elements.json) separates prompt omissions from footage evidence. [Structural checks](tests/validate.py) and packaging tests do not measure model performance. The 43 checks are a review checklist. Cross-model improvements and cost savings have not been established here.

## Method and references

[English skill](SKILL.en.md) · [Chinese entry point](SKILL.md) · [Guide](docs/guide-en.md) · [Review checklist in Chinese](references/优化与检查指令自查rubric.md)

Use Reshoot for structural problems, Pick-up for local fixes, Final Cut for selection, Color Grading for wording and Packaging for presentation. Preserve approved work by default.

![Five modes](docs/assets/workflow-en.svg)

### Claude Code plugin installation

```text
/plugin marketplace add https://github.com/flashfrogluo/second-take.git
/plugin install second-take@second-take
```

## About the author

**flashfrogluo** — came up in film creation (cinematography / directing / screenwriting), now working in AI creation, evaluation and development.

The motive came from the intersection of two roles: making images made me sensitive to "why is this shot wrong", while using AI daily kept surfacing one pain — the quality of a model's "deep thinking" is unstable, skipping steps or dropping dimensions the user explicitly asked for.

Suggestions, review feedback, redacted examples approved for publication, and collaboration ideas are all welcome — open an issue / PR, or email **flashfrogluo@gmail.com**.

## License

MIT. See `LICENSE`.
