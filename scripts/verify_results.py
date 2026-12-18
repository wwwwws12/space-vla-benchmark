"""Check the public aggregate tables with the Python standard library.

This does not score hidden routes or regenerate a bootstrap sample.
"""
import csv
import hashlib
import json
from math import comb, isclose
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
SITE = ROOT / "site/dist"
DOWNLOADS = SITE / "downloads"


def read(path):
    with path.open(encoding="utf-8-sig", newline="") as src:
        return list(csv.DictReader(src))


def check(ok, context):
    if not ok:
        raise ValueError(context)


def verify():
    for item in (ROOT / "SHA256SUMS").read_text(encoding="utf-8").splitlines():
        digest, path = item.split("  ", 1)
        if path.endswith((".csv", ".json")) and path.startswith(("site/dist/", "results/", "v11/")):
            check(hashlib.sha256((ROOT / path).read_bytes()).hexdigest() == digest, path)
    for left, right in [("table2.csv", "table2.csv"), ("paired.json", "scores.json")]:
        check((ROOT / "v11/results" / left).read_bytes() == (SITE / "v11" / right).read_bytes(), left)
    rows = read(ROOT / "v11/results/table2.csv")
    table = {r["method"]: r for r in rows}
    check(len(rows) == len(table) == 22, "table rows")
    public = json.loads((SITE / "v11/scores.json").read_bytes())
    families = read(DOWNLOADS / "route-families.csv")
    check(len(families) == 12, "route family coverage")
    for light, prefix in [("baseline", "v11_"), ("second", "v11_second_")]:
        result = public[light]
        groups = result["groups"]
        check(len(groups) == len({g["group"] for g in groups}) == 9, light)
        tests = []
        for group in groups:
            a, b = group["win"], group["loss"]
            check(group["n"] == 240 and a-b == group["fusion"]-group["B4_by_kind"], group)
            p = min(1, 2 * sum(comb(a+b, i) for i in range(min(a, b)+1)) / 2**(a+b))
            tests.append((p, group["observed_holm_p"]))
        adj = 0
        for i, (p, reported) in enumerate(sorted(tests)):
            adj = min(1, max(adj, (9-i)*p))
            check(isclose(adj, reported, abs_tol=1e-12), (light, i, adj, reported))
        methods = {r["method"]: r for r in result["rows"]}
        check(len(methods) == len(result["rows"]) == (18 if light == "baseline" else 16), light)
        check(sum(not r["reference"] for r in methods.values()) == (11 if light == "baseline" else 9), light)
        for key, r in methods.items():
            t = table[key]
            check(int(t[prefix+"observed"]) == 2160, key)
            check(r["correct"] == r["successes"]+864-r["false_stops"], key)
            for field in ("correct", "successes", "false_stops"):
                check(int(t[prefix+field]) == r[field], (key, field))
            for field, value in [("accuracy", r["correct"]/2160), ("sr", r["successes"]/1296),
                                 ("false_stop_rate", r["false_stops"]/864)]:
                check(isclose(float(t[prefix+field]), value), (key, field))
            for q, value in r["queries"].items():
                check(isclose(float(t[prefix+q+"_queries"]), value), (key, q))
        sub = {r["family"]: r for r in families if r["lighting"] == light}
        check(set(sub) == set("ABCDE") | {"all"}, light)
        total = sub["all"]
        for k in ("routes", "matched_decisions", "fusion_correct", "b4_correct", "fusion_only", "b4_only", "net_correct"):
            check(sum(int(sub[i][k]) for i in "ABCDE") == int(total[k]), (light, k))
        for k, r in sub.items():
            n = int(r["matched_decisions"])
            delta = int(r["net_correct"])
            check(n == 3*int(r["routes"]), k)
            check(delta == int(r["fusion_correct"])-int(r["b4_correct"]) ==
                  int(r["fusion_only"])-int(r["b4_only"]), k)
            check(isclose(delta*100/n, float(r["difference_pp"])), k)
        for method, col in [("fusion", "fusion_correct"), ("B4_by_kind", "b4_correct")]:
            check(int(total[col]) == sum(g[method] for g in groups) == methods[method]["correct"], method)
            check(sum(int(sub[i][col]) for i in "ADE") == methods[method]["successes"], method)
        for col, key in [("fusion_only", "win"), ("b4_only", "loss")]:
            check(int(total[col]) == sum(g[key] for g in groups), key)
        check(isclose(result["difference"]*100, float(total["difference_pp"])), light)
        for bound, col in zip(result["interval"], ("lower95_pp", "upper95_pp"), strict=True):
            check(isclose(bound*100, float(total[col])), col)
        print(light, "net correct", total["net_correct"], "Holm p < 0.05", sum(v < .05 for _, v in tests), "/ 9")

    primary = read(DOWNLOADS / "primary-results.csv")
    check(len(primary) == 72, "approach strata")
    for method in ("TRACE", "delay_only", "oracle_visibility", "Baseline"):
        for light in public:
            subset = [r for r in primary if r["lighting"] == light and r["method"] == method]
            check(len(subset) == 9 and sum(int(r["routes"]) for r in subset) == 2160, method)
            if light == "baseline":
                check(sum(int(r["successes"]) for r in subset) == int(table[method]["v10_correct"]), method)
    coverage = read(SITE / "v11/coverage.csv")
    for row in coverage:
        n = int(row["dev_frames"]) + int(row["test_frames"])
        check(n == int(row["depth"]), row)
        check(int(row["stereo_pairs"]) == (0 if row["world"] == "cabin" else n), row)
    check(sum(int(row["depth"]) for row in coverage) == 54074, "depth")
    check(sum(int(row["stereo_pairs"]) for row in coverage) == 38170, "stereo")
    print("Verified approach, mixed, paired tests, route families and sensor totals.")


if __name__ == "__main__":
    verify()
