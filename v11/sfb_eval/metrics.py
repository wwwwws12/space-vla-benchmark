"""Route-level scores and confidence limits. No model calls or image inputs."""
from collections import defaultdict
import hashlib
import itertools
import numpy as np


def require(condition, message):
    if not condition:
        raise ValueError(message)


def outcome(route, stop):
    d = route["distances_m"]
    r = route["radius_m"]
    want = route["should_stop"]
    require(stop is None or (type(stop) is int and 0 <= stop < len(d)), "Invalid stop frame")
    error = d[stop] if stop is not None else None
    inside = [i for i, value in enumerate(d) if value is not None and value < r]
    if not want:
        label = "correct_no_stop" if stop is None else "false_stop"
    elif stop is None:
        label = "no_stop"
    elif stop in inside:
        label = "in_radius"
    elif not inside or stop < inside[0]:
        label = "premature"
    elif stop > inside[-1]:
        label = "overshot"
    else:
        label = "outside_between_entries"
    return label, error


def evaluate(routes, predictions, split):
    index = {(r["route_id"], r["lighting"]): r for r in routes}
    require(len(index) == len(routes) > 0, "Empty or duplicate route inventory")
    seen = set()
    groups = set()
    scores = []
    for p in predictions:
        rid, light, model = (p[f] for f in ("route_id", "lighting", "model"))
        require(all(isinstance(k, str) and k.strip() for k in (rid, light, model)), "Bad prediction key")
        key = (rid, light, model)
        require(key not in seen and (rid, light) in index, "Duplicate or out-of-split prediction")
        require(p.get("split", split) == split, "Wrong split")
        route = index[rid, light]
        require(route["split"] == split, "Mixed route inventory")
        groups.add((model, light))
        seen.add(key)
        label, ne = outcome(route, p["stop_frame"])
        queries = p.get("queries")
        require(queries is None or (type(queries) is int and queries >= 0), "Invalid query count")
        scores.append(dict(route_id=rid, lighting=light, model=model, world=route["world"],
                           family=route["family"], should_stop=route["should_stop"],
                           outcome=label, NE_m=ne, queries=queries))
    expected = {(rid, light, model) for model, light in groups for rid, variant in index if variant == light}
    require(seen and seen == expected, f"Incomplete model/lighting coverage, missing {len(expected - seen)}")
    return sorted(scores, key=lambda x: (x["route_id"], x["model"], x["lighting"]))


def ratios(rows, samples, seed):
    # Within a lighting and model group each route occurs exactly once.
    labels = np.array([x["outcome"] for x in rows])
    n = len(rows)
    want = np.array([x["should_stop"] for x in rows], dtype=bool)
    all_rows = np.ones(n, dtype=bool)
    error = np.array([x["NE_m"] for x in rows], dtype=float)
    queries = np.array([x["queries"] for x in rows], dtype=float)
    yes = labels == "in_radius"
    parts = {
        "decision_accuracy": (yes | (labels == "correct_no_stop"), all_rows),
        "SR": (yes, want),
        "false_stop_rate": (labels == "false_stop", ~want),
        "premature_rate": (labels == "premature", want),
        "overshot_rate": (labels == "overshot", want),
        "between_entries_rate": (labels == "outside_between_entries", want),
        "missed_stop_rate": (labels == "no_stop", want),
        "mean_NE_m": (error, np.isfinite(error)),
        "mean_queries": (queries, np.isfinite(queries)),
    }
    out = {}
    for name, (value, mask) in parts.items():
        k = int(mask.sum())
        row = dict(n=k, estimate=None, ci95=None)
        if k:
            data = value[mask]
            # All estimates for a common denominator use the same paired route indices.
            rng = np.random.default_rng(seed)
            row["estimate"] = float(data.mean())
            if data.dtype == bool:
                row["events"] = int(data.sum())
            boot = [data[rng.integers(0, k, size=(min(512, samples-i), k))].mean(axis=1)
                    for i in range(0, samples, 512)]
            row["ci95"] = np.quantile(np.concatenate(boot), [.025, .975]).tolist()
        out[name] = row
    return out


def summarize(scores, samples=10000, seed=20261213):
    require(type(samples) is int and samples > 0, "Positive resample count required")
    strata = defaultdict(list)
    for row in scores:
        for w, f in itertools.product(("all", row["world"]), ("all", row["family"])):
            strata[row["model"], row["lighting"], w, f].append(row)
    groups = []
    for key, rows in sorted(strata.items()):
        local_seed = int.from_bytes(hashlib.sha256(repr((seed, key)).encode()).digest()[:8], "big")
        groups.append(dict(zip(("model", "lighting", "world", "family"), key), routes=len(rows),
                           metrics=ratios(rows, samples, local_seed)))
    return dict(predictions=len(scores), groups=groups, bootstrap=dict(resamples=samples, seed=seed,
                method="percentile, eligible routes within each model, light and stratum"))
