"""Single-record example for independent implementations. No images, labels or network."""
import json
import math
import sys
from pathlib import Path
from sfb_eval.reference import dev_predictions

BASE = Path(__file__).resolve().parent


def predict(row):
    areas = row["box_areas"]
    first = row["first_yes"]
    travel = row["odometry_m"]
    if not areas or len(areas) != len(travel) or any(
        type(v) not in (float, int) or not math.isfinite(v) or v < 0 for v in areas + travel
    ) or any(a > b for a, b in zip(travel, travel[1:])):
        raise ValueError("Provide aligned box areas and cumulative distances")
    if first is not None and (type(first) is not int or not 0 <= first < len(areas)):
        raise ValueError("first_yes is null or a zero-based index")
    cfg = json.loads((BASE / "config/fusion.json").read_bytes())
    b4 = json.loads((BASE / "config/b4.json").read_bytes())
    radius = {"mars": 20, "moon": 20, "cabin": 2}[row["world"]]
    if row["radius_m"] != radius:
        raise ValueError("Wrong world radius")
    threshold = b4["by_kind"].get(row["kind"], b4["single"]["all"])
    stop = None if first is None else next(
        (i for i in range(first, len(areas)) if math.sqrt(areas[i]) > threshold), None
    )
    fusion = next(dev_predictions([row], "fusion", cfg))
    return {"fusion": fusion["stop_frame"], "B4_by_kind": stop, "first_yes": first}


if __name__ == "__main__":
    source = Path(sys.argv[1]) if len(sys.argv) > 1 else BASE / "examples/route.json"
    print(json.dumps(predict(json.loads(source.read_bytes()))))
