"""Reference policies, public replay and dev fusion. No dependency on local jobs."""
from collections import Counter
from hashlib import sha256
from itertools import product
import json
from math import dist

from ._estimator import estimates, stop_frame
from ._labels import leading_yes_no
from ._trace import replay
from .metrics import require


def delayed(actions, votes, k, q, wait=None):
    first, queries = None, []
    for t, action in enumerate(actions[:100]):
        if action == 0:
            return dict(stop_frame=t, reason="native", queries=queries)
        if first is None and t % q == 0:
            require(t in votes and type(votes[t]) is bool, f"Missing P0 at frame {t}")
            queries.append(t)
            if votes[t]:
                first = t
        if first is not None and t >= first + ((k-1)*q if wait is None else wait):
            return dict(stop_frame=t, reason="delay_only" if wait is None else "fixed_wait", queries=queries)
    return dict(stop_frame=min(len(actions), 100), reason="limit_or_track_end", queries=queries)


def decisions(actions, votes, rule, k, q, wait=None):
    if rule == "Baseline":
        return dict(stop_frame=min(len(actions), 100), reason="script_track_end", queries=[])
    if rule == "fixed_wait":
        require(type(wait) is int and wait >= 0, "Missing fixed wait")
        return delayed(actions, votes, 1, 1, wait)
    if rule == "delay_only":
        return delayed(actions, votes, k, q)
    require(rule in ("TRACE", "oracle_visibility", "first_yes"), "Unknown method")
    return replay(actions, votes, 1 if rule == "first_yes" else k, q)


def legacy_row(t, votes, model, rule, k, q):
    if rule == "oracle_visibility":
        votes = dict(enumerate(t["visible"]))
    decision = decisions(t["actions"], votes, rule, k, q)
    i = decision["stop_frame"]
    queries = decision.pop("queries")
    ds = t["distances_m"][:i+1]
    xyz = t["pose_xyz"]
    radius = t["radius_m"]
    path = sum(dist(xyz[j], xyz[j+1]) for j in range(i))
    sr, osr = int(ds[-1] < radius), int(min(ds) < radius)
    spl = sr * min(1.0, ds[0] / max(ds[0], path)) if ds[0] > 0 else float(sr)
    if sr:
        label = "success"
    elif osr:
        label = "reached_then_failed"
    elif decision["reason"] in ("semantic", "delay_only"):
        label = "premature_semantic_stop"
    else:
        label = "other_not_reached"
    lead = next((d / radius for d, visible in zip(t["distances_m"], t["visible"], strict=True) if visible), None)
    lead_bin = "never" if lead is None else "<=1.5R" if lead <= 1.5 else "1.5-3R" if lead < 3 else ">=3R"
    fields = {f: t[f] for f in ("scene_id", "world", "route_id", "split", "target_id", "lighting")}
    row = dict(**fields, **decision, model=model, method=rule, K=k, q=q, stop_step=i, executed_actions=i,
               logical_queries=len(queries), outcome=label, stop_timing="inside_region" if sr else
               "after_exit" if osr else "before_entry", no_stop=decision["reason"] in
               ("script_track_end", "limit_or_track_end"), lead_bin=lead_bin, first_visible_distance_R=lead,
               SR=sr, OSR=osr, SPL=spl, NE=ds[-1], PL=path, success_radius_m=radius, units="meters")
    return row, queries


def votes_by_key(answers):
    groups = {}
    for x in answers:
        key = x["route_id"], x["lighting"], x["model"]
        vote = leading_yes_no(x["raw"])
        require(x["split"] == "test" and x["prompt_id"] == "P0" and x["status"] == "ok"
                and vote in ("Yes", "No") and vote.lower() == x["parsed"], f"Invalid answer for {key}")
        parsed = groups.setdefault(key, {})
        i = x["frame_idx"]
        require(type(i) is int and i >= 0 and i not in parsed, f"Invalid or duplicate P0 for {key}")
        parsed[i] = vote == "Yes"
    return groups


def self_check(routes, answers, expected):
    tracks = {(r["route_id"], r["lighting"]): r for r in routes}
    votes = votes_by_key(answers)
    require(len(tracks) == len(routes) == 1440 and len(votes) == 4320, "Incomplete public grid")
    configs = {("Baseline", None, None)} | set(product(
        ("TRACE", "delay_only", "oracle_visibility"), (1, 2, 3), (1, 2, 3)))
    missing = {(*key, *config) for key in votes for config in configs}
    used = set()
    counts = Counter()
    h = sha256()
    for wanted in expected:
        key = tuple(wanted[x] for x in ("route_id", "lighting", "model"))
        config = tuple(wanted[x] for x in ("method", "K", "q"))
        missing.remove((*key, *config))
        row, queries = legacy_row(tracks[key[:2]], votes[key], key[2], *config)
        if config[0] in ("TRACE", "delay_only"):
            used.update((*key, i) for i in queries)
        if row != wanted:
            diff = sorted(k for k in set(row) | set(wanted) if row.get(k) != wanted.get(k))
            raise ValueError(f"Replay differs for {key} {config} in {diff}")
        h.update(json.dumps(row, sort_keys=True, separators=(",", ":")).encode() + b"\n")
        counts[config[0]] += 1
    require(not missing and len(used) == sum(map(len, votes.values())) == 78595, "Incomplete answer use")
    require(h.hexdigest() == "60f79681a638080c92a9a149605fd2126db89e6177b6b134259411afe1733b56",
            "Unrecognized canonical public results")
    return dict(status="verified", rollouts_verified=sum(counts.values()), by_method=dict(counts),
                distinct_queried_positions=len(used), canonical_row_hash=h.hexdigest())


def public_predictions(routes, answers, rule):
    votes = votes_by_key(answers)
    for route in routes:
        rid, lighting = route["route_id"], route["lighting"]
        k = 2 if route["world"] == "moon" else 3
        for model in ("qwen", "lance", "nova"):
            decision = decisions(route["actions"], votes[rid, lighting, model], rule, k, 3, route["fixed_wait"])
            yield dict(route_id=rid, lighting=lighting, model=model, split="test",
                       stop_frame=decision["stop_frame"], queries=len(decision["queries"]))


def dev_predictions(inputs, rule, settings):
    require(rule in ("first_yes", "fusion"), "Only first_yes and fusion have dev prefix inputs")
    for x in inputs:
        first = x["first_yes"]
        area = x["box_areas"]
        world = x["world"]
        stop = first
        count = len(area) if first is None else first+1
        p4 = 0
        if rule == "fusion" and first is not None:
            prior = settings["prior"][world]
            cfg = settings["estimator"]
            radius = x["radius_m"]
            seq = estimates(area, x["odometry_m"], first, radius, prior.get(x["kind"], prior["*"]),
                            cfg["n0"][world], cfg["window"][world], min_pixels=cfg["min_pixels"])
            stop = stop_frame(seq, radius, cfg["c"][world])
            p4 = (len(area) if stop is None else stop+1)-first
        yield dict(route_id=x["route_id"], lighting=x["lighting"], model=x["model"], split="dev",
                   stop_frame=stop, queries=count+p4, p0_queries=count, p4_queries=p4)
