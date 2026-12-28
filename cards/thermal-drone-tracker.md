---
title: Thermal counter-drone tracker
tagline: Tracks a drone a few pixels wide in thermal video, says "absent" when it leaves view, and re-acquires it.
repo: https://github.com/ovbrav/thermal-drone-tracker
model: https://huggingface.co/ovbrav/thermal-drone-tracker
media: thermal-drone-tracker
shelf: Flagship 1 · Counter-drone tracking
order: 1
status: Held-out test
headline: 70.74
headline_label: mSA (mean state accuracy) on the Anti-UAV410 test set, mean of three training runs
condition: Official split and toolkit, settings frozen on validation, one test run per training run. The three runs range from 70.28 to 71.02; the released model is the 71.02 one. Level with the best result I found in a paper (70.86) and below ReSeT, a public code release that scores 73.82.
second: 43.41 mSA on CST Anti-UAV, trained only on Anti-UAV410 (GlobalTrack and SiamDT trained the same way: about 31; a larger SAM 3 model: 58.42)
extra: Includes a C++ and ONNX Runtime CPU build whose results match Python on all 94,711 validation frames.
alt: Thermal frame from an Anti-UAV410 test video: the tracker's small green box on a drone at the edge of a cloud.
caption: Anti-UAV410 test video: the tracker reports ABSENT while the drone is hidden and re-acquires it when it reappears. 15 s, no sound.
parts: C++ edge build|https://github.com/ovbrav/thermal-drone-tracker/tree/main/cpp;;Camera detector + live demo|drone-detector.html;;Tracking console|drone-tracker.html
---

## At a glance

| | |
|---|---|
| **Task** | Single-object tracking of small drones in thermal infrared video, including reporting when the drone is out of view |
| **Pipeline** | RF-DETR Large detector fine-tuned on Anti-UAV410 → tracker with a presence score and camera-motion compensation, tuned on the validation set only |
| **Metric** | Mean state accuracy (mSA): box overlap when the drone is visible, credit for saying "absent" when it isn't |
| **Trained on** | One Mac Studio (Apple GPU) |
| **License** | Code MIT. [Trained model](https://huggingface.co/ovbrav/thermal-drone-tracker) for non-commercial research only, because the datasets are for academic research only |

## Evaluation

| Test set | This project, mean of three training runs | Published baseline, re-scored with the official code |
|---|---|---|
| **Anti-UAV410 test** (120 videos) | **70.74 mSA** (70.28 to 71.02) | SiamDT 68.19 (67.69 as retrained by the CST Anti-UAV authors) |
| **CST Anti-UAV test** (60 videos), trained only on Anti-UAV410 | **43.41 mSA** (42.88 to 44.28) | GlobalTrack 35.92, SiamDT 35.84 trained on CST; about 31 when trained on Anti-UAV410 only; a larger SAM 3 model trained only on Anti-UAV410 reports 58.42 |

- **Three training runs.** The released model scores 71.02 on Anti-UAV410 and 43.07 on CST, the best of the three on
  Anti-UAV410. Two repeats with new random seeds score 70.28 / 42.88 and 70.93 / 44.28. All three beat SiamDT when
  compared video by video. The points below are about the released model.
- **Uncertainty over videos.** Resampling the test videos gives 71.02 a 95% interval of 68.4 to 73.4, which
  includes the best result I found in a paper (70.86), so the two are level. Against SiamDT, tested video by video,
  the gap is +2.83 (1.51 to 4.21).
- **Part of the score is for saying "absent".** The metric rewards drawing no box when the drone is gone; SiamDT
  always draws one. Forced to draw a box on every frame, this tracker scores 70.17 on Anti-UAV410 and 33.41 on CST.
  On CST that is above GlobalTrack and SiamDT trained on Anti-UAV410 only (about 31) but below those trained on CST (35.92 and
  35.84), so the lead over them comes from knowing when the drone is gone, not from locating it better.
- All scores come from the official toolkits' own scoring code. Each training run was tested once, with
  settings frozen on validation.
- Ahead of SiamDT on all 10 Anti-UAV410 attributes (not compared with the newer trackers by attribute), most on occlusion (+11.5) and background clutter (+7.2).
- **Not the top score.** A literature search (24 December 2026, not exhaustive) found ReSeT, a public code
  release without a paper, at 73.82; I re-scored its released files and got the same number. The best result in a
  paper is 70.86. SiamDFF (IEEE TMM) prints 72.1 on "UAV410" without stating the split or protocol, and its
  baselines score far below their standard numbers (GlobalTrack 60.1 vs 66.4), so it isn't comparable. mSA is
  the toolkit's SA, averaged over sequences.
- CST with no CST training: trained only on the Anti-UAV410 train split, the detector never saw a CST
  frame and nothing was tuned on CST. The CST paper's own trackers trained on
  Anti-UAV410 only score 30.95 and 30.96. A much larger SAM 3 model trained the same way reports 58.42.

## Compared with published trackers

| Tracker | Anti-UAV410 SA | Source |
|---|---|---|
| **This project** | **70.74** | Official toolkit, test split, mean of three training runs (released model: 71.02) |
| ReSeT (code release, no paper found) | 73.82 | Re-scored from its [released results](https://github.com/JasherSU/ReSeT); 2.80 above the released model (0.12 to 5.32) |
| Fine-tuned SAM 3 with target masks (Remote Sensing 2026) | 70.86 | [Hu et al., Remote Sensing 18(23), 4233](https://www.mdpi.com/2072-4292/18/23/4233) |
| SAM-STIR (IEEE TGRS 2026) | 69.41 | [Abstract only](https://doi.org/10.1109/TGRS.2026.3727125) |
| MCATrack (ICCV 2025) | 69.18 | [Zhang et al., ICCV 2025, Table 4](https://openaccess.thecvf.com/content/ICCV2025/papers/Zhang_Tracking_Tiny_Drones_against_Clutter_Large-Scale_Infrared_Benchmark_with_Motion-Centric_ICCV_2025_paper.pdf) |
| SiamDT | 68.19 | Re-scored from its released results with the official code (67.69 as retrained by the CST Anti-UAV authors) |
| Not compared: SiamDFF | 72.1 | Split and protocol not stated; its baselines score far below their standard numbers |

Literature searched through December 2026; not exhaustive. The table shows the closest results; the README lists more. If I missed a result, please
[open an issue](https://github.com/ovbrav/thermal-drone-tracker/issues).

## Who did what

I set the goals and direct the work. AI coding agents write most of the code. Both headline numbers come from the official toolkits' scoring code, run on held-out test videos.

## Parts of this project

- **C++ edge build.** The whole tracker in C++17 with the detector in ONNX Runtime on the CPU, no Python at run time.
  On all 90 validation sequences it gives the same answer as the Python tracker on every frame (73.65 vs 73.65 mSA,
  0 of 94,711 frames differ); full pipeline 3.8 fps on 6 CPU threads of an M5 Max, 8 fps detector at 672 px for
  -0.68 mSA. Validation split only. [cpp/README](https://github.com/ovbrav/thermal-drone-tracker/tree/main/cpp)
- **Camera detector front end.** A visible-light drone detector that runs in the browser:
  [model card](drone-detector.html), [live demo](https://huggingface.co/spaces/ovbrav/drone-detector).
- **Tracking console.** Multi-drone IDs, flight paths and zone alerts on video: [model card](drone-tracker.html).

## Reading the demo

The bar at the bottom is the presence score: a smoothed match score (detector confidence weighted by
motion, appearance and size agreement) that decides when to report "absent". It is not a probability
and can go slightly above 1, so the bar is capped and the number is not shown. The white tick is the
threshold for reporting a box.

## Honest limits

- The biggest losses are detector misses: 6,624 test frames where the drone was visible but reported
  absent, and 6,081 with the box on clutter.
- When the drone is really gone, a box is still drawn on 313 of every 1,000 such frames. A fix tried on
  validation did not help, so the test was not re-run.
- Fast motion is the weakest case on CST (39.0 mSA).

## Reproduce

`scripts/download.sh`, then the run queue in the [README](https://github.com/ovbrav/thermal-drone-tracker).
