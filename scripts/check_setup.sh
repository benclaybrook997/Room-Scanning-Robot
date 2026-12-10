#!/bin/bash
echo "Python: $(which python3)"
echo "--- webcam ---";   ls /dev/v4l/by-id/ 2>/dev/null | grep -i C270 || echo "NOT FOUND"
echo "--- mic ---";      pactl list short sources | grep -v monitor | grep -i -E "c270|usb" || echo "NOT FOUND"
echo "--- speaker ---";  pactl list short sinks | grep -i bluez || echo "NOT CONNECTED (pair it in Settings > Bluetooth)"
echo "--- packages ---"
python3 -c "import numpy, cv2, torch, whisper, piper; print('numpy', numpy.__version__, '| cv2', cv2.__version__, '| cuda', torch.cuda.is_available())"
