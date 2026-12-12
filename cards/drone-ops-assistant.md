---
title: Drone Ops Assistant
tagline: A fully local RAG assistant that answers FAA drone-rule questions with a citation for every claim.
repo: https://github.com/ovbrav/drone-ops-assistant
media: drone-ops-assistant
shelf: Counter-drone stack
---

## At a glance

| | |
|---|---|
| **Task** | Question answering over FAA drone rules and my project docs, plus a GO / NO-GO preflight check |
| **Models** | Qwen3.8 27B (4-bit, MLX) for answers, nomic-embed v1.5 for search, both in LM Studio |
| **Search** | Hybrid: BM25 keyword search + embeddings, merged with reciprocal rank fusion, top 6 chunks |
| **Runs on** | My Mac Studio (M5 Max, 64 GB). No cloud API; nothing leaves the machine |
| **Speed** | First token 1.5 s, 32 tokens/s, 13 s median per answer |
| **License** | Code MIT. Regulation text is public domain |

## What it's for

Looking up Part 107 and Remote ID rules in plain English with the exact section cited, and checking
a planned flight against those rules. The preflight checker is plain code, one if-statement per rule,
so the GO / NO-GO never depends on the LLM.

**Not for:** legal advice. It only knows the text it was given: no live TFRs, local laws, LAANC grids,
advisory circulars or Part 108.

## Sources

14 CFR Part 107 (60 sections) and Part 89 (35 sections) from the official eCFR API as of 2026-12-09,
49 U.S.C. 44809, and the READMEs of my four drone projects.

## Evaluation

82 questions I wrote: 57 about the rules, 15 about my projects, 10 that the sources **can't** answer
(the right reply is "Not in my sources."). 17 are a dev split for choosing settings; 65 are a test
split that is only scored. Answers are graded with regexes for the required facts, so scoring is
repeatable and needs no second LLM.

| Test set, 65 questions | Correct | Correct + cites the right rule | Refuses when it should |
|---|---|---|---|
| Same model, no retrieval | 26.3% | 0.0% | 62.5% |
| Keyword search only | 80.7% | 80.7% | 87.5% |
| Embedding search only | 96.5% | 94.7% | 100% |
| **Hybrid search, v2 (shipped)** | **94.7%** | **93.0%** | **100%** |
| Hybrid search, v1 (blind result) | 77.2% | 75.4% | 87.5% |

**Read this caveat.** v1 is the fully blind result. Two thirds of its misses were the model thinking
until it ran out of its 1,024-token budget. For v2 I picked thinking off and a 3,072-token budget using
only the dev questions, but I had already read v1's test answers, so v2's 95% is not fully blind.

Embedding search alone edges out hybrid on this test set by one question. Hybrid stays the default
because it was chosen on dev before any test run.

## Known failures and limits

- v2 misses 4 of 65 test questions, all search misses: the right section ranked 7th to 10th, outside
  the top 6.
- 82 questions written by me is a small set, so differences of a few points are noise.
- Regex grading can be too strict or too loose; failures are listed rather than hand-fixed.
- Part 48 (registration) isn't in the sources yet.
- Tested only with the 4-bit model; the 8-bit model didn't fit next to another server.

## License and responsible use

Code MIT. Federal regulations and statutes are US government works in the public domain.

## Reproduce

Needs LM Studio with a chat model and an embedding model. Commands are in the
[README](https://github.com/ovbrav/drone-ops-assistant#run-it).
