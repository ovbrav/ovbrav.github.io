---
title: PromptTinker
tagline: Turns rough ideas into strong prompts, offline, with zero dependencies. Try it in the browser.
repo: https://github.com/ovbrav/prompttinker
demo: https://ovbrav.github.io/prompttinker/
media: prompttinker
shelf: AI tools
---

## At a glance

| | |
|---|---|
| **Task** | Rewrite a rough request into a structured prompt (role, task, details, requirements, output format) and score prompts 0-10 |
| **Approach** | Rule-based: keyword "recipes" for common request types, no model needed. Optional `--ai` mode uses a local model or an API |
| **Runs on** | Python 3.9+ with no dependencies, or the browser (a JavaScript port checked against Python on 127 ideas) |
| **Quality** | 96% test coverage, CI on Linux, macOS and Windows, released as v1.0.0 |
| **License** | MIT |

## What it's for

Helping people who aren't prompt experts get better answers from ChatGPT, Claude, Gemini or a local
model, without an account or API key.

**Not for:** unusual or highly technical requests, where keyword rules may pick the wrong recipe.

## Evaluation

Rough ideas written the way people actually type, each labeled with the kind of request it is.

| Set | Ideas | Right recipe | Checker score before → after | Improved prompts scoring 7+ |
|---|---|---|---|---|
| Development (used to build the rules) | 86 | 98% | 2.3 → 8.0 | 90% |
| **Held-out (never used to tune)** | 30 | **77%** | 2.3 → 8.0 | 90% |

The gap is the honest finding: keyword rules work on requests like the ones they were built from, and
miss new vocabulary ("deadlift", "discord bot", "limerick"). An earlier held-out set showed the original
first-match rule got only 60% right, which led to the current most-matches rule.

In [local-llm-bench](local-llm-bench.html), no local model I tested (best 6.5) beat this rule-based
improver's 8.0 on the same 30 held-out ideas.

## Known failures and limits

- The 0-10 score is PromptTinker's own checker, so "before → after" measures structure, not whether
  the final answer from the AI got better. The improver is built to satisfy that checker.
- 77% recipe accuracy on new phrasing; when the recipe is wrong, the general recipe still produces a
  usable but less specific prompt.
- English only.

## Reproduce

`pip install git+https://github.com/ovbrav/prompttinker.git`, then
`prompttinker improve "your idea"`. `python eval/evaluate.py --heldout` re-runs the evaluation.
