import time
from robot import Drive

d = Drive()
try:
    for side, name, key in (("L", "LEFT", "left_sign"), ("R", "RIGHT", "right_sign")):
        input(f"\nPress Enter to run the {name} motor FORWARD for 1 s (wheels OFF the ground)...")
        d._set(side, +1, d.cfg["duty"])
        time.sleep(1.0)
        d.stop()
        ans = input(f"Did the {name} wheel spin FORWARD (the way that drives the robot ahead)? y / n / x (did not move): ").strip().lower()
        if ans == "n":
            d.cfg[key] *= -1
            print(f"  -> flipped {key}")
        elif ans == "x":
            print("  -> no movement: check the battery, the ENA/ENB jumpers (removed) and the wires on pins 29 / 32")
    d.save()
    print("\nSaved. Both wheels now agree on what 'forward' means.")
finally:
    d.close()
