"""Compare manually picked heights in turnaround panels, using the first as master."""
import json
import math
import sys


def compare(data):
    tolerance = float(data["tolerance"])
    views = data["views"]
    if not 0 <= tolerance < 1 or len(views) < 2:
        raise ValueError("Supply two or more views and a tolerance in [0,1)")
    master = None
    review = False
    for name, points in views.items():
        top, floor = points["top"], points["floor"]
        if not all(map(math.isfinite, points.values())) or floor <= top:
            raise ValueError(f"Invalid coordinates for {name}")
        heights = {k: (v-top)/(floor-top) for k, v in points.items()
                   if k not in ("top", "floor")}
        if any(v < 0 or v > 1 for v in heights.values()):
            raise ValueError(f"Landmark outside {name}")
        if master is None:
            master = heights
            continue
        shared = sorted(master.keys() & heights.keys())
        if len(shared) < 3:
            print(name, "REVIEW fewer than three shared landmarks")
            review = True
        for key in shared:
            delta = heights[key] - master[key]
            flag = abs(delta) > tolerance + 1e-12
            print(name, key, f"{delta:+.2%}", "REVIEW" if flag else "OK")
            review |= flag
    return int(review)


if __name__ == "__main__":
    with open(sys.argv[1], encoding="utf8") as source:
        sys.exit(compare(json.load(source)))
