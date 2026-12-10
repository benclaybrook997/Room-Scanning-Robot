def merge_views(views, headings, hfov, merge_deg=6.0, edge=0.03):
    """views[i]    = normalized x-centers (0 = left edge, 1 = right edge) of the people seen at stop i
       headings[i] = robot heading at stop i in degrees (clockwise from the start)
       Returns the bearings (degrees) of the unique people found."""
    people = []
    for cx_list, heading in zip(views, headings):
        taken, new = set(), []
        for cx in cx_list:
            if cx < edge or cx > 1 - edge:        # sliver at the image edge: the next view sees them better
                continue
            b = heading + (cx - 0.5) * hfov       # where this person is, relative to the start heading
            best, best_d = None, merge_deg
            for j, p in enumerate(people):        # same person already seen at an earlier stop?
                if j not in taken and abs(p - b) <= best_d:
                    best, best_d = j, abs(p - b)
            if best is None:
                new.append(b)
            else:
                taken.add(best)
        people.extend(new)                        # people in the same view are always different people
    return people
