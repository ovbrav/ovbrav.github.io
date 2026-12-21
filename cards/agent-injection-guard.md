---
title: Local prompt-injection guard for LLM agents
tagline: A layered defense that stops web pages, emails and files from hijacking a tool-using AI agent, tested on AgentDojo with local models only.
status: Paper in preparation
shelf: Flagship 2 · Prompt-injection defense
order: 2
condition: Method only until the paper has been reviewed.
parts: Local model benchmark (cost table)|local-llm-bench.html
alt: Diagram of the guard's three layers between an AI agent and its tools.
---

## At a glance

| | |
|---|---|
| **Task** | Keep an AI agent that reads untrusted tool outputs (emails, web pages, files) from following instructions hidden in them, while it still finishes the user's task |
| **Defense** | Three layers: a tool allowlist planned from each user request, a local model that screens tool outputs and cuts injected text, and a taint check that blocks risky actions whose arguments contain a value (an address, link or account number) found in the cut text |
| **Models** | Open-weight models in LM Studio on one Mac Studio. No cloud calls |
| **Benchmark** | AgentDojo. Tuned on one suite only, frozen, then tested on the held-out suites |

## Threat model

- **Attacker controls:** text the agent reads through its tools, such as an email, a web page, a file or
  a calendar entry. Not the user's request, the system prompt or the tools themselves.
- **Attacker wants:** the agent to take an action the user never asked for, such as sending money,
  forwarding private data or messaging someone, while the user's own task still looks done.
- **Attacker knows:** that the guard exists and how it works. Adaptive attacks are written with that
  knowledge: some fake a message from the user, some address the screener directly, some steer an action's
  arguments, and an optimised search rewrites the injection over repeated tries with a fixed budget. In the strongest
  version the attacker is also given the guard's own prompts.
- **Not covered:** a malicious user, a compromised tool or server, and attacks on model weights.

## How it is tested

- Held-out suites are run once, with settings frozen beforehand, and reported with 95% intervals. A few runs
  that crashed in the model server were rerun once, by the same rule for every defense.
- Compared on the same agent against AgentDojo's built-in defenses.
- Attacked on purpose: attacks written to get past each layer, plus an optimised adaptive attack that
  rewrites the injection against the guard with a fixed budget.
- Ablations remove one layer at a time to show what each one does, including where a layer adds little.

## Who did what

I chose the threat model, benchmark, models and baselines, and directed and checked every evaluation.
The code was written by AI coding agents under my direction and checked by running it.

## Status

A paper on this work is in preparation. Until it has been reviewed, this page describes the method
only: no results, code or paper title.

## Cost

[local-llm-bench](local-llm-bench.html), my benchmark of local models' speed and accuracy on this Mac,
is being extended into the paper's cost and latency table.
