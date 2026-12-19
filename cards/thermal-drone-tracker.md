---
title: Thermal Counter-Drone Tracker
tagline: Tracks a drone a few pixels wide in thermal video, says "absent" when it leaves view, and re-acquires it.
repo: https://github.com/ovbrav/thermal-drone-tracker
media: thermal-drone-tracker
shelf: Flagship · Counter-drone tracking
---

## At a glance

| | |
|---|---|
| **Task** | Single-object tracking of small drones in thermal infrared video, including reporting when the drone is out of view |
| **Pipeline** | RF-DETR Large detector fine-tuned on Anti-UAV410 → tracker with a presence score and camera-motion compensation, tuned on the validation set only |
| **Metric** | Mean state accuracy (mSA): box overlap when the drone is visible, credit for saying "absent" when it isn't |
| **Trained on** | One Mac Studio (Apple GPU) |
| **License** | Code MIT. Datasets are for academic research only |

## Evaluation

| Test set | This project | Published baseline, re-scored with the official code |
|---|---|---|
| **Anti-UAV410 test** (120 videos) | **71.02 mSA** | SiamDT 68.19 (67.69 in its paper) |
| **CST Anti-UAV test** (60 videos), trained only on Anti-UAV410 | **43.07 mSA** | GlobalTrack 35.92, SiamDT 35.84 trained on CST; about 31 when trained on Anti-UAV410 only |

- Both numbers come from the official toolkits' own scoring code; the test set was run once, with
  settings frozen on validation.
- Ahead of SiamDT on all 10 Anti-UAV410 attributes (newer trackers don't publish per-attribute results), most on occlusion (+11.5) and background clutter (+7.2).
- A literature search (not exhaustive) found published Anti-UAV410 state accuracy up to 69.18
  (MCATrack, ICCV 2025; also DAFTrack 69.1, DLST 68.81). One paper, SiamDFF (IEEE TMM), prints 72.1
  on "UAV410" without stating the split or protocol, and its baselines score far below their standard
  numbers (GlobalTrack 60.1 vs 66.4), so it isn't comparable. Claim: above every published result found
  that uses the standard protocol (official split and toolkit), 1.84 above MCATrack's 69.18, not "state
  of the art". mSA is the toolkit's SA, averaged over sequences.
- CST with no CST training: trained only on the Anti-UAV410 train split, the detector never saw a CST
  frame and nothing was tuned on CST. The fairest comparison is the CST paper's own trackers trained on
  Anti-UAV410 only (30.95 and 30.96).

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

## Known failures and limits

- The biggest losses are detector misses: 6,624 test frames where the drone was visible but reported
  absent, and 6,081 with the box on clutter.
- When the drone is really gone, a box is still drawn on 313 of every 1,000 such frames. A fix tried on
  validation did not help, so the test was not re-run.
- Fast motion is the weakest case on CST (39.0 mSA).

## Reproduce

`scripts/download.sh`, then the run queue in the [README](https://github.com/ovbrav/thermal-drone-tracker).
