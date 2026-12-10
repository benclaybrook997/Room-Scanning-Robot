import re, warnings
import Jetson.GPIO as GPIO
from robot import LEFT, RIGHT

GPIO.setmode(GPIO.BOARD)
cmds = []
for p in [LEFT["en"], LEFT["a"], LEFT["b"], RIGHT["en"], RIGHT["a"], RIGHT["b"]]:
    with warnings.catch_warnings(record=True) as caught:
        warnings.simplefilter("always")
        GPIO.setup(p, GPIO.OUT, initial=GPIO.LOW)
    for w in caught:
        for c in re.findall(r"sudo busybox devmem 0x[0-9A-Fa-f]+ w 0x[0-9A-Fa-f]+", str(w.message)):
            if c not in cmds:
                cmds.append(c)
GPIO.cleanup()

if cmds:
    with open("pinmux_fix.sh", "w") as f:
        f.write("#!/bin/bash\n" + "\n".join(cmds) + "\n")
    print("Found these fixes (saved to pinmux_fix.sh):")
    print("\n".join(cmds))
    print("\nNow run:  bash pinmux_fix.sh")
else:
    print("No pinmux problems found. All pins are ready.")
