# Space VLA Benchmark

**The target is visible. Is it time to stop?** Three visual judges follow the same fixed camera paths in nine simulated scenes on Mars, on the Moon and inside a spacecraft. Approach routes test timing. Mixed routes also test whether the agent keeps moving when the target is absent or out of reach.

[中文](README.zh-CN.md) · [Website](https://wwwwws12.github.io/space-vla-benchmark/) · [Pipeline](https://wwwwws12.github.io/space-vla-benchmark/#architecture) · [Routes](https://wwwwws12.github.io/space-vla-benchmark/#dataset) · [Results](https://wwwwws12.github.io/space-vla-benchmark/#results) · [Leaderboard](https://wwwwws12.github.io/space-vla-benchmark/#leaderboard) · [Cite](v11/CITATION.md) · [Rights](v11/RIGHTS.md)

[Download by world](https://wwwwws12.github.io/space-vla-benchmark/#mixed-download) · [Frame catalog and development labels](https://github.com/wwwwws12/space-vla-benchmark/releases/download/dataset-v1.1-png/space-vla-v1.1-png-catalog.zip) · [Original PNGs and checksums](https://github.com/wwwwws12/space-vla-benchmark/releases/tag/dataset-v1.1-png) · [Tutorial](v11/guide.md)

## Two tasks, 1,800 routes

|Task|Dev / test|Baseline / second-light frames|Total frames|Criterion|
|---|---:|---:|---:|---|
|[Approach](README.v1.0.md)|180 / 720|32,800 / 32,800|65,600|Every route requires a stop. Report success.|
|[Mixed](v11/guide.md)|180 / 720|27,037 / 27,037|54,074|Stop in range or correctly continue. Report accuracy.|

Both lights contribute 119,674 frames in total. Each route counts once. Each task has 720 test routes × 3 judges = 2,160 decisions per light. The mixed test has 432 routes requiring a stop and 288 requiring no stop. Success and false-stop rates use 1,296 and 864 decisions, respectively.

## Models and policies

Qwen2.5-VL-3B, Lance 3B and Nova Lite answer visibility questions (P0) independently. TRACE requires repeated confirmation. Fixed delay counts steps after the first Yes. Spatial policies use Qwen boxes (P4) starting at each judge’s own first Yes. Fusion estimates distance from size priors, changes in box size and cumulative travel. It stops below an estimated 12 m outdoors or 1 m in the cabin. Scoring requires true distance strictly below 20 m or 2 m, respectively.

B1 asks whether the target is within the radius (P1). B2 uses the model’s estimate in metres (P3). Both were evaluated only under baseline light. P2 is supplementary. Both monocular depth methods predict depth from RGB. Primary evaluation excludes simulation depth and right views.

## Reading the results

On approach test routes under baseline light, First Yes, TRACE, fixed delay, the category-specific box threshold and fusion achieved 224, 733, 988, 1,518 and 1,694 successes. Under the second light TRACE and fixed delay achieved 654 and 958.

The approach development split determined the primary comparison. Fusion achieved 436/540 and the leading external baseline, the category-specific box threshold, achieved 422/540. The following results use fixed parameters on independent mixed test routes.

|Light|Policy|Correct / 2,160|Success / 1,296|False stops / 864|Mean logical queries|
|---|---|---:|---:|---:|---:|
|Baseline|Fusion|1,413 (65.42%)|781|232|24.13|
|Baseline|Category-specific threshold|1,350 (62.50%)|744|258|23.47|
|Second|Fusion|1,300 (60.19%)|679|243|23.51|
|Second|Category-specific threshold|1,265 (58.56%)|663|262|22.84|

Accuracy gaps were +2.92 and +1.62 percentage points. The 95% intervals were [0.51, 5.28] and [−0.51, 3.84] from 10,000 route resamples keeping each route’s three judges together. Only Moon × Nova under baseline light passed two-sided exact McNemar tests with Holm correction across nine world–judge groups per light. Family results are descriptive. On varied approaches under the second light, fusion had 12 fewer correct decisions.

**Scope.** More consistent Qwen 7B answers came with 220/720 TRACE successes versus 225/720 for 3B on approach routes. In one seen OpenFly scene, five of 13 closed-loop pairs lacked valid actions. Native STOP succeeded on three of eight complete pairs and fusion on one. Both entered the region five times.

## [Component ablations](https://wwwwws12.github.io/space-vla-benchmark/index.html#ablation)

Three judges each evaluated the same 720 approach routes under baseline lighting. Each condition has 2,160 decisions. Success means stopping inside the goal radius. We changed one component at a time, keeping the first Yes and stopping parameters fixed.

| Setting | Qwen boxes | Change (pp) | Rendered boxes | Change (pp) |
|---|---:|---:|---:|---:|
| Full model | 78.43% | — | 88.43% | — |
| Use all history | 73.56% | −4.86 | 90.32% | +1.90 |
| Remove the 400 px area filter | 77.50% | −0.93 | 86.76% | −1.67 |
| Pool size priors within each world | 73.75% | −4.68 | 82.96% | −5.46 |

With Qwen boxes, using the entire history cost 105 successful stops. With rendered boxes, it gained 41. The benefit of a short window depends on the box source. Rendered boxes are a diagnostic reference.

Calibrating priors and selecting parameters on 40 development routes from the other two scenes in the same world gave 77.31% overall. Using 120 development routes from the other two worlds gave 19.72%. Unseen classes used the median across source class priors. When the cabin was held out, 699 of 720 decisions had a Yes and eligible boxes. Even the smallest distance estimate, 1.60 m, exceeded the 1 m stopping threshold for this fold.

<details><summary>Reading the three ablation tables</summary>

- `ablation.csv` reports 21 conditions overall and by world. Each contrast uses the `full` control for the same box source. The three single changes use all history, lower the area minimum to one pixel, or pool class priors within a world. Gains and losses count changes from failure to success and vice versa. Mean P0 and P4 counts are queries in replay. Rendered boxes require no P4 queries.
- Step lengths are multiplied by scale × exp(σZ − σ²/2), and the square root of rendered box area by exp(σZ). Z is standard normal. We used seed 20261129 and one shared draw per route and noise type. The zero-noise unit-scale controls are the corresponding `full` rows. Difference intervals resample routes 10,000 times with judges kept together. They do not capture variability over repeated noise draws.
- `holdout.csv` reports nine scene folds and three world folds. We fit median log(square root of box area × distance) by class and selected prior weight, window and threshold ratio by success count on source development data only. The fallback count refers to decisions without class calibration. Held-out folds use the median of the source class medians for these decisions.
- `paired_ablations.csv` gives nine two-sided exact McNemar tests for each of 19 comparisons, with Holm correction within each comparison. Pooled rates are descriptive. The primary mixed-task test is unchanged.

</details>

## Robustness and transfer

**Image perturbations.** We tested 144 baseline-light mixed routes, 92 requiring a stop and 52 requiring continued travel. Each of three judges saw six effects at three levels. Each rule has 7,776 pairs, reusing the same clean decision for 18 conditions. Fusion fell from 70.60% to 65.84% (−4.76 points, 95% interval [−8.10, −1.32]). The category-specific threshold fell from 65.28% to 62.90% (−2.38, interval [−5.38, +0.71]). We resampled whole routes 10,000 times, grouping all judges and conditions. Intervals describe within-rule changes. They do not test differences between rules. Automatic checks covered 7,753 pairs. We individually confirmed 12 truncated Lance answers that explicitly affirmed target visibility and retested 11 unresolved Nova sequences.

**OpenFly · SmallCity closed-loop navigation** In unseen SmallCity, replacing the stopping rule reduced success from 15.61% (49/314) to 2.23% (7/314). Both policies entered the goal region on about 81% of routes. Fusion made fewer explicit stops outside the region, but reached the 100-step limit without stopping on 177 routes, compared with 20 for the native policy. The success difference was −13.38 percentage points with a paired 95% interval of [−17.52, −9.24].

One of 346 regular demonstrations lacked an identifiable target. We ran the remaining 345 routes and excluded 31 pairs with 24 decoding failures, 4 unresolved decodes and 3 unresolved movement decisions. Invalid vectors did not count as explicit stops. The replay and closed-loop studies share routes. Their sample counts cannot be added. [OpenFly · SmallCity closed-loop navigation](site/dist/downloads/smallcity_closed_loop.csv)

**OpenFly · SmallCity Fixed-trajectory replay** We replayed all 346 regular unseen SmallCity demonstrations in OpenFly, keeping 58 special trajectories separate. Native STOP and both fusion rules used fixed observation sequences. Predicted movements were never executed. A successful stop was strictly within 20 evaluation units of the demonstration endpoint. Across 319 matched trajectories, native STOP succeeded 74 times, original fusion 17 and scale-corrected fusion 23. One trajectory had an unidentified target. Another 26 retained their native predictions, but all eight action components rounded to zero. The reference decoder defaults to action 0. Strict scoring requires a leading 1 and seven zeros for an explicit STOP, so these 26 were excluded from pairing. Success with scale correction was 15.99 points below native STOP (95% interval −21.00 to −10.97). Outside stops decreased, but 268 trajectories ended without a stop. Region entry counts observations through the stop or the full sequence if no stop occurred. This rate differed by 5.02 points because the observed prefixes can differ. For the two fusion rules alone, 345 trajectories were comparable. Scale correction raised successes from 18 to 26, a gain of 2.32 points (95% interval −0.58 to +5.22). This replay provides no clear evidence of a transfer gain.

<a id="data-index"></a>

## Content and data index

|Website section|Repository paths|
|---|---|
|[Approach splits and primary results](https://wwwwws12.github.io/space-vla-benchmark/#approach-results)|[results/route_splits.json](results/route_splits.json)<br>[results/summary.json](results/summary.json)<br>[results/rollouts.jsonl.gz](results/rollouts.jsonl.gz)|
|[Video frames and distances](https://wwwwws12.github.io/space-vla-benchmark/#approach)|[site/dist/video-context.json](site/dist/video-context.json)<br>[results/videos.json](results/videos.json)|
|[Policies, thresholds and guide](https://wwwwws12.github.io/space-vla-benchmark/#distance)|[v11/predict.py](v11/predict.py)<br>[v11/config/fusion.json](v11/config/fusion.json)<br>[v11/config/b4.json](v11/config/b4.json)<br>[v11/guide.md](v11/guide.md)|
|[Both tasks and paired results](https://wwwwws12.github.io/space-vla-benchmark/#v11-results)|[v11/results/table2.csv](v11/results/table2.csv)<br>[v11/results/paired.json](v11/results/paired.json)|
|[Results by family](https://wwwwws12.github.io/space-vla-benchmark/#families)|[site/dist/downloads/route-families.csv](site/dist/downloads/route-families.csv)|
|[Localization, selection, larger judge and transfer](https://wwwwws12.github.io/space-vla-benchmark/#limitations)|[site/dist/downloads/validation.csv](site/dist/downloads/validation.csv)|
|[How does image quality affect stopping?](https://wwwwws12.github.io/space-vla-benchmark/#robustness)|[stopping.csv](site/dist/downloads/stopping.csv)<br>[visibility.csv](site/dist/downloads/visibility.csv)<br>[comparison.csv](site/dist/downloads/comparison.csv)|
|[Component ablations](https://wwwwws12.github.io/space-vla-benchmark/index.html#ablation)|[ablation.csv](site/dist/downloads/ablation.csv)<br>[holdout.csv](site/dist/downloads/holdout.csv)<br>[paired_ablations.csv](site/dist/downloads/paired_ablations.csv)|
|[OpenFly · SmallCity](https://wwwwws12.github.io/space-vla-benchmark/#smallcity)|[smallcity_closed_loop.csv](site/dist/downloads/smallcity_closed_loop.csv)<br>[smallcity.csv](site/dist/downloads/smallcity.csv)<br>[smallcity_pairs.csv](site/dist/downloads/smallcity_pairs.csv)|
|[Depth and stereo counts](https://wwwwws12.github.io/space-vla-benchmark/#dataset)|[site/dist/v11/coverage.csv](site/dist/v11/coverage.csv)|
|[Submission format](https://wwwwws12.github.io/space-vla-benchmark/#submit)|[v11/validate_v11_submission.py](v11/validate_v11_submission.py)|
|[Downloads and integrity](https://wwwwws12.github.io/space-vla-benchmark/#dataset-downloads)|[site/dist/downloads/dataset-downloads.json](site/dist/downloads/dataset-downloads.json)<br>[site/dist/v11/downloads.json](site/dist/v11/downloads.json)<br>[SHA256SUMS](SHA256SUMS)|

The 22 rows of Table 2 include diagnostics, historical results and unevaluated items. The ranking covers 11 deployable policies under baseline light and nine under the second light. Blanks mean unavailable. In validation.csv, queries are totals and median_iou is a median. Other values are counts.

On the approach task, development calibration, the geometry proxy and typical dimensions supplied by Qwen yielded 1,694, 1,665 and 1,228 successes in 2,160 decisions each. [Size priors](v11/results/prior_comparison.csv) · [Paired prompts](v11/results/p1_p2.csv) · [Stage costs](v11/results/stages.csv) · [Server intervals](v11/results/p4_service_interval.csv)

Under baseline lighting, asking about the specified radius and asking whether the camera is close enough to stop led to different answers on 9.05%, 5.72% and 20.97% of valid approach test pairs for Qwen, Lance and Nova, respectively. On the mixed task the rates were 6.57%, 5.49% and 16.15%. Only pairs with two valid answers count.

## Local verification

Score your predictions using the [development guide](v11/guide.md) and PNG catalog without model services or hidden labels.

Run at the full repository root with Python 3.12. The first two commands check public aggregates. The third reads saved approach replays. Intervals can be checked against published values only.

~~~shell
python -B scripts/verify_results.py
python -B v11/check_results.py
python -B analysis/summarize_results.py
~~~

Install NumPy for the synthetic example. Omit v11/ in the standalone code ZIP.

~~~shell
python -m pip install "numpy>=1.26"
python -B v11/predict.py v11/examples/route.json
~~~

## Data downloads

[Frame catalog and development labels](https://github.com/wwwwws12/space-vla-benchmark/releases/download/dataset-v1.1-png/space-vla-v1.1-png-catalog.zip) · [Original PNGs and checksums](https://github.com/wwwwws12/space-vla-benchmark/releases/tag/dataset-v1.1-png) · [Tutorial](v11/guide.md)

The catalog spans nine scenes and two lighting conditions. It contains 10,744 input records with simulation labels for 180 development routes and 43,330 anonymous input records for 720 test routes.

All 54,074 original PNGs are available at 1920 × 1080 (67 ZIPs, 35.01 GB). Download all numbered parts for a chosen world, light and split. Each ZIP contains complete routes. [Q85 model inputs and Lite images](https://github.com/wwwwws12/space-vla-benchmark/releases/tag/dataset-v1.1-rgb) share the same frame IDs. Use the supplied Q85 bytes for reproduction (5.43 GB) or Lite for previews (1.80 GB). The [Mars A starter](https://github.com/wwwwws12/space-vla-benchmark/releases/tag/dataset-v1.1-starter) remains available. Test labels are private. Depth, stereo and model responses are excluded.

Online scoring is closed. The original [approach data v1.0](https://github.com/wwwwws12/space-vla-benchmark/releases/tag/dataset-v1.0) remain available.
