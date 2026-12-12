---
title: Acoustic Drone Detector
tagline: A 120k-parameter CNN that hears drones in one-second audio clips, running in the browser.
repo: https://github.com/ovbrav/drone-audio
demo: https://huggingface.co/spaces/ovbrav/drone-audio
media: drone-audio
shelf: Counter-drone stack
---

## At a glance

| | |
|---|---|
| **Task** | Binary audio classification: is a drone flying nearby? |
| **Model** | Small CNN, about 120k parameters, on 64-band log-mel spectrograms of 1 s windows at 16 kHz, loudness-normalised. Shipped version: v2 |
| **Runs on** | Browser (ONNX Runtime Web, with the audio features re-implemented in JavaScript and checked against Python) and CPU |
| **Trained on** | Mac Studio. The whole pipeline runs in about 6 minutes |
| **License** | Code MIT. See the data note below for the weights |

## What it's for

The "ears" of a small counter-drone sensing stack, next to the camera-based
[Drone Detector](drone-detector.html) and [Drone Tracker](drone-tracker.html). The repo includes a
note on how microphone and camera alerts could be fused.

**Not for:** unattended alarms. One microphone gives no direction or range, and false alarms are
still too frequent without a second sensor.

## Data

- **Drones and site background:** ITU ARIS Lab Acoustic Drone Dataset (Zenodo, CC BY 4.0), real
  outdoor flights from 5 m to about 2 km. Split by the dataset's own interval-disjoint splits, so
  whole flights are kept apart, and a test checks that no recording appears in two splits.
- **Hard negatives:** ESC-50, 50 everyday sound classes (CC BY-NC 3.0), used for training and testing,
  not redistributed.
- **Deliberately not used:** the popular "DroneAudioDataset", because its license forbids defense and
  security use.

## Evaluation (held-out)

674 one-second windows from 10 unseen drone flights, 150 windows of unseen site background, and
3,232 windows of ESC-50 fold 5.

| Model | Drone recall | Precision | False alarms, everyday sounds | False alarms, site background | Recall at 0 dB SNR |
|---|---|---|---|---|---|
| Baseline (logistic regression) | 96.9% | 96.3% | 0.5% | 5.3% | 24.3% |
| CNN v1 | 100.0% | 94.7% | 1.1% | 2.7% | 86.2% |
| **CNN v2 (shipped)** | **100.0%** | **90.2%** | **2.2%** | **0.7%** | **89.9%** |
| v2, 3 seeds (mean ± sd) | 100.0 ± 0.1% | 91.5 ± 1.9% | 1.9 ± 0.4% | 0.9 ± 0.8% | 84.7 ± 4.0% |

The CNN's advantage is noise: with the drone as loud as the background noise, it still finds 90% of
drone seconds against the baseline's 24%.

**The bug the demo caught.** v1 had partly learned "loud = drone": played 20 dB louder, the quiet site
background triggered it 77% of the time. The test set didn't show this because it was all recorded at
one volume. v2 normalises loudness first (1.3% at +20 dB), and a loudness check is now part of the
evaluation. The trade-off: slightly more false alarms on everyday sounds (2.2% vs 1.1%).

## Known failures and limits

- Worst false alarms: sea waves (12.5% of windows), car horns, mouse clicks, keyboard typing and
  engines (about 10% each).
- **One recording session, one site, one microphone.** Results on other hardware and places are
  unknown.
- **The noise test is synthetic**: drones mixed with recorded sounds, not recorded in real noisy scenes.
- Precision depends on the test mix. Where drones are rare, false alarms per hour matter more.
- Presence only: no direction, range or drone type.

## License and responsible use

Code MIT. The model was trained partly on ESC-50, which is licensed for **non-commercial** use, so
the released weights should be treated as non-commercial too. A commercial version would need to be
retrained without ESC-50.

## Reproduce

`bash scripts/run_all.sh` runs data prep, training, evaluation, the summary, the demo build and tests.
Details in the [README](https://github.com/ovbrav/drone-audio).
