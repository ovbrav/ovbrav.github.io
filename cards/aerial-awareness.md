---
title: Thermal search-and-rescue person detection
tagline: Finds people in thermal drone video, turns detections into alarms tied to places on the ground, and plans where three drones look next.
repo: https://github.com/ovbrav/aerial-awareness
model: https://huggingface.co/ovbrav/aerial-awareness
media: aerial-awareness
shelf: Flagship 3 · Thermal search and rescue
order: 3
status: Held-out test
headline: 0.842
headline_label: person AP50 with whole capture days held out (3 folds pooled)
condition: 95% interval 0.785 to 0.880, whole flights resampled. Scored with three sister models trained the same way, each tested on days it never saw. It is not a score of the released model, which trained on images from every day. Alarms are tied to places on the ground, never to people.
alt: Thermal drone image with green boxes and confidence scores on detected people.
caption: Detections on a HIT-UAV thermal frame.
---

## At a glance

| | |
|---|---|
| **Task** | Detect people (plus cars and bicycles) in thermal drone imagery for wilderness search and rescue |
| **Model** | RF-DETR Large (Apache-2.0), fine-tuned at 896 px. Deployed: `hituav_only`, picked on a separate stand-in set before the final rescue-footage run |
| **Pipeline** | Detector with 320 px zoomed tiles for 5-10 px people → BoT-SORT (ReID off) → place-keyed alarm layer (8 hits in 12 frames) → shared search map for three drones → human review queue |
| **Trained on** | One Mac Studio (Apple GPU), no cloud GPUs |
| **License** | Code MIT. [Trained model](https://huggingface.co/ovbrav/aerial-awareness) Apache-2.0: any use, keeping the credits |

## What it's for

Helping a search team check a short list of places instead of hours of thermal video. Every alarm
goes to a person who confirms or dismisses it.

**Not for:** following, identifying or targeting anyone. There is no re-identification model, alarms
are keyed to map positions rather than track ids, and no drone is ever given a moving target.

## Evaluation

| Test | Person AP50 [95% interval, whole flights resampled] |
|---|---|
| **HIT-UAV, whole capture days held out** (3 folds pooled, the honest headline) | **0.842 [0.785, 0.880]**; per fold 0.937 / 0.769 / 0.575. The spread between folds is wider than the pooled interval shows |
| HIT-UAV official split (*optimistic*: test shares flights with training) | 0.951 [0.920, 0.965]; published YOLOv8-s 0.937 (both trained on HIT-UAV only) |
| **Footage from rescue organizations' missions and exercises, never trained on** (AIResQ, 1,988 frames) | **0.449 [0.350, 0.633]** with 320 px tiles; 0.310 on whole frames |
| Forest, snow and night, never trained on (WiSARD, 4,833 frames) | 0.362 [0.253, 0.487] with tiles; 0.427 on whole frames (a stress test: no published baseline) |

The rescue-footage numbers come from one scoring run, with tile size, model and thresholds chosen on a
separate set and written down in the repo before it ran. It was not a blind test: earlier scores of the same
model on both rescue sets (0.310 on whole frames, 0.447 with slightly larger tiles) had been seen a day before
that choice. The AIResQ paper scores whole frames resized to 640x512, so the
whole-frame 0.310 is the comparable number: there, the best detector not trained on
AIResQ scored 0.31, detectors trained on HIT-UAV about 0.12 to 0.22 (read by eye from a chart), and detectors
trained on AIResQ itself 0.55.

## Who did what

I set the goals and direct the work. AI coding agents write most of the code. The scores come from running the models on held-out data, and the commands to repeat them are in the repo.

## A mixed result, reported

A frozen "fix list" (more thermal datasets, tiled training, photometric augmentation) was meant to close
the gap on outside footage. On the stand-in set used to choose, it barely beat the first model and
stayed well below the simpler HIT-UAV-only model, so the simpler model shipped. On the two outside sets the
picture was mixed (the fix-list model did best on WiSARD, 0.454) with heavily overlapping intervals,
and the choice was not changed after looking.

## Honest limits

- Trained on footage of one campus. Two thirds of AIResQ's people are under 16 px, and WiSARD's
  misses are oblique, close-range views.
- At 1 false box per 10 frames, only about 1 person in 4 is found on AIResQ.
- The multi-drone search planner is tested in simulation only, and its results are marked as such.

## Reproduce

`scripts/reproduce.sh check | data | headline`. Details, datasets and licenses in the
[README](https://github.com/ovbrav/aerial-awareness).
