---
title: Prompt-Injection Guard for Local AI Agents
tagline: A layered defense that stops web pages, emails and files from hijacking a tool-using AI agent, tested on AgentDojo with local models only.
status: Paper in preparation · results and code after submission
shelf: Flagship · Prompt-injection defense
---

## At a glance

| | |
|---|---|
| **Task** | Keep an AI agent that reads untrusted tool outputs (emails, web pages, files) from following instructions hidden in them, while it still finishes the user's task |
| **Defense** | Three layers: a per-request tool allowlist planned from the user's request, a local model that screens tool outputs and cuts injected text, and a provenance check that blocks risky actions whose arguments don't trace back to the user |
| **Models** | Open-weight models in LM Studio on one Mac Studio. No cloud calls |
| **Benchmark** | AgentDojo. Tuned on one suite only, frozen, then tested once on the held-out suites |

## How it is tested

- Held-out suites are run once, with settings frozen beforehand, and reported with 95% intervals.
- Compared on the same agent against AgentDojo's built-in defenses.
- Attacked on purpose: attacks written to get past each layer, plus an optimised adaptive attack that
  rewrites the injection against the guard with a fixed budget.
- Ablations remove one layer at a time to show what each one does.

## Status

The write-up is being prepared for a peer-reviewed workshop. Results, code and the paper go up here
after submission.

## Cost

[local-llm-bench](local-llm-bench.html), my benchmark of local models' speed and accuracy on this Mac,
is being extended into the paper's cost and latency table.
