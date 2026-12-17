# Space VLA Benchmark

**When should an agent stop, and when should it keep moving?** A target may be visible without coming within reach. Version 1.1 adds near passes, absent targets, distractors and late reveals to fixed trajectories on Mars, the Moon and inside a spacecraft.

[中文](README.zh-CN.md) · [Research site](https://wwwwws12.github.io/space-vla-benchmark/) · [Install and use](v11/guide.md) · [Results](v11/results/table2.csv) · [Cite](v11/CITATION.md) · [Rights](v11/RIGHTS.md)

|Version|Routes|Frames over two lights|Main evaluation|
|---|---:|---:|---|
|[v1.0](README.v1.0.md)|900|65,600|All routes require stopping. Compare TRACE and delay-only by success rate.|
|[v1.1](v11/guide.md)|900 new|54,074|Both positive and negative routes. Compare fusion with category-specific B4 by decision accuracy.|

Each version has 180 development and 720 test routes. Version 1.1 reuses each test route across lighting conditions. Under baseline lighting fusion made 1,413 correct decisions in 2,160 route–judge pairs. B4 made 1,350. The gain was 2.92 percentage points (95% route-cluster interval 0.51 to 5.28). Under the second light the gain was 1.62 points (−0.51 to 3.84). Only Moon × Nova passed Holm correction in the first set of nine comparisons. None passed in the second.

## Try the package

Python 3.12 and NumPy are sufficient. The first command verifies aggregate results using only the standard library. The final command runs a synthetic example.

~~~shell
python -B v11/check_results.py
python -m pip install "numpy>=1.26"
python -B v11/predict.py
~~~

From the standalone code ZIP, run these commands without the v11/ prefix. [v1.0 data](https://github.com/wwwwws12/space-vla-benchmark/releases/tag/dataset-v1.0) remains available. v1.1 images, sensor volumes and recorded responses await distribution clearance. The code package contains no hidden labels. The submission checker works offline. Online submissions are closed.
