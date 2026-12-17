"""Command line for a local, split-specific prediction file or reference policy."""
import argparse
import gzip
import hashlib
import json
from pathlib import Path

from .metrics import evaluate, require, summarize
from .reference import dev_predictions, public_predictions, self_check


def rows(path):
    with (gzip.open if path.suffix == ".gz" else open)(path, "rt", encoding="utf-8") as stream:
        for line in stream:
            yield json.loads(line)


def digest(path):
    with path.open("rb") as stream:
        return hashlib.file_digest(stream, "sha256").hexdigest()


def run(args):
    root = args.data
    manifest = json.loads((root / "manifest.json").read_bytes())
    require(manifest["schema"] == "sfb-eval/1", "Unrecognized data version")
    split = args.split
    require(split in manifest["splits"], "Split absent. Hidden evaluation requires maintainer data.")
    if split == "test-hidden":
        require(set(manifest["splits"]) == {"test-hidden"} and args.predictions,
                "Use a separate maintainer directory for hidden predictions")
    require(not args.out.exists(), "Output exists. Choose a new file.")
    require(not args.save_predictions or (args.rule and not args.save_predictions.exists() and
                args.save_predictions.resolve() != args.out.resolve() and args.save_predictions.suffix == ".jsonl"),
            "Saving predictions needs a rule and a fresh, distinct .jsonl file")

    def verified(name):
        path = root / name
        require(digest(path) == manifest["files"][name], f"Changed input file {name}")
        return path

    tracks = list(rows(verified(split + ".jsonl.gz")))
    require(len(tracks) == manifest["splits"][split], "Wrong split count")
    if args.self_check:
        require(split == "test", "The self-check is defined for v1.0 test only")
        result = self_check(tracks, rows(verified("answers_v1_test_p0.jsonl.gz")), rows(verified("rollouts.jsonl.gz")))
    else:
        if args.predictions:
            predictions = list(rows(args.predictions))
        elif split == "dev":
            predictions = list(dev_predictions(rows(verified("dev_inputs.jsonl.gz")), args.rule,
                                                json.loads(verified("fusion.json").read_bytes())))
        else:
            require(args.rule != "fusion", "The v1.0 P0 package lacks fusion boxes")
            predictions = list(public_predictions(tracks, rows(verified("answers_v1_test_p0.jsonl.gz")), args.rule))
        scores = evaluate(tracks, predictions, split)
        result = summarize(scores, args.resamples, args.seed)
        result.update(rule=args.rule, status="verified")
        if args.save_predictions:
            with args.save_predictions.open("x", encoding="utf-8") as stream:
                for x in predictions:
                    stream.write(json.dumps(x, allow_nan=False)+"\n")
        if args.predictions or args.save_predictions:
            result["predictions_sha256"] = digest(args.predictions or args.save_predictions)
    result.update(split=split, manifest_sha256=digest(root/"manifest.json"))
    data = json.dumps(result, indent=2, allow_nan=False)
    with args.out.open("x", encoding="utf-8") as stream:
        stream.write(data+"\n")
    print(json.dumps({k: v for k, v in result.items() if k != "groups"}))


def main():
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument("--data", type=Path, default=Path("data"))
    p.add_argument("--split", choices=("dev", "test", "test-hidden"), default="test")
    p.add_argument("--out", type=Path, required=True)
    p.add_argument("--save-predictions", type=Path)
    p.add_argument("--resamples", type=int, default=10000)
    p.add_argument("--seed", type=int, default=20261213)
    action = p.add_mutually_exclusive_group(required=True)
    action.add_argument("--predictions", type=Path)
    action.add_argument("--rule", choices=("first_yes", "TRACE", "delay_only", "fixed_wait", "fusion"))
    action.add_argument("--self-check", action="store_true")
    args = p.parse_args()
    try:
        run(args)
    except (ValueError, KeyError, TypeError, OSError) as e:
        p.error(str(e))


if __name__ == "__main__":
    main()
