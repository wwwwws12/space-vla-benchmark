"""Reproduce the pooled comparison from aggregate counts without hidden outcomes."""
import json
import csv
from pathlib import Path

BASE = Path(__file__).resolve().parent / "results"


def check(ok):
    if not ok:
        raise ValueError("Inconsistent comparison")


def main():
    with (BASE / "table2.csv").open(encoding="utf-8-sig") as f:
        table = {r["method"]: r for r in csv.DictReader(f)}
    data = json.loads((BASE / "paired.json").read_bytes())
    for light, prefix in (("baseline","v11_"), ("second","v11_second_")):
        d = data[light]
        rows = {r["method"]: r for r in d["rows"]}
        check(len(d["groups"]) == 9 and sum(g["n"] for g in d["groups"]) == 2160)
        for method in ("fusion", "B4_by_kind"):
            r = rows[method]
            check(r["correct"] == sum(g[method] for g in d["groups"]))
            check(r["correct"] == r["successes"] + 864 - r["false_stops"])
            for field in ("correct", "successes", "false_stops"):
                check(r[field] == int(table[method][prefix + field]))
            print(light, method, "accuracy %.2f%%, success %.2f%%, false stop %.2f%%" % (
                r["correct"]/21.6, r["successes"]/12.96, r["false_stops"]/8.64))
        diff = rows["fusion"]["correct"] - rows["B4_by_kind"]["correct"]
        check(diff == sum(g["win"] - g["loss"] for g in d["groups"]))
        check(abs(diff/2160 - d["difference"]) < 1e-10)
        print("Net correct %+d, change %+.2f pp" % (diff, diff/21.6))


if __name__ == "__main__":
    main()
