import sys, time
import cv2
from usb_camera import open_usb_camera

cap = open_usb_camera()
for _ in range(10):                 # discard early frames while auto-exposure settles
    cap.read()
ok, frame = cap.read()
assert ok, "Camera opened but gave no frame"
print("Frame size:", frame.shape[1], "x", frame.shape[0])
cv2.imwrite("usb_snapshot.jpg", frame)
print("Saved usb_snapshot.jpg")

n, t0 = 0, time.time()
while time.time() - t0 < 3:
    ok, _ = cap.read()
    n += ok
print(f"Measured speed: {n / 3:.1f} fps")

if "--live" in sys.argv:
    print("Live view. Press Esc in the window to quit.")
    while True:
        ok, frame = cap.read()
        if not ok:
            break
        cv2.imshow("C270", frame)
        if cv2.waitKey(1) == 27:
            break
    cv2.destroyAllWindows()
cap.release()
