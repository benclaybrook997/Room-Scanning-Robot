# Room-Scanning Robot

**A Jetson Orin Nano robot that sweeps a room, counts the people in it, and answers spoken questions about what it saw, all on-device with no internet.**

![Robot scanning a room](docs/media/hero.gif)
*The robot turns through four stops, counts at each one, then announces the total.*

Developed by [Member 1], [Member 2], [Member 3], and [Member 4] as the final project for
ME/EE 5990: Edge AI and Robotics, University of Vermont, Fall 2026.
Instructor: Dr. Alireza Fath.

## Team & Contributions

| Name | Main role | Link |
|---|---|---|
| [Member 1] | [e.g., perception and counting] | [GitHub/LinkedIn] |
| [Member 2] | [e.g., motors and mechanical design] | [GitHub/LinkedIn] |
| [Member 3] | [e.g., speech and conversation] | [GitHub/LinkedIn] |
| [Member 4] | [e.g., testing and documentation] | [GitHub/LinkedIn] |

## Table of Contents

1. [Overview & Motivation](#overview--motivation)
2. [Demo](#demo)
3. [System Architecture](#system-architecture)
4. [Hardware](#hardware)
5. [Software & Libraries](#software--libraries)
6. [Installation](#installation)
7. [Usage](#usage)
8. [Technical Approach](#technical-approach)
9. [Results & Evaluation](#results--evaluation)
10. [Limitations, Ethics & Future Work](#limitations-ethics--future-work)
11. [Repository Structure](#repository-structure)
12. [Acknowledgments & References](#acknowledgments--references)
13. [AI-Use Disclosure](#ai-use-disclosure)
14. [License](#license)
15. [Citation](#citation)

## Overview & Motivation

Knowing how many people are in a room usually means counting by hand, and a fixed camera only sees one angle. This robot turns itself through about 180 degrees, counts the people it sees at four stops, merges the views so nobody is counted twice, and then answers questions by voice ("How many people are here?", "Is the number even or odd?", "When did you last scan?").

Everything runs on the Jetson: no cloud, no saved video, no saved audio. Only the people counts are kept.

**Key features**
- 4-stop sweep over about 180 degrees, with overlap-aware merging of views
- Person detection with a YOLO26n TensorRT FP16 engine
- Offline speech recognition (Whisper) and offline voice (Piper)
- Rule-based question understanding with follow-ups ("and earlier?")
- Privacy by design: counts only, no identification, recordings deleted after transcription

**Course modules integrated:** vision deep neural networks, autonomous robotics, natural language / conversational AI, and diversity, ethics and security (privacy).

## Demo

![Scan sweep](docs/media/demo_scan.gif)
*Sweep and count: the robot stops, counts, turns, and repeats.*

![Spoken question and answer](docs/media/demo_qa.gif)
*Asking "How many people are in the room?" and hearing the answer.*

Full demo video: [link to YouTube unlisted / Stream]

![Detections on the live view](docs/media/results_detection.png)
*Live view with person detections and the per-view count.*

## System Architecture

```mermaid
flowchart LR
  subgraph Scan
    CAM[Webcam] --> YOLO[YOLO26n TensorRT] --> MERGE[Merge views by bearing] --> COUNT[(People count)]
  end
  subgraph Ask
    MIC[Microphone] --> STT[Whisper base.en] --> INTENT[Intent rules] --> TTS[Piper voice] --> SPK[Speaker]
  end
  subgraph Move
    DRV[L298N + 2 DC motors] --> TURN[Turn, stop, count x4]
  end
  TURN --> CAM
  COUNT --> INTENT
```
*Data flow: sensors, models, decisions, actuation. No ROS 2 is used; modules are plain Python.*

## Hardware

![Robot](docs/media/robot.jpg)
*The robot: Jetson Orin Nano, webcam, L298N driver, two motors, battery and speaker.*

| Part | Notes |
|---|---|
| NVIDIA Jetson Orin Nano developer kit | JetPack 7.2 |
| Logitech C270 HD webcam | Video and microphone (USB) |
| Chassis, two DC motors, wheels with tires | [model / link] |
| L298N dual H-bridge driver | Both enable jumpers removed |
| External motor battery | [voltage / type] |
| Speaker | JBL Clip 3 (Bluetooth) or a USB speaker |
| Jumper wires | |

**Wiring (Jetson board pin numbers):**

| Function | Jetson pin | L298N |
|---|---|---|
| Left enable | 29 | ENA |
| Left direction | 31, 37 | IN1, IN2 |
| Right enable | 32 | ENB |
| Right direction | 15, 33 | IN3, IN4 |
| Ground | 6 | GND (also battery negative) |

Motors on OUT1/OUT2 and OUT3/OUT4; battery positive on VIN/+12V. Pins 15, 31, 33 and 37 need a pinmux fix after every boot (`scripts/pinmux_fix.sh`). Camera mount / CAD files: [link or `hardware/`].

## Software & Libraries

| Library / Framework | Version | Purpose |
|---|---|---|
| JetPack (L4T) | 7.2 (R39.2) | Jetson OS, CUDA, TensorRT |
| Ubuntu | 24.04 | Operating system |
| Python | 3.12.3 | Language (venv with system packages) |
| PyTorch / torchvision | 2.15.0 / 0.29.2 (cu130) | Model inference, Whisper |
| Ultralytics | 8.4.204 | YOLO26n detection and export |
| TensorRT | 10.16.x | FP16 engine for the detector |
| OpenCV | 4.6.0 (Ubuntu `python3-opencv`) | Camera capture, drawing |
| NumPy | 1.26.4 (pinned) | Arrays (NumPy 2 breaks the system OpenCV) |
| openai-whisper | [version] | Speech to text (`base.en`) |
| piper-tts | [version] | Text to speech (`en_US-lessac-medium`) |
| Jetson.GPIO | [version] | Motor driver pins |
| ipywidgets / JupyterLab | 8.1.9 / [version] | Notebook and live video |

Dependencies are in [`requirements.txt`](requirements.txt); exact versions of everything on the test machine are in [`docs/versions.txt`](docs/versions.txt).

## Installation

From a Jetson flashed with JetPack 7.2 (SDK Manager):

```bash
# 1. System packages
sudo apt update
sudo apt install -y git python3-venv python3-pip python3-opencv pulseaudio-utils v4l-utils busybox

# 2. Environment (system packages stay visible: JetPack's OpenCV, TensorRT, Jetson.GPIO)
python3 -m venv --system-site-packages ~/yolo-env
source ~/yolo-env/bin/activate
pip install -U pip

# 3. Get the code
git clone https://github.com/<your-team>/room-scanning-robot.git
cd room-scanning-robot

# 4. Python packages. Torch must come from the CUDA 13 index on JetPack 7.2.
pip install ultralytics openai-whisper piper-tts jupyterlab ipykernel ipywidgets "numpy==1.26.4"
pip install torch torchvision --index-url https://download.pytorch.org/whl/cu130
pip uninstall -y opencv-python opencv-python-headless    # keep the system OpenCV (it has GStreamer/V4L2 support)
python -m ipykernel install --user --name yolo-env --display-name "Python (yolo-env)"

# 5. Detector: download the pretrained weights and build the TensorRT engine (about 13 minutes, once)
mkdir -p models && cd models
yolo export model=yolo26n.pt format=engine half=True
cd ..

# 6. Voice for text to speech
python3 -m piper.download_voices en_US-lessac-medium --data-dir src/voices
```

The engine is tied to the Jetson and TensorRT version it was built on, so rebuild it after any JetPack update. Model weights are not stored in this repository.

**Wiring and calibration (once, with the wheels off the ground):**
```bash
export PYTHONPATH=$PWD/src
bash scripts/pinmux_fix.sh                          # after every boot
python3 scripts/motor_check.py                      # confirm both wheels agree on "forward"
python3 scripts/turn_calibrate.py 1.0 60            # measure degrees per second, press s to save
```

## Usage

```bash
source ~/yolo-env/bin/activate
cd room-scanning-robot
export PYTHONPATH=$PWD/src
bash scripts/pinmux_fix.sh                          # motor pins, after every boot
./scripts/connect_speaker.sh <speaker MAC address>  # Bluetooth only; skip for a USB speaker
jupyter lab
```
Open `notebooks/robot_demo.ipynb`, choose the **Python (yolo-env)** kernel, and run the cells in order: setup, conversation, scan, main flow. Point the robot at the left side of the room first. The robot announces the scan, sweeps, says the count, and then waits for a keypress before each question. Type `q` to quit.

**Stop safely:** press the Stop button in the notebook (the motors brake and release), and switch off the motor battery.

Test pieces on their own: `python3 scripts/chat_test.py` (questions, no hardware), `python3 scripts/scan_selftest.py` (counting logic simulation), `python3 scripts/intent_tests.py` (question-understanding accuracy).

**Known issues:** see the troubleshooting list below.
- NumPy 2 breaks OpenCV: `pip install "numpy==1.26.4"`.
- Motors silent after reboot: run `bash scripts/pinmux_fix.sh`.
- No camera, mic or speaker over SSH: the audio and device access works best with a desktop session (turn on automatic login).
- "Device or resource busy" on GPIO: a notebook kernel still holds the pins; restart the kernel.

## Technical Approach

**Detection.** Pretrained YOLO26n (COCO), person class only, no custom training and no custom dataset. Exported to ONNX and then to a 7.3 MB TensorRT FP16 engine (export about 763 s on the Orin Nano). Webcam 1280x720 at a measured 15.3 fps.

**Scanning.** Four stops over about 180 degrees. The field of view is estimated at 52 degrees ([confirm by measurement]), so the robot turns (180 - 52) / 3 = about 43 degrees between stops. At each stop it holds still for 1 s, runs the detector on 10 frames, and keeps the frame with the median count.

**Counting without double counts.** Each detection becomes a bearing: the robot's heading plus (x - 0.5) times the field of view. Detections within 6 degrees of a person seen at an earlier stop are treated as the same person; detections in the same view are always different people. Logic: `src/scan.py`, tested by `scripts/scan_selftest.py`.

**Motion.** L298N driver with software PWM (100 Hz) on the enable pins, because Jetson.GPIO provides PWM only on hardware PWM pins. Timed turns using a calibrated degrees-per-second value, followed by a short active brake. No encoders, so heading drifts over many scans.

**Conversation.** Whisper `base.en` on the GPU (recording stops when you stop talking), rule-based intents (count, presence, parity, last scan, comparison, privacy, help, repeat, greeting) with follow-up handling, and a Piper voice kept loaded in memory.

**Alternatives we tried or rejected:** Docker (the Jetson PyTorch image has no TensorRT support on JetPack 7.2); faster-whisper (aarch64 wheels are CPU-only); the CSI IMX219 camera (replaced by a USB webcam for its microphone); hardware PWM (only available on pin 33).

## Results & Evaluation

Measured on the Jetson Orin Nano. Targets are from our Milestone 1 plan.

| Metric | Target (M1) | Measured |
|---|---|---|
| People count matches the true count | [target] | [__ of __ scans] |
| Questions understood (paraphrased set) | [target] | [__ %] |
| Speech transcribed correctly | [target] | [__ %] |
| Delay from end of question to start of answer | [target] | [__ s] |
| Full 180 degree scan time | [target] | [__ s] |
| Webcam frame rate | n/a | 15.3 fps |
| TensorRT engine size / export time | n/a | 7.3 MB / 763 s |

![Results](docs/media/results_plot.png)
*[Caption: describe the results figure, for example counted versus true people per scan.]*

## Limitations, Ethics & Future Work

**Limitations.** The robot counts only what the camera sees during the sweep. Overlapping or partly hidden people can be missed, and the detector is less reliable at the edges of the frame. Timed turns drift because there are no encoders. Question understanding is rule-based, so unusual phrasing gets "I can only answer questions about the people in the room."

**Ethics and privacy (Module 3).** All processing is on the device; nothing is sent over a network. Camera frames are shown live and never saved, the voice recording is deleted right after transcription, and the robot counts people without identifying them. We have not yet tested detection across lighting conditions or demographics, so we cannot claim it performs equally for everyone. Safety: the motor code caps any single spin at 4 s, brakes after every turn, and the battery has a manual switch.

**Future work.** Camera-based turn correction (visual odometry), a wake word instead of a keypress, "who is on my left?" answers using the stored bearings, a bias and robustness evaluation, and an optional small on-device language model.

## Repository Structure

```
room-scanning-robot/
├── README.md
├── LICENSE
├── requirements.txt
├── src/                 # robot.py, scan.py, speech.py, answers.py, usb_camera.py
├── scripts/             # setup, calibration and test scripts, pinmux and Bluetooth helpers
├── notebooks/           # robot_demo.ipynb (main demo)
├── models/              # TensorRT engine goes here (not committed)
├── hardware/            # wiring notes, CAD / 3D-print files
└── docs/
    ├── media/           # GIFs, photos, figures
    └── versions.txt     # exact versions on the test machine
```

## Acknowledgments & References

- [Ultralytics YOLO](https://github.com/ultralytics/ultralytics), detection, training and export tooling (AGPL-3.0).
- [OpenAI Whisper](https://github.com/openai/whisper) and Radford et al., "Robust Speech Recognition via Large-Scale Weak Supervision" ([arXiv:2212.04356](https://arxiv.org/abs/2212.04356)).
- [Piper](https://github.com/OHF-Voice/piper1-gpl), neural text to speech (GPL-3.0).
- [NVIDIA Jetson.GPIO](https://github.com/NVIDIA/jetson-gpio), [TensorRT](https://developer.nvidia.com/tensorrt), JetPack, and the NVIDIA Teaching Kit materials used in ME/EE 5990.
- [OpenCV](https://opencv.org/), [PyTorch](https://pytorch.org/), PipeWire / WirePlumber.
- README structure modeled on [LeGO-LOAM](https://github.com/robustfieldautonomylab/Lego-loam).

## AI-Use Disclosure

We used Claude (Anthropic) as a coding and documentation assistant for: the setup and troubleshooting steps for JetPack 7.2, the scanning and view-merging logic, the motor driver and calibration scripts, the speech and conversation modules, the test scripts, and drafting this README and our slides. [Edit to match who used what.] Every AI-assisted file was run and tested on the robot and reviewed by the team before inclusion. Flowcharts of the AI-assisted code:

**Scan loop (`scan_room`)**
```mermaid
flowchart TD
  A[Start scan] --> B[Hold still 1 s]
  B --> C[Detect people in 10 frames]
  C --> D[Keep the median-count frame]
  D --> E{Last stop?}
  E -- no --> F[Turn about 43 degrees clockwise] --> B
  E -- yes --> G[Turn back to the start heading]
  G --> H[Merge views by bearing]
  H --> I[Return unique count]
```

**View merging (`merge_views`)**
```mermaid
flowchart TD
  A[For each stop] --> B[For each detection in the view]
  B --> C[Bearing = heading + x offset times field of view]
  C --> D{Within 6 degrees of a person from an earlier stop?}
  D -- yes --> E[Same person, do not add]
  D -- no --> F[New person]
  E --> G[Next detection]
  F --> G
```

**Question and answer (`ask_once`)**
```mermaid
flowchart TD
  A[Record until silence] --> B[Whisper transcribes]
  B --> C[Delete the recording]
  C --> D{Any text?}
  D -- no --> E[Say: sorry, I did not catch that]
  D -- yes --> F[Match the question to an intent]
  F --> G{Needs a scan?}
  G -- yes --> H[Run scan_room and update the count]
  G -- no --> I[Build the answer from the stored count]
  H --> J[Piper speaks the answer]
  I --> J
```

## License

Released under the **GNU Affero General Public License v3.0** (see [LICENSE](LICENSE)). This project builds on Ultralytics YOLO (AGPL-3.0) and Piper (GPL-3.0), so we release the whole project under a compatible copyleft license.

## Citation

If you use this project, please cite it as:

```
[Member 1], [Member 2], [Member 3], [Member 4]. Room-Scanning Robot. ME/EE 5990: Edge AI and Robotics,
University of Vermont, Fall 2026. https://github.com/<your-team>/room-scanning-robot
```
