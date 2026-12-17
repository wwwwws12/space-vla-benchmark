"""Offline JSON -> JSONL adapter. Validation only, never opens truth or scores."""
import argparse
import gzip
import hashlib
import json
from pathlib import Path


def require(value, why):
    if not value:
        raise ValueError(why)


def unique(pairs):
    result = {}
    for k, v in pairs:
        require(k not in result, f"duplicate JSON field: {k}")
        result[k] = v
    return result


def inventory(path):
    expected = "d07c00ba82886e99bb04a420ab4ed0017bfbd217cf1da4515c2cb8ebe53567cd"
    with path.open("rb") as f:
        require(hashlib.file_digest(f, "sha256").hexdigest() == expected, "different test-hidden frame index")
    limits = {}
    with gzip.open(path, "rb") as f:
        for line in f:
            r = json.loads(line)
            k = r["route_id"], r["lighting"]
            require(r["split"] == "test-hidden" and r["frame_idx"] == limits.get(k, 0), "frame order")
            limits[k] = r["frame_idx"] + 1
    require(len(limits) == 1440 and sum(limits.values()) == 43330, "frame coverage")
    return limits


def validate(predictions, limits):
    require(isinstance(predictions, list) and predictions, "expected a nonempty JSON array")
    keys = {"route_id", "lighting", "model", "split", "stop_frame"}
    groups, seen = set(), set()
    for i, p in enumerate(predictions, 1):
        require(isinstance(p, dict) and keys <= p.keys() <= keys | {"queries"}, f"row {i}: fields")
        require(p["split"] == "test-hidden", f"row {i}: split")
        rid, light, model = p["route_id"], p["lighting"], p["model"]
        require(all(isinstance(v, str) and v.strip() and v.strip() == v for v in (rid, light, model)),
                f"row {i}: invalid identifier")
        require((rid, light) in limits, f"row {i}: unknown route or lighting")
        key = rid, light, model
        require(key not in seen, f"row {i}: duplicate")
        seen.add(key)
        groups.add((model, light))
        stop = p["stop_frame"]
        require(stop is None or (type(stop) is int and 0 <= stop < limits[rid, light]), f"row {i}: frame")
        queries = p.get("queries")
        require(queries is None or (type(queries) is int and queries >= 0), f"row {i}: queries")
    expected = sum(1 for _, light in groups for _, variant in limits if light == variant)
    require(len(seen) == expected, f"missing {expected-len(seen)} predictions across submitted groups")
    return {"predictions":len(seen), "groups":sorted(groups), "scored":False}


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("submission", type=Path)
    parser.add_argument("--frames", type=Path, default=Path("test-hidden_frames.jsonl.gz"))
    parser.add_argument("--out", type=Path)
    args = parser.parse_args()
    try:
        data = json.loads(args.submission.read_text(encoding="utf-8-sig"), object_pairs_hook=unique)
        result = validate(data, inventory(args.frames))
        if args.out:
            with args.out.open("x", encoding="utf-8", newline="\n") as f:
                for row in data:
                    f.write(json.dumps(row, sort_keys=True, allow_nan=False) + "\n")
        print(json.dumps(result))
    except (ValueError, OSError) as e:
        parser.error(str(e))


if __name__ == "__main__":
    main()
