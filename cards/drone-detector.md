---
title: Drone detector
tagline: A small YOLO model that finds drones in photos and video, running in the browser.
repo: https://github.com/ovbrav/drone-detector
demo: https://huggingface.co/spaces/ovbrav/drone-detector
media: drone-detector
shelf: Part of flagship 1 · Counter-drone tracking
caption: The detector on drone photos and video in the browser. No sound.
alt: Browser demo of the drone detector with boxes on drones.
---

## At a glance

| | |
|---|---|
| **Task** | Object detection, one class: "drone" |
| **Model** | YOLO26n (nano size, 5.5 MB) fine-tuned from COCO weights. Shipped version: v3 |
| **Input** | RGB image or video frame, resized to 640 x 640 |
| **Runs on** | Browser (ONNX Runtime Web), CPU, Apple GPU, Core ML. 4.5 ms per image as Core ML INT8 on an M5 Max |
| **Trained on** | Mac Studio (M5 Max). v1 161 min, v2 34 min, v3 56 min |
| **License** | AGPL-3.0, because it is built on Ultralytics YOLO (see below) |

## What it's for

A learning project and public demo of drone detection in daytime, visible-light imagery. It is
also the detector that [Drone Tracker](drone-tracker.html) runs on video.

**Not for:** any safety, security or enforcement decision. It has never been tested at night, on
thermal cameras, or against every kind of lookalike, and it still raises false alarms.

## Data

- **Training and test images:** [Seraphim Drone Detection Dataset](https://huggingface.co/datasets/lgrzybowski/seraphim-drone-detection-dataset)
  (CC BY 4.0), 83,000 images pooled from 23 public datasets. I sampled 20,000 for training and 2,000
  for validation with a fixed seed. The official 8,349-image test split was never used for training
  or choosing settings.
- **Drone-free photos:** birds, airplanes and kites from COCO 2017. 2,100 were mixed into training
  as background images (v2 and v3). A separate 1,050 (350 per category) are only used for testing,
  and the code checks that no file is in both sets.

## Evaluation (held-out)

Default confidence 0.25, on images never used for training or tuning.

| | v1 | v2 | **v3 (shipped)** |
|---|---|---|---|
| Precision | 95.5% | 95.1% | **95.5%** |
| Recall | 93.5% | 90.1% | **92.8%** |
| Recall, small drones (under 32 px) | 92.2% | 89.9% | **91.7%** |
| mAP50 / mAP50-95 | 96.0% / 67.5% | 94.7% / 63.6% | **95.8% / 67.3%** |
| False alarms on 1,050 drone-free photos | 68.7% | 18.8% | **4.5%** |

**External test: it does not hold up on lookalikes from another source.** On outside video from another team
([Svanström et al.](https://github.com/ovbrav/drone-detector/blob/main/data/EXTERNAL.md)), v3 finds 86% of the
drones (loose box match, IoU 0.1; only 16% at the usual IoU 0.5), but raises a false alarm on **75% of 5,447
frames of airplanes, birds and helicopters**. The 4.5% above holds only for photos like the ones it was trained on.

**What changed between versions.** v1 had only ever seen images with drones in them and called 69%
of bird, plane and kite photos a drone. Adding drone-free photos to training (v2) cut that to 19%.
v3 is v2 trained 10 more epochs on the same data: early stopping had ended v2 too soon. I found this
by running a proper control for my [synthetic data experiment](https://github.com/ovbrav/drone-synth).

**Leakage check.** Many dataset images are neighbouring frames of the same video. 9% of test images
have a near-copy in training (perceptual hash). Without them, v3 scores 95.4% precision and 92.7%
recall, so leakage is not inflating the numbers. 40 drone-free test photos hash-matched training
skies; with those left out, v3's false-alarm rate is 4.0%.

## Honest limits

- **Airliners seen from below** are the most common false alarm, likely because the dataset includes
  fixed-wing military UAVs that look like small planes.
- **Tiny drones** over busy backgrounds are missed most often.
- **Drones seen from above** against fields or forest are essentially never found (measured in
  [Drone Tracker](drone-tracker.html)): the training data is almost all drones against sky.
- **Some label boxes are loose or off**, which caps mAP50-95 and scores some correct boxes as errors.
- Daytime, visible-light only. No night, thermal or radar data.
- The demo animation was recorded with v2, so its on-screen text quotes v2's 19% false-alarm rate.

## License and responsible use

- **Ultralytics YOLO is AGPL-3.0**, so this repository and the model weights are AGPL-3.0 too. Anyone
  who serves a modified version over a network must share their source. That is fine for an open
  demo but rules it out for most commercial or defense products. I also trained a license-clean
  Apache-2.0 version (RF-DETR Small) on the same images: better on the main test (97.3% precision, 96.4% recall,
  0.7% false alarms), no better on the external one (78% false alarms), and slower, so v3 stays in the demo.
- Data credits: Seraphim dataset (CC BY 4.0); COCO photos under their Flickr licenses, with only
  CC BY and CC BY-SA photos shown in the repo.
- Scope: detection only, on public data.

## Reproduce

The full commands are in the [README](https://github.com/ovbrav/drone-detector#run-it-yourself).
About 9 GB of data and roughly 3 hours on an M5 Max for v1. 39 tests run in CI, including a
1-epoch training run on fake data.
