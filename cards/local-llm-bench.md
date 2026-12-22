---
title: Local LLM benchmark
tagline: Which local model should I actually use? A benchmark of coding, reasoning and prompt writing on my Mac Studio.
repo: https://github.com/ovbrav/local-llm-bench
media: local-llm-bench
shelf: Part of flagship 2 · Prompt-injection defense
caption: The benchmark scoring local models in the terminal. No sound.
alt: Terminal output of the local model benchmark.
---

## At a glance

| | |
|---|---|
| **Task** | Score local LLMs on the three jobs I use them for, plus speed |
| **Suites** | 30 Python tasks written for this benchmark, with hidden unit tests, 40 seeded logic and math puzzles, 30 prompt-writing ideas scored by [PromptTinker](https://github.com/ovbrav/prompttinker)'s checker |
| **Works with** | Any OpenAI-compatible server: LM Studio, Ollama, llama.cpp |
| **Run on** | Mac Studio (M5 Max, 64 GB), LM Studio, MLX models, 11 December 2026 |
| **License** | MIT |

## What it's for

Picking a default local model with evidence instead of vibes, and showing how to benchmark honestly
with small samples.

**Not for:** ranking models in general. It measures my tasks, at temperature 0, in one run.

## Results

| Model (4-bit) | Code pass@1 | Reasoning | Prompt score (/10) | Tokens/s | Whole run |
|---|---|---|---|---|---|
| **Gemma 4 E4B** | **83%** (25/30) | 98% (39/40) | **6.5** | 93.8 | **23 min** |
| Qwen3.8 27B | 73% (22/30) | **100%** (40/40) | 6.2 | 31.9 | 68 min |
| Qwen3.5 2B | 20% (6/30) | 65% (26/40) | 4.9 | 309.9 | 8 min |
| PromptTinker, no model | | | **8.0** | | |

**Takeaways.**

- The small Gemma 4 E4B **matched** the 27B Qwen at about **3x the speed**. Their coding (95% CI 66-93%
  vs 56-86%) and reasoning intervals overlap, so neither is clearly better at this sample size.
- All 7 of Qwen 27B's cut-off replies were coding tasks where it was still thinking at 8,192 tokens.
- **No model beat PromptTinker's rule-based improver** at prompt writing (8.0 with no model).
- The reasoning puzzles are near the ceiling for the two stronger models, so they can't separate them.

## Why the numbers are fair

- The coding tasks were written for this benchmark, not copied from HumanEval or MBPP, so they can't have been memorized. Every
  task has a reference solution, and the test suite checks that each reference passes and a stub fails.
- Puzzles are generated from a fixed seed with answer keys computed by code; logic puzzles are checked
  to have exactly one solution.
- Confidence intervals (Wilson) are shown, and gaps are only called real when they don't overlap much.

## Honest limits

- 30 to 40 items per suite: a 10-point gap can be noise.
- One run at temperature 0, so run-to-run variation isn't measured.
- The prompt score measures structure (role, task, constraints, format), not whether the prompt gets a
  better answer, and could be gamed with keywords.
- Thinking models that run out of tokens are scored wrong and reported as "cut off"; nothing is retried.
- Two models (Mistral Small 3.2 24B, Gemma 4 26B A4B) failed to load and aren't included.
- Model-written code runs in its own process with a timeout, but not in a real sandbox.

## Reproduce

`pip install "git+https://github.com/ovbrav/local-llm-bench"`, then `llmbench demo` for an offline
dry run or `llmbench run --all --lms` for every model. 74 tests check the harness and the benchmark itself.
