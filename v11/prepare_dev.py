"""Prepare the mixed development split for sfb-eval using only the public PNG catalog."""
import argparse
import gzip
import hashlib
import json
from pathlib import Path
import zipfile

PINS = {
    "dev_frames.jsonl.gz": "265906a90f8fc12bcd052d27ddbda52e29a8433ca08c2b55d358682d05c3d09b",
    "dev_labels.jsonl.gz": "71f317fa9bf81e9aeac0a9a6e2bbd7479dc8b703b53d7acdac73adf03d3cb709",
}


def checked(source, name):
    if source.is_dir():
        data = (source / name).read_bytes()
    else:
        with zipfile.ZipFile(source) as archive:
            if archive.namelist().count(name) != 1 or archive.getinfo(name).file_size > 20000000:
                raise ValueError("Check the catalog version and member names")
            data = archive.read(name)
    if hashlib.sha256(data).hexdigest() != PINS[name]:
        raise ValueError("Wrong catalog or damaged member " + name)
    return map(json.loads, gzip.decompress(data).splitlines())


def convert(source, out):
    tracks = {}
    frames, labels = (checked(source, key) for key in PINS)
    def key(item):
        return (item["split"], item["route_id"], item["lighting"], item["frame_idx"])

    # The two public files have different sort orders.
    index = {}
    for y in labels:
        if key(y) in index:
            raise ValueError("Duplicate annotation")
        index[key(y)] = y
    for x in frames:
        y = index.pop(key(x), None)
        if x["split"] != "dev" or y is None:
            raise ValueError("Frame and annotation keys differ")
        row = {k: x[k] for k in ("split", "route_id", "lighting", "world", "radius_m")}
        row.update(family=y["family"], should_stop=y["should_stop"])
        t = tracks.setdefault((row["route_id"], row["lighting"]), dict(row, distances_m=[]))
        if any(t[k] != v for k, v in row.items()) or x["frame_idx"] != len(t["distances_m"]):
            raise ValueError("Inconsistent route or frame order")
        t["distances_m"].append(y["distance_m"])
    if index or len(tracks) != 360 or sum(len(r["distances_m"]) for r in tracks.values()) != 10744:
        raise ValueError("Incomplete mixed development catalog")
    out.mkdir(parents=True, exist_ok=False)
    payload = b"".join((json.dumps(tracks[k], allow_nan=False) + "\n").encode() for k in sorted(tracks))
    file = out / "dev.jsonl.gz"
    file.write_bytes(gzip.compress(payload, mtime=0))
    manifest = {"schema": "sfb-eval/1", "splits": {"dev": len(tracks)},
                "files": {file.name: hashlib.sha256(file.read_bytes()).hexdigest()}}
    (out / "manifest.json").write_text(json.dumps(manifest, indent=2), encoding="utf-8")
    # A constant prediction for testing the file format. This consumes no annotations.
    with (out / "never_stop.jsonl").open("x", encoding="utf-8") as fp:
        for route, light in sorted(tracks):
            print(json.dumps(dict(route_id=route, lighting=light, model="never_stop",
                                  split="dev", stop_frame=None, queries=0)), file=fp)
    print("Prepared 180 development routes in two lighting conditions.")


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("catalog", type=Path, help="Public PNG catalog ZIP or extracted directory")
    parser.add_argument("output", type=Path, help="New directory for the development split")
    args = parser.parse_args()
    try:
        convert(args.catalog, args.output)
    except (ValueError, KeyError, OSError, zipfile.BadZipFile) as exc:
        parser.error(str(exc))
