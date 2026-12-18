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

**Scope.** More consistent Qwen 7B answers came with 220/720 TRACE successes versus 225/720 for 3B on approach routes. OpenFly covered one seen scene. Five of 13 pairs had action decoding failures. In eight complete pairs, native achieved three successes and fusion one. Both reached the goal region five times. Unseen-scene gains remain unverified.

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
|[Depth and stereo counts](https://wwwwws12.github.io/space-vla-benchmark/#dataset)|[site/dist/v11/coverage.csv](site/dist/v11/coverage.csv)|
|[Submission format](https://wwwwws12.github.io/space-vla-benchmark/#submit)|[v11/validate_v11_submission.py](v11/validate_v11_submission.py)|
|[Downloads and integrity](https://wwwwws12.github.io/space-vla-benchmark/#dataset-downloads)|[site/dist/downloads/dataset-downloads.json](site/dist/downloads/dataset-downloads.json)<br>[site/dist/v11/downloads.json](site/dist/v11/downloads.json)<br>[SHA256SUMS](SHA256SUMS)|

The 22 rows of Table 2 include diagnostics, historical results and unevaluated items. The ranking covers 11 deployable policies under baseline light and nine under the second light. Blanks mean unavailable. In validation.csv, queries are totals and median_iou is a median. Other values are counts.

## Local verification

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
