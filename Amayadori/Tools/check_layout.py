"""Check plan geometry in centimetres without opening either editor."""
import json
import math
from pathlib import Path
from itertools import combinations

PLAN = Path(__file__).resolve().parents[1] / "Planning/layout.json"


def inside(point, rect, inset=0):
    x, y = point[:2]
    left, bottom, right, top = rect
    return left + inset <= x <= right - inset and bottom + inset <= y <= top - inset


def check(layout):
    margin = layout["clearance"]
    blocked = layout["obstacles_xyxy"]
    room = layout["floor_xyxy"]
    seat = layout["daybed"]
    x1, y1, x2, y2 = seat["cushion_xyxy"]
    dims = seat["usable_inches"]
    inches = (dims["length"], dims["depth"], dims["top_above_floor"])
    if layout["units"] != "cm" or inches != (76, 24, 19.5) or seat["faces"] != "+X":
        raise ValueError("Check the physical couch calibration")
    for measured, expected in zip((y2-y1, x2-x1, seat["top_cm"]), inches):
        if not math.isclose(measured, 2.54*expected, abs_tol=0.001):
            raise ValueError("Cushion size or height drifted")
    center = [(x1+x2)/2, (y1+y2)/2]
    home = layout["views"]["home"]
    if center != seat["center_xy"] or home["eye"][:2] != center or home["yaw"] != 0:
        raise ValueError("Home must be centered facing the main window")
    for point in ((x1,y1), (x2,y2)):
        if not inside(point, blocked["daybed"]):
            raise ValueError("Daybed collision misses a cushion corner")

    table = layout["coffee_table"]
    if not math.isclose(seat["top_cm"]-table["top_cm"], 5.08):
        raise ValueError("Check coffee table height")
    if any(abs(table["center_xy"][i]+sign*table["size_xy"][i]/2-blocked["coffee_table"][i+k])>.01
           for i in (0,1) for k,sign in ((0,-1),(2,1))):
        raise ValueError("Coffee table bounds mismatch")
    couch = layout["window_seat"]
    w = layout["views"]["window"]
    if not inside(w["eye"], couch["cushion_xyxy"], 18) or w["eye"][2]<=couch["top_cm"]:
        raise ValueError("Window seat lacks support")
    for name, rect in blocked.items():
        if not (inside(rect[:2], room) and inside(rect[2:], room)
                and rect[0] < rect[2] and rect[1] < rect[3]):
            raise ValueError(f"Invalid footprint for {name}")
    for (a, r), (b, s) in combinations(blocked.items(), 2):
        if min(r[2],s[2]) > max(r[0],s[0]) and min(r[3],s[3]) > max(r[1],s[1]):
            raise ValueError(f"Overlapping footprints: {a}, {b}")

    def floor(point):
        if not inside(point, room, margin):
            raise ValueError(f"Outside safe floor: {point}")
        for name, rect in blocked.items():
            if inside(point, rect, -margin):
                raise ValueError(f"Overlaps {name}: {point}")

    route = layout["walk_route_xy"]
    window = layout["window"]
    light = layout["forest"]["shelter_light_xyz"]
    for name, view in layout["views"].items():
        eye = view["eye"]
        if not 0 < eye[2] < layout["clear_height"]:
            raise ValueError(name)
        if "support" in view:
            rect = blocked[view["support"]]
            if view["support"] == "daybed":
                rect = seat["cushion_xyxy"]
                if eye[2] <= seat["top_cm"]:
                    raise ValueError(f"Eye below cushion: {name}")
            if not inside(eye, rect) or view["exit"] not in route:
                raise ValueError(f"Check support and exit for {name}")
            floor(view["exit"])
            t = (window["plane_x"] - eye[0]) / (light[0] - eye[0])
            for axis, span in [(1, "y_span"), (2, "z_span")]:
                hit = eye[axis] + t * (light[axis] - eye[axis])
                low, high = window[span]
                if not (0 < t < 1 and low < hit < high):
                    raise ValueError(f"Window blocks proposed exterior light from {name}")
        else:
            floor(eye)

    for a, b in zip(route, route[1:]):
        steps = max(1, math.ceil(math.dist(a, b)))
        for i in range(steps + 1):
            floor([start + (end-start)*i/steps for start, end in zip(a, b)])
    print("Daybed 193.04 x 60.96 cm, top 49.53 cm. Center and window rays OK.")
    print(len(layout["views"]), "views and", len(route)-1,
          "route segments checked at 1 cm or closer. Offline only.")


if __name__ == "__main__":
    check(json.loads(PLAN.read_text(encoding="utf8")))
