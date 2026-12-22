# Space VLA v1.1 • Offline guide

## Reproduce the comparison

Use Python 3.12 in a clean environment. From the v11 directory or the unpacked source ZIP run the commands below. The first test validates Table 2 against the nine world–judge strata. The second uses illustrative boxes. Installation of the optional command-line tool requires pip and a compatible build backend.

~~~shell
python -B check_results.py
python -m pip install "numpy>=1.26"
python -B predict.py examples/route.json
python -m pip install .
sfb-eval --help
~~~

## Inputs and decisions

Use the ordered route record in examples/route.json. first_yes is the first zero-based Yes for that judge or null. box_areas are the valid Qwen box areas in original 1920 × 1080 pixel units, with zero for a missing box. odometry_m contains cumulative nominal travel in metres. The estimator receives neither target coordinates nor simulated distances. Fusion combines a category size prior with apparent size and travel over recent eligible observations. It stops at the first distance estimate below cR. The frozen threshold factor is 0.6 outdoors and 0.5 indoors. B4 compares the square root of area with the strict category threshold. Unknown categories use the global B4 threshold. The file config/fusion.json contains the exact parameters.

The catalog uses one UTF-8 JSON object per frame in compressed JSONL. Join on split, route_id, lighting and frame_idx. Lighting is baseline or second. Actions after a frame are 1, 8, 9 for forward travel, 2 and 3 for 30-degree turns, null at the end. Travel is 3, 6 or 9 m outdoors and 0.3, 0.6 or 0.9 m indoors. Replace the final .jpg in path with .png and look up the volume and SHA256 in png.csv.gz. JPEG fields refer to the separate JPEG catalog. For Q85, look up the world, split and light in images.json. The archive field points to Lite archives, verified by lite_sha256. The jpeg_sha256 field identifies the original model input. Depth is float32 axial metres, NaN invalid. Only outdoor data have a parallel right view with 0.4 m baseline. The frozen RGB task excludes sensor extensions.

## Mixed task · Catalog and RGB images

[Frame catalog and development labels](https://github.com/wwwwws12/space-vla-benchmark/releases/download/dataset-v1.1-png/space-vla-v1.1-png-catalog.zip) · [GitHub Release](https://github.com/wwwwws12/space-vla-benchmark/releases/tag/dataset-v1.1-png)

The catalog spans nine scenes and two lighting conditions. It contains 10,744 input records with simulation labels for 180 development routes and 43,330 anonymous input records for 720 test routes.

All 54,074 original PNGs are available at 1920 × 1080 (67 ZIPs, 35.01 GB). Download all numbered parts for a chosen world, light and split. Each ZIP contains complete routes. [Q85 model inputs and Lite images](https://github.com/wwwwws12/space-vla-benchmark/releases/tag/dataset-v1.1-rgb) share the same frame IDs. Use the supplied Q85 bytes for reproduction (5.43 GB) or Lite for previews (1.80 GB). The [Mars A starter](https://github.com/wwwwws12/space-vla-benchmark/releases/tag/dataset-v1.1-starter) remains available. Test labels are private. Depth, stereo and model responses are excluded.

Extract the catalog to DATA. Leave the image ZIPs intact. Replace ZIP_FOLDER with the PNG volume directory. Append --require-all for full coverage.

~~~shell
python -I -B DATA/verify_data.py --images ZIP_FOLDER
~~~

## Score your predictions on the public development set

Place the PNG catalog ZIP in the code directory. Only the development index and annotations are needed. Their rows have different orders. The converter joins them by split, route, light and frame. Use fresh output names.

~~~shell
python -m pip install .
python -I -B prepare_dev.py space-vla-v1.1-png-catalog.zip mixed_dev
sfb-eval --split dev --data mixed_dev --predictions mixed_dev/never_stop.jsonl --out check.json
~~~

The example never stops. In each light 72 of 180 routes require no stop, giving 40% decision accuracy, 0% stop success and 0% false stops. Use your own JSONL with one row per route and 180 distinct IDs per model and lighting condition. Use a zero-based stop frame or null. Query counts are optional. Use annotations and distances only for scoring.

~~~json
{"split":"dev","route_id":"p3_cabin_a_A_000_06","lighting":"baseline","model":"example","stop_frame":null,"queries":0}
~~~

The rule track uses fixed answers, boxes and odometry. The judge track allows at most two questions per step on current and past images. Declare all inputs for the open track. For leave-one-world-out evaluation, tune on the development sets of two worlds and evaluate on the third. Report each fold and the unweighted average. Maintainers score hidden submissions with frozen settings. The 120,960-row approach replay still requires separate model answers, which are not distributed. The catalog supports direct scoring of mixed development predictions.

config/parameters.json contains the frozen parameter extract and protocol digests. In results/, prior_comparison.csv compares three size sources. geometry_proxy.csv and vlm_prior.csv report paired differences against calibration, with nine Holm-adjusted groups per comparison. p1_p2.csv covers both tasks on the development and test splits under baseline lighting. For each judge, compare the radius and stopping questions on the same frame. Disagreement equals (p1_only + p2_only) / valid. The approach test has 26,390 pairs per judge. Qwen excludes 64 pairs. Nova includes 21 same-input retests. method_costs.csv uses counts and stage averages to estimate timed components, leaving missing localization timings blank. p4_service_interval.csv covers only the server interval from claim to storage.

## Check a submission

Use a UTF-8 JSON array for one method. Supply exactly 720 unique anonymous route IDs per model and lighting combination using the test-hidden index. stop_frame is zero-based or null for no stop. queries is an optional nonnegative integer. A single row only illustrates the format. Online scoring is closed. Use the catalog index below. The checker writes to a new JSONL file without scoring. Model replay data are not included.

~~~json
[{"split":"test-hidden","route_id":"v11-0060df2f62a14573052e918e","lighting":"baseline","model":"qwen","stop_frame":null,"queries":4}]
~~~

~~~shell
python -I -B validate_v11_submission.py submission.json --frames DATA/test-hidden_frames.jsonl.gz --out submission.jsonl
~~~

A correct positive stops inside the success region. A correct negative never stops. Success and false stops use 1,296 and 864 pairs per lighting respectively. Confidence intervals use 10,000 route resamples with the three judges kept together. The summary check does not regenerate private bootstrap inputs. The legacy v1.0 test and v1.1 hidden test are distinct.
