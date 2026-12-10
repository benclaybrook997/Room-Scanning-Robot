import os
import cv2

_SYS = "/sys/class/video4linux"

def find_usb_camera(name_hint="C270"):
    """Return the number N of /dev/videoN for the webcam's capture node (the one with index 0)."""
    seen = []
    for dev in sorted(os.listdir(_SYS)):
        try:
            name = open(f"{_SYS}/{dev}/name").read().strip()
            idx = open(f"{_SYS}/{dev}/index").read().strip()
        except OSError:
            continue
        seen.append(f"{dev}: {name}")
        if name_hint.lower() in name.lower() and idx == "0":
            return int(dev.replace("video", ""))
    raise RuntimeError(f"No camera matching '{name_hint}'. Cameras seen: {seen or 'none'}")

def open_usb_camera(name_hint="C270", w=1280, h=720, fps=30):
    n = find_usb_camera(name_hint)
    cap = cv2.VideoCapture(n, cv2.CAP_V4L2)
    cap.set(cv2.CAP_PROP_FOURCC, cv2.VideoWriter_fourcc(*"MJPG"))  # MJPG gives the best frame rate
    cap.set(cv2.CAP_PROP_FRAME_WIDTH, w)
    cap.set(cv2.CAP_PROP_FRAME_HEIGHT, h)
    cap.set(cv2.CAP_PROP_FPS, fps)
    cap.set(cv2.CAP_PROP_BUFFERSIZE, 1)
    if not cap.isOpened():
        raise RuntimeError(f"Could not open /dev/video{n}")
    return cap
