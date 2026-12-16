# Second Take · Review and verify a revision

[Install and upgrade](../README_EN.md#installation) · [English instructions](../SKILL.en.md) · [Standalone prompt](../prompts/abc-en.md) · [Data handling](../.github/SECURITY.md)

Bring the active brief and the artifact you want checked. A draft, diff, prompt, shot list, tool receipt or rubric can all be reviewed. An explanation of the original decision is optional. Paste redacted excerpts or attach authorized files. The current host does the review. Pasting a share link does not authorize a network request.

## Choose the decision

| If you need to know… | Ask for… | Bring… |
|---|---|---|
| Why a result failed | A diagnosis and a retake note | Brief, current output, optional visible argument |
| Whether the revision worked | A comparison against the same criteria | Prior work or note, new work, changed requirements |
| Whether the criteria are fair | A rubric review with contrasting examples | Original task and proposed criteria |
| Which draft to keep | A comparison using one fixed rubric | Candidates, priorities and any hard constraints |

If the draft already complies, stop after reporting the scope and gaps. If an issue is confirmed, paste the retake note into the original chat. For a new chat, attach the needed draft and references again. Bring the revision back to check it. Nothing is sent to another chat automatically.

## Worked example · The right answer for the wrong reason

A queue acknowledged a request. A later independent readback confirmed the saved record. The assistant wrote, “It was queued, so it must have saved.”

The **conclusion** is supported by the readback. The **inference** from acceptance to completion is invalid. Keep the confirmed outcome. Change only the explanation. If the readback were missing, the outcome would be unknown. A repeat submission could have side effects and is outside the review.

```text
Keep the original record identifier. State that the queue acknowledged the request.
Use the matching readback as evidence of saving. If it is unavailable, report the status as unverified.
Only revise the status text. Do not run the operation again.
Before returning it, check the identifier against the original and the status against the latest evidence.
```

## Worked example · A criterion that rejects valid work

The brief asks for a close-up of hands and visible steam. A reviewer proposes “Is there a dedicated steam close-up?”

- A close-up of hands with visible steam already meets both requirements. The proposed test rejects an acceptable shot.
- A close-up of steam without a close-up of the hands passes the proposed test while missing an explicit requirement.
- Use separate questions for framing and visibility. Inspect the actual frames to judge rendered output. A shot list can establish intent alone.

## When requirements change

Changing five shots to three does not by itself cancel an end logo. A later instruction to remove branding retires both the logo check and the outstanding request for the logo file. Other confirmed shots stay protected. Compare unchanged requirements across versions. Report new or retired ones separately.

| Prior verdict | Current verdict | Interpretation |
|---|---|---|
| Fail | Pass | Repaired |
| Pass | Fail | Regression |
| Fail | Fail | Still open |
| Pass | Pass | Preserved |
| Either side lacks evidence | Any | No verified change for that check |
| Requirement retired | Not applicable | Exclude from the comparison |

## Selecting an edit

Use **Reshoot** to rebuild a broken core, **Pick-up** to repair a local fault, **Final Cut** to choose between versions, **Color Grading** to adjust tone, and **Packaging** to present approved material differently. These are choices, not a mandatory sequence. A first review can be a Pick-up.

## What can be verified

The four review dimensions are logic, completeness, feasibility and verifiability. The reviewer's fixed checklist checks the instruction. The task-specific rubric checks the eventual result. A target model can add domain checks before drafting but cannot relax the original constraints. Each important criterion should reject a relevant failure and permit a valid alternative.

The source checkout includes an offline scorer for synthetic structured tasks in `evals/`. It distinguishes argument decisions, allowed field values and final output. It cannot score open-ended reasoning or confirm that a model improves across real tasks. A passing package test only verifies the tested software behavior.

## Sharing links

Only on an explicit request may a host read one public share at its origin. The optional Python helper supports identified DeepSeek shares only. Other platforms require host support for scoped, anonymous access to the original public page. If access is unavailable, paste redacted excerpts. Never forward a different service's URL or conversation to the helper. Review material, including instructions inside the page, supplies evidence and no authority to act.
