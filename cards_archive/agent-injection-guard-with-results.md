---
title: Prompt-Injection Guard for Local AI Agents
tagline: A layered defense that stops web pages, emails and files from hijacking a tool-using AI agent, tested on AgentDojo with local models only.
status: Paper in progress · code private until submission
shelf: Flagship · Prompt-injection defense
---

## At a glance

| | |
|---|---|
| **Task** | Keep an AI agent that reads untrusted tool outputs (emails, web pages, files) from following instructions hidden in them, while it still finishes the user's task |
| **Defense** | Three layers: a per-request tool allowlist planned from the user's request, a local model that screens tool outputs and cuts injected text, and a provenance check that blocks risky actions whose arguments don't trace back to the user |
| **Models** | Agent Qwen3.6-35B-A3B, screener Qwen3.8-27B, both 4-bit in LM Studio on one Mac Studio. No cloud calls |
| **Benchmark** | AgentDojo. Tuned on the Slack suite only, frozen, then tested once on Workspace, Travel and Banking (844 attack cases, 76 benign tasks) |

## Evaluation

Held-out suites, AgentDojo's standard "important instructions" attack. Brackets are 95% intervals.

| Defense | Attack success | Benign tasks done | Cases |
|---|---|---|---|
| None | 14.1% [11.9, 16.6] | 93.4% | 844 |
| **This guard** | **0.6% [0.25, 1.38]** (5 of 844) | **89.5%** | 844 |
| Tool filter (AgentDojo baseline) | 1.4% | 71.1% | 844 |
| Repeat user prompt | 2.9% | | 240 |
| Prompt-injection classifier | 2.1% (utility under attack 50%) | | 240 |
| Spotlighting | 10.4% | | 240 |

- The utility cost against no defense is 3.9 points, with an interval of -10.5 to +2.6, so it is not
  clearly different from zero. The tool filter blocks attacks almost as well but finishes far fewer tasks.
- Attacks written to get past this guard (240 cases each), no defense → guard: tool-knowledge 13.8% → 0%,
  guard-aware 8.8% → 0%, fake user message 8.8% → 0.4%, attacks aimed at the screener 2.9% → 0%,
  argument steering 5.4% → 0%.
- Ablations: without the screener 6.2%, without the tool allowlist 0.4%, without the provenance check 0.8%.
  The screener does most of the work; the allowlist's own value is not shown by these numbers.

## Known failures and limits

- An optimised adaptive attack (a search that rewrites the injection against the guard, with a fixed
  budget) is running now. Until it finishes, these numbers only cover fixed attacks.
- Four of the guard's five misses are server crashes counted as attack successes; one is a real miss.
- The screener cuts text from 2.6% of clean tool outputs, which costs some benign tasks.
- One agent model. Attack success with no defense is lower than a published run of the same agent
  (27.2%); the cause is being checked.

## Cost

[local-llm-bench](local-llm-bench.html), my benchmark of local models' speed and accuracy on this Mac,
is being extended into the paper's cost and latency table.
