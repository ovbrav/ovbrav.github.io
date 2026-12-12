---
title: drone-synth
tagline: A Blender pipeline that renders labeled synthetic drone images, and an honest test of whether they help.
repo: https://github.com/ovbrav/drone-synth
media: drone-synth
shelf: Counter-drone stack
---

## At a glance

| | |
|---|---|
| **Task** | Generate labeled training data, then measure its effect on a real detector |
| **Tools** | Blender 5.3 (EEVEE) scripted in Python, Pillow/numpy compositing, the [Drone Detector](drone-detector.html) training code |
| **Output** | YOLO-format images with exact bounding boxes, no hand labeling |
| **Speed** | 5,000 scenes in about 7 minutes on an M5 Max |
| **License** | Code MIT. Models trained with it inherit Ultralytics' AGPL-3.0 |

## What it's for

Answering one question: **does cheap synthetic data make a real drone detector better?** Especially
on tiny far-away drones and false alarms on birds and planes.

**Not for:** replacing real data. The drones are built from simple shapes, not detailed 3D models.

## How it works

1. Random scenes in Blender: procedurally assembled quad, hexa and octocopters and fixed-wing UAVs in
   eight colour schemes; physical sky or overcast light; random lens (16-135 mm) and camera angle;
   drones sized log-uniformly from 5 to 300 px; birds, airliners, light planes, balloons and kites as
   unlabeled decoys. 12% of scenes have no drone.
2. Exact labels: every mesh vertex is projected into the camera, then the box is tightened to the
   visible pixels.
3. Composite onto procedural skies or crops of real drone-free training photos, then degrade with blur,
   noise, white-balance shifts and JPEG compression.
4. Train and score with the detector's own code, so numbers are directly comparable.

## Evaluation (held-out)

Every model is scored on the same real test set: 8,349 Seraphim test images and 1,050 drone-free COCO
photos. Synthetic images are only ever used for training.

| Model | Recall | mAP50-95 | False alarms |
|---|---|---|---|
| Synthetic only, 0 real images | 37.7% | 22.6% | 45.8% |
| 1,000 real | 83.9% | 53.6% | 21.2% |
| **1,000 real + 5,000 synthetic** | 77.6% | 50.0% | **10.9%** |
| v2 + 10 more epochs (control) | 92.8% | 67.3% | 4.5% |
| v2 + 10 more epochs + synthetic | 92.5% | 67.0% | 4.1% |

**Findings.**
- With scarce real data, synthetic images **halved false alarms** (21.2% to 10.9%) but cost 6 points
  of recall.
- With all ~22,000 real images, synthetic data made **no measurable difference**.
- The fair control (same extra training, no synthetic data) beat the shipped v2 detector on everything.
  Without it I would have credited that gain to synthetic data. It became Drone Detector v3.

## Known failures and limits

- Synthetic-only training finds 73% of small real drones but few large ones: up close, box-and-cylinder
  drones don't look like a real DJI.
- About 12% of tiny drones vanished after blur and noise; labeling them taught the model to fire at
  empty sky. The compositor now erases drones that no longer change the image.
- Synthetic kites (geometry written by a local Qwen model, then checked) did not reduce false alarms
  on real kites.
- With 350 photos per false-alarm category, one point is about 4 photos, so small differences are noise.
- Real backgrounds come from the same dataset family as the test set (training split only).

## License and responsible use

Code MIT. Training goes through Ultralytics YOLO (AGPL-3.0). Backgrounds and test images from the
Seraphim dataset (CC BY 4.0) and COCO 2017.

## Reproduce

Needs Blender 4.2+ and a checkout of drone-detector with its data. Commands are in the
[README](https://github.com/ovbrav/drone-synth#run-it).
