import random
from scan import merge_views

HFOV, SWEEP, STOPS = 52, 180, 4
STEP = (SWEEP - HFOV) / (STOPS - 1)

def simulate(turn_error, n_people):
    people = [random.uniform(-HFOV / 2 + 2, SWEEP - HFOV / 2 - 2) for _ in range(n_people)]
    views, headings = [], []
    for i in range(STOPS):
        nominal = i * STEP
        actual = nominal + random.gauss(0, turn_error)     # the robot never turns exactly
        views.append([0.5 + (p - actual) / HFOV for p in people if abs(p - actual) < HFOV / 2])
        headings.append(nominal)                            # but the code only knows the commanded angle
    return n_people, len(merge_views(views, headings, HFOV))

for err in (0, 3, 6, 10):
    exact = miss = 0
    for _ in range(2000):
        truth, got = simulate(err, 4)
        exact += truth == got
        miss += abs(truth - got)
    print(f"turn error +/-{err} deg: exactly right {100 * exact / 2000:.0f}% | average miss {miss / 2000:.2f} people")
