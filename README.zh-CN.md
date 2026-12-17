# Space VLA Benchmark

**什么时候应该停下，什么时候应该继续前进？** 即使已经看见目标，路线也可能始终离它很远。v1.1 在火星、月球和太空舱的固定轨迹上加入擦肩而过、目标缺席、干扰物和遮挡后出现等情形。

[English](README.md) · [项目网站](https://wwwwws12.github.io/space-vla-benchmark/index.zh-CN.html) · [安装和教程](v11/guide.zh-CN.md) · [结果](v11/results/table2.csv) · [引用](v11/CITATION.md) · [权利说明](v11/RIGHTS.md)

|版本|路线|两档光照总帧数|主要评测|
|---|---:|---:|---|
|[v1.0](README.v1.0.zh-CN.md)|900|65,600|全部应停，按成功率比较 TRACE 和仅等待规则。|
|[v1.1](v11/guide.zh-CN.md)|新增 900|54,074|包含应停和不应停路线，按判断正确率比较融合算法和 B4 分类别阈值。|

每版开发集 180 条、测试集 720 条。v1.1 两档光照使用相同测试路线。基准光照下，2,160 个路线与裁判配对中，融合算法答对 1,413 个，B4 答对 1,350 个，差 2.92 个百分点（按路线聚类的 95% 区间 0.51 至 5.28）。第二档差 1.62 个百分点（−0.51 至 3.84）。每档九组分别做 Holm 校正，基准档仅月球 × Nova 通过，第二档无组通过。

## 快速验证

使用 Python 3.12 和 NumPy。第一行仅用标准库核对汇总数据，最后一行运行合成示例。

~~~shell
python -B v11/check_results.py
python -m pip install "numpy>=1.26"
python -B v11/predict.py
~~~

从独立代码 ZIP 解压后运行时去掉 v11/ 前缀。[v1.0 数据下载](https://github.com/wwwwws12/space-vla-benchmark/releases/tag/dataset-v1.0) 保持不变。v1.1 图像、传感器分卷与模型回答待分发许可确认。代码包不含隐藏真值。可以离线检查提交格式，暂未开放在线提交。
