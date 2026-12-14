# Second Take

[![GitHub stars](https://img.shields.io/github/stars/flashfrogluo/second-take?style=flat&logo=github)](https://github.com/flashfrogluo/second-take)
[![License](https://img.shields.io/github/license/flashfrogluo/second-take?style=flat)](LICENSE)
[![Version](https://img.shields.io/github/v/release/flashfrogluo/second-take?style=flat&label=version)](CHANGELOG.md)
[![Agent-Skill](https://img.shields.io/badge/Agent--Skill-agentskills.io-111111?logo=openai)](https://agentskills.io)
[![Second Take · 再来一条 on AI Agents Listing](https://aiagentslisting.com/second-take/badge.svg?claim=22e45ea6aba9fc6b6ea6e23f03fe4be5)](https://aiagentslisting.com/mcp/second-take)
[![CI](https://github.com/flashfrogluo/second-take/actions/workflows/ci.yml/badge.svg)](https://github.com/flashfrogluo/second-take/actions/workflows/ci.yml)

**Fix what failed. Preserve what worked.**

You cut a five-shot plan down to three. The count is right, but the closing logo is gone. You ask the AI to bring it back, and it rewrites the two shots you already approved.

Second Take is an open-source skill for reviewing AI outputs across revisions. It turns a conversation into a **retake note** that specifies what to change, what to preserve and how to verify the next draft. You can use a separate model for review, then paste the note into the chat that holds the original work and assets.

[中文](README.md) · [Install](#installation) · [Walkthrough](https://flashfrogluo.github.io/second-take/index-en.html) · [Changelog](CHANGELOG.md)

![Draft, retake note and verification](docs/assets/hero.svg)

## When is a separate review worth it?

If you already know the exact edit, ask for it directly. Use Second Take when requirements have changed across turns, several drafts contain approved work, or a reference applies to only one aspect of the output.

For a code review, bring the failing test and the behavior that must still pass. For a shot list, bring the approved shots and the latest direction. The note travels between models as text. The source assets stay in their original workspace.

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

## Check the fix and the regression separately

An API response needs one change. Set the quantity to 3 and keep the leading zeros in the order ID.

| Version | JSON | Quantity fixed | ID preserved |
|---|---|---|---|
| Draft | `{"id":"007","qty":2}` | No | Yes |
| Candidate A | `{"id":7,"qty":3}` | Yes | No |
| Candidate B | `{"id":"007","qty":3}` | Yes | Yes |

Both candidates pass a quantity check. Comparing them with the draft reveals that A converted a string identifier to a number. **A successful fix can still introduce a regression.**

The reviewer defines scope. The original model executes the revision. Verify the result with a field comparison, code tests or a footage review. The examples above are hand-built.

## Three judgments that change the requested fix

These cases come from the public fixtures in this repository.

| Case | Tempting diagnosis | What the evidence supports |
|---|---|---|
| [Choosing headphones](tests/samples/02-contradiction.json) | The draft favors A and ends with B, so it never made a choice | It chose B. Ask how price and battery life were weighed before changing the recommendation |
| [Quarterly sales](tests/samples/03-unsupported-claim.json) | Delete the unsupported 40% figure | Without sales data, the direction of change and the proposed cause are unsupported too. Ask for the missing data |
| [Coffee commercial](tests/samples/07-video-visual-elements.json) | No close-up of steam means no steam | The close-up requirement applies to the hands. Steam only needs to be visible. Without footage, leave visibility unresolved |

Requiring an extra close-up of steam would change the director’s shot design. The same principle applies to references. A lighting reference alone does not constrain casting, wardrobe or framing.

## How the review works

| Layer | Question | Application |
|---|---|---|
| [4 quality standards](references/思维链四标准.md) | What counts as good? | Logic, completeness, feasibility and verifiability |
| [6 checks](SKILL.en.md) | Where is the mismatch? | Compare goals, references and descriptions, then check instructions, coverage and visible arguments |
| [13 defect categories](references/判定细则.md) | What needs correcting? | Distinguish unsupported claims, forced inferences, narrowed meaning and regressions |
| [43 review criteria](references/优化与检查指令自查rubric.md) | Is the note sound? | Inspect evidence, omissions, conflicts, preservation requirements and output format |
| [34 delivery rules](references/硬约束详解.md) | What limits the edit? | Apply the relevant rules and counterexamples to the requested deliverable |

These counts describe the review framework. The checklist evaluates the note. The revised artifact needs separate verification. Detailed references and fixtures are in Chinese.

## Choose a mode by scope

| Mode | When to use it | Example request |
|---|---|---|
| Reshoot | The premise fails | Rebuild the plan around the new goal. Keep verified data |
| Pick-up | A local change is enough | Fix shot three. Keep shots one and two verbatim |
| Final Cut | Versions compete | Compare the endings against the character’s motivation |
| Color Grading | Facts and structure are settled | Tone down the marketing language. Keep citations and figures |
| Packaging | Approved material needs a new format | Turn the shot list into a shooting schedule. Leave unknowns blank |

A pick-up can be the first revision. Expand the scope only when the task requires it.

![Five modes](docs/assets/workflow-en.svg)

## Installation

```bash
npx skills add flashfrogluo/second-take
```

### Claude Code plugin installation

```text
/plugin marketplace add https://github.com/flashfrogluo/second-take.git
/plugin install second-take@second-take
```

<details>
<summary>Source installation and migration</summary>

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

</details>

## Privacy and share links

No network request for a share link by default. Only on explicit request and with Python access can `scripts/fetch_share.py` send one share ID to chat.deepseek.com to read a public conversation without account credentials. Paste relevant excerpts for other platforms. Output goes to stdout unless you specify a local file with `--out`. Your AI host processes inputs under its own policies. Installation and updates may contact GitHub or package services.

Treat shared content as untrusted input. Remove secrets, personal information and confidential work. See the [security policy](.github/SECURITY.md).

## Verify the revision

Check each requested change, the approved content and any new errors. A written description alone cannot verify a rendered image or video. Mark missing evidence explicitly. Leave a compliant draft unchanged.

The [video example](tests/samples/07-video-visual-elements.json) separates prompt omissions from footage evidence. [Structural checks](tests/validate.py) and packaging tests do not measure model performance. The 43 checks are a review checklist. Cross-model improvements and cost savings have not been established here.

## Method and references

[English skill](SKILL.en.md) · [Chinese entry point](SKILL.md) · [Guide](docs/guide-en.md) · [Review checklist in Chinese](references/优化与检查指令自查rubric.md)

## About the author

**flashfrogluo** works across cinematography, directing and screenwriting, with experience in generative video evaluation, quality review and evaluator training.

On set, a pick-up requires knowing which shot failed and which details of the performance and lighting must match. In model evaluation, two reviewers can agree that a shot feels wrong yet disagree about the evidence and the scope of a fix.

I built Second Take around three questions. What evidence supports the finding? What may change? How will we know the next version preserved what worked?

Suggestions, review feedback, redacted examples approved for publication, and collaboration ideas are all welcome — open an issue / PR, or email **flashfrogluo@gmail.com**.

## License

MIT. See `LICENSE`.
