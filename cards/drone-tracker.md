---
title: Drone tracking console
tagline: A mini counter-drone console that tracks every drone with its own ID and raises zone alerts.
repo: https://github.com/ovbrav/drone-tracker
media: drone-tracker
shelf: Part of flagship 1 · Counter-drone tracking
caption: Each drone keeps its own ID, with flight paths and zone alerts. No sound.
alt: Tracking console with drones, their IDs and flight paths.
---

## At a glance

| | |
|---|---|
| **Task** | Multi-object tracking of drones in video, with speed, heading and zone alerts |
| **Pipeline** | [Drone Detector](drone-detector.html) v2 (the detector's shipped version is now v3) → ByteTrack (Kalman filter + two-stage matching), tuned for small drones → analytics → console renderer |
| **Output** | Annotated video plus `events.jsonl` (alerts), `tracks.csv` (every box per frame), `summary.json` |
| **Speed** | 33-44 FPS at 640 px, 13 FPS at 1280 px on a 4-core cloud CPU. The tracker itself costs under 1.5 ms per frame |
| **License** | AGPL-3.0 (Ultralytics) |

## What it's for

Showing how a detector becomes a usable sensor: stable IDs, flight paths, and alerts like ENTER,
LOITER and APPROACH for restricted and warning zones.

**Not for:** real airspace protection. It inherits every limit of the detector and has only been
tested on a handful of public clips plus synthetic video.

## Evaluation

**ID stability on synthetic ground truth.** Real drone videos with a true ID on every drone in every
frame are rare, so the project includes a generator: real drone cut-outs flown over real sky plates, with crossing
paths, camera pan, noise and JPEG artifacts. 12 test videos, 3,600 frames, 42 drones. Settings were
tuned on 12 *different* videos.

| Tracker (detector at 1280 px) | IDF1 | ID switches | IDs per real drone (ideal 1.0) |
|---|---|---|---|
| ByteTrack, default | 58.0% | 72 | 2.62 |
| BoT-SORT, default | 59.0% | 69 | 2.52 |
| **ByteTrack, tuned (shipped)** | **71.0%** | **19** | **1.33** |

**Real footage** (Wikimedia Commons clips):

| Clip | Drones | IDs given | Frames tracked |
|---|---|---|---|
| One drone against clouds, handheld | 1 | 1 | 100% |
| Four small drones indoors, 1280 px input | 4 | 4 | 98% |
| Same shot at 640 px input | 4 | 0 | 0% |
| No drone, a hawk attacks the camera | 0 | 0 false tracks | n/a |

## Honest limits

- **Detector recall is the ceiling.** On the synthetic test only 63% of drone boxes are found; tracking
  can't recover a drone the detector never sees.
- **Drones seen from above** against forest and fields: 0% found.
- **Tiny drones need 1280 px input**, which costs about 3x the compute.
- **Zones are in screen space**, so they move if the camera pans.
- **Speed in m/s is an estimate** that assumes a 0.35 m drone width. Pixel speed and heading are exact.
- The synthetic benchmark uses 13 drone cut-outs from a few clips, so it says little about drone types it has never seen.
- Speed was measured on a cloud CPU; Mac numbers are not measured yet.

## License and responsible use

AGPL-3.0, inherited from Ultralytics YOLO. Videos from Wikimedia Commons under CC BY 3.0, CC BY-SA 3.0
and public domain, credited per file in [CREDITS.md](https://github.com/ovbrav/drone-tracker/blob/main/CREDITS.md).
Clips are downloaded by a script, not stored in the repo.

## Reproduce

Commands are in the [README](https://github.com/ovbrav/drone-tracker). 24 tests run in CI.
