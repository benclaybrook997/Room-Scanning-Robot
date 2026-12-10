import subprocess, sys, wave
import numpy as np

device = sys.argv[1] if len(sys.argv) > 1 else "default"
print(f"Recording 5 s from '{device}'. Say a sentence...")
subprocess.run(["arecord", "-D", device, "-f", "S16_LE", "-r", "16000", "-c", "1",
                "-d", "5", "-q", "mic_test.wav"], check=True)

with wave.open("mic_test.wav") as w:
    data = np.frombuffer(w.readframes(w.getnframes()), dtype=np.int16).astype(float)
rms, peak = np.sqrt((data ** 2).mean()), np.abs(data).max()
print(f"Length {len(data)/16000:.1f} s | RMS {rms:.0f} | Peak {peak:.0f} (max 32767)")
if peak < 500:
    print("Very quiet: the mic may be muted, or this is the wrong device")
elif peak > 32000:
    print("Clipping: lower the capture gain")
else:
    print("Level looks good")
