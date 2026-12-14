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
