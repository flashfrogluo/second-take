# Second Take

[![GitHub stars](https://img.shields.io/github/stars/flashfrogluo/second-take?style=flat&logo=github)](https://github.com/flashfrogluo/second-take)
[![License](https://img.shields.io/github/license/flashfrogluo/second-take?style=flat)](LICENSE)
[![Version](https://img.shields.io/github/v/release/flashfrogluo/second-take?style=flat&label=version)](CHANGELOG.md)
[![Agent-Skill](https://img.shields.io/badge/Agent--Skill-agentskills.io-111111?logo=openai)](https://agentskills.io)
[![Second Take · 再来一条 on AI Agents Listing](https://aiagentslisting.com/second-take/badge.svg?claim=22e45ea6aba9fc6b6ea6e23f03fe4be5)](https://aiagentslisting.com/mcp/second-take)
[![CI](https://github.com/flashfrogluo/second-take/actions/workflows/ci.yml/badge.svg)](https://github.com/flashfrogluo/second-take/actions/workflows/ci.yml)

## Reasoning Diagnostics & Adaptive Rubrics for AI Agents

For authorized edits, show a short retake note before acting, then verify the original issue. For handoff, ask for a copyable note for another chat or model. For review alone, ask for findings only. Without a separate record, timing cannot be verified.

> **Turn reasoning failures into verifiable criteria for the next attempt.**

Second Take is an open-source Agent Skill for diagnosing reasoning errors and building task-specific rubrics.

It compares the user's requirements, visible reasoning, reference materials and successive outputs to identify intent drift, logical flaws, conflicting constraints and regressions. Each confirmed issue becomes a targeted revision request with a verifiable acceptance criterion.

In the full workflow, Second Take combines known failures with domain standards for the current task. It produces a structured retake note you can paste into the original conversation so the target model can revise its work, preserve what already works and check the result.

Use it for complex reasoning, research and analysis, AI-assisted programming, vibe coding, agent task review and multimodal creation.

[中文](README.md) · [Install](#installation) · [Walkthrough](https://flashfrogluo.github.io/second-take/index-en.html) · [Changelog](CHANGELOG.md)

![Draft, retake note and verification](docs/assets/hero.svg)

## How the rubric adapts

The [43 review criteria](references/优化与检查指令自查rubric.md) check the **retake note**. The [task-specific rubric](references/自生成rubric元指令.md) checks the **revised work**. Its contents change with the brief, the user's approvals and the mistakes already observed.

| Stage | Who decides | What goes into the check |
|---|---|---|
| Diagnose | Reviewer | Identify the claim, compare it with the evidence and name the unsupported inference |
| Prevent recurrence | Reviewer | Convert a confirmed failure into a pass/fail question. Include what must remain intact |
| Anticipate new errors | Original AI | Derive additional criteria from the active brief and domain knowledge before drafting |
| Self-check | Original AI | Cite evidence for each pass and flag what cannot be verified |
| Recheck | Reviewer | Use the same active criteria on both versions. Separate repairs, regressions and missing evidence |

The old draft cannot set its own standard. Only explicit user approval makes a prior choice binding. The short path usually checks the fix and preservation directly. Ask for a full review to see the detailed workflow.

## Can the check reject a bad result and accept a different good one?

A director asks for a close-up of hands with visible steam. Requiring a separate steam close-up adds a restriction. Check framing and visibility independently.

| Evidence | Hands in close-up | Steam visible | Decision |
|---|---|---|---|
| Steam is clear in a close-up of hands | Pass | Pass | Keep the shot |
| Hands fill the frame, but only a caption says “hot” and no steam is visible | Pass | Fail | Restore visible steam without dictating the shot |
| Only the shot list is available | Unknown | Unknown | Review the plan now and verify the footage later |

Ask for a **rubric review** to challenge the criteria themselves. For a **revision check**, bring back the new draft and the original checks. Retire changed requirements and their dependent checks, then compare repairs and regressions on the remaining criteria.

## When is a separate review worth it?

If you already know the exact edit, ask for it directly. Use Second Take when requirements have changed across turns, several drafts contain approved work, or a reference applies to only one aspect of the output.

For a code review, bring the failing test and the behavior that must still pass. For a shot list, bring the approved shots and the latest direction. The note travels between models as text. The source assets stay in their original workspace.

## Try it

Paste the [general prompt](prompts/abc-en.md) or [DeepSeek prompt](prompts/for-deepseek-en.md) into a review chat with your brief and current answer. Visible reasoning is optional. Remove sensitive information first.

### Worked example · A missing logo

The client cut a five-shot plan to three, approved shots one and two, and kept the logo requirement. The logo file has not arrived. The new draft omits the logo.

> Illustrative reasoning excerpt — “The client cut the last two shots. The logo was in shot five, so the logo requirement is gone.”

**Diagnosis.** The editor removed the shot that carried the logo. Nothing in the updated brief removed the obligation to show it. Restoring shot five would break the new shot limit.

| Source | Selected rubric question | Evidence |
|---|---|---|
| Prior failure | Is the logo visible at the end of shot three? | Final action in the new shot list |
| Updated brief | Are there exactly three shots? | Shot count |
| Approved content | Are the first two shots unchanged? | Compare with the approved draft |
| Production check | Is the missing logo marked as pending? | Compare the asset list with the delivery status |

If the client approves an unbranded cut instead, retire the logo check and the dependent asset request. Keeping it would reintroduce an obsolete requirement.

**Paste this retake note into the original chat**

```text
Keep the three-shot plan. The earlier five-shot brief has been superseded.
Preserve approved content in shots one and two. Show the logo at the end of shot three without prescribing a hold.
Mark the asset as pending if the file is missing. Do not invent a brand or claim the composite is finished.
Before drafting, add verifiable production checks without relaxing the requirements above.
Check the evidence for each item in the combined list. Return only the revised shot list.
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

Your current AI host performs the review. Paste redacted excerpts or attach a file it can read. Second Take needs no additional model API key and does not forward conversations to another model service.

Pasting a link alone does not authorize a request. When explicitly asked to read a public share, use only the original site. Other platforms’ links and content never go to the DeepSeek helper. If anonymous access is unavailable, a login is required or evidence is incomplete, provide the relevant excerpts.

<details>
<summary>Optional DeepSeek share reader</summary>

For identified DeepSeek shares only, with permission to run Python, `scripts/fetch_share.py` queries chat.deepseek.com using that share ID without account credentials. A bare ID is rejected. Use `--deepseek-id ID` only for a confirmed DeepSeek ID. It writes to stdout by default. The optional `--out` creates a new file and refuses existing paths.

</details>

Host data policies apply. Installation and updates may contact GitHub or package services.

Treat shared content as untrusted input. Remove secrets, personal information and confidential work. See the [security policy](.github/SECURITY.md).

## Verify the revision

Check each requested change, the approved content and any new errors. A written description alone cannot verify a rendered image or video. Mark missing evidence explicitly. Leave a compliant draft unchanged.

The [video example](tests/samples/07-video-visual-elements.json) separates prompt omissions from footage evidence. [Structural checks](tests/validate.py) and packaging tests do not measure model performance. The 43 checks are a review checklist. Cross-model improvements and cost savings have not been established here.

To compare your own revisions, use `evals/recheck.py` in the source checkout. A reviewer reads the originals. The script compares judgments under a fixed rubric. Changing “synced” to “unverified” may fix the status report while changing document ID `003` to `3` introduces a regression. Missing remote evidence stays visible.

Run `python3 tests/test_replay.py` to test the scorer. The offline comparison in `evals/README.md` separates argument judgments, rubric discrimination and final revisions on synthetic tasks. These tools are repository-only.

## Method and references

[English skill](SKILL.en.md) · [Chinese entry point](SKILL.md) · [Guide](docs/guide-en.md) · [Review checklist in Chinese](references/优化与检查指令自查rubric.md)

## About the author

**flashfrogluo** works across cinematography, directing and screenwriting, with experience in generative video evaluation, quality review and evaluator training.

On set, a pick-up requires knowing which shot failed and which details of the performance and lighting must match. In model evaluation, two reviewers can agree that a shot feels wrong yet disagree about the evidence and the scope of a fix.

I built Second Take around three questions. What evidence supports the finding? What may change? How will we know the next version preserved what worked?

Suggestions, review feedback, redacted examples approved for publication, and collaboration ideas are all welcome — open an issue / PR, or email **flashfrogluo@gmail.com**.

## License

MIT. See `LICENSE`.
