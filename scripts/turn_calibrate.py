import sys
from robot import Drive

d = Drive()
secs = float(sys.argv[1]) if len(sys.argv) > 1 else 1.0
duty = float(sys.argv[2]) if len(sys.argv) > 2 else d.cfg["duty"]
trials = []
try:
    while True:
        cmd = input(f"\nEnter = spin clockwise {secs}s at duty {duty} | s = save average | q = quit: ").strip().lower()
        if cmd == "q":
            break
        if cmd == "s":
            if trials:
                d.cfg["duty"], d.cfg["deg_per_sec"] = duty, sum(trials) / len(trials)
                d.save()
                print(f"Saved: duty {duty}, {d.cfg['deg_per_sec']:.1f} deg/s")
            break
        d.spin(+1, secs, duty)
        if input("Did it turn CLOCKWISE (to its right) as seen from above? y/n: ").strip().lower() == "n":
            d.cfg["turn_sign"] *= -1
            d.save()
            print("Flipped the turn direction. Run this script again.")
            break
        deg = float(input("How many degrees did it turn? "))
        trials.append(deg / secs)
        print(f"  {deg / secs:.1f} deg/s   (trials so far: min {min(trials):.1f}, max {max(trials):.1f})")
finally:
    d.close()
