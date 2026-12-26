# Space VLA Benchmark

**已经看见目标，什么时候才该停车？** 在火星、月球和太空舱的九个仿真场景中，三位视觉裁判沿相同的预设路线评估停车决策。穿越任务只考察停车时机，混合任务还考察能否在目标不可达或缺席时一直不停。

[English](README.md) · [项目网站](https://wwwwws12.github.io/space-vla-benchmark/index.zh-CN.html) · [动态架构](https://wwwwws12.github.io/space-vla-benchmark/index.zh-CN.html#architecture) · [路线回放](https://wwwwws12.github.io/space-vla-benchmark/index.zh-CN.html#dataset) · [实验结果](https://wwwwws12.github.io/space-vla-benchmark/index.zh-CN.html#results) · [排行榜](https://wwwwws12.github.io/space-vla-benchmark/index.zh-CN.html#leaderboard) · [引用](v11/CITATION.md) · [权利说明](v11/RIGHTS.md)

[按世界下载图像](https://wwwwws12.github.io/space-vla-benchmark/index.zh-CN.html#mixed-download) · [帧索引和开发标注](https://github.com/wwwwws12/space-vla-benchmark/releases/download/dataset-v1.1-png/space-vla-v1.1-png-catalog.zip) · [九景 PNG 与校验和](https://github.com/wwwwws12/space-vla-benchmark/releases/tag/dataset-v1.1-png) · [使用教程](v11/guide.zh-CN.md)

## 两项任务，共 1,800 条路线

|任务|开发 / 测试|基准 / 第二光照帧数|两档总帧数|判断标准|
|---|---:|---:|---:|---|
|[穿越](README.v1.0.zh-CN.md)|180 / 720|32,800 / 32,800|65,600|全部应停，看停车成功率|
|[混合](v11/guide.zh-CN.md)|180 / 720|27,037 / 27,037|54,074|应停时在区内停，不应停时全程不停，看判断正确率|

两档光照合计 119,674 帧，路线按 ID 只算一次。每项测试每档有 720 条路线 × 3 位裁判，共 2,160 个配对判断。混合测试中，432 条应停，288 条不应停，成功率和误停率分别以 1,296 和 864 为分母。

## 模型和停车规则

Qwen2.5-VL-3B、Lance 3B、Nova Lite 各自判断可见性（P0）。TRACE 要求连续确认，固定等待从首次肯定开始计步。空间估计方法从各自首次 Yes 当帧开始共用 Qwen 定位框（P4）。融合估距用目标尺寸先验、框大小变化和累计行程计算距离，估距低于室外 12 米或舱内 1 米时停车。评分使用仿真真距，要求严格小于室外 20 米或舱内 2 米。

B1 询问是否在半径内（P1），B2 直接使用模型报告的米数（P3）。两者只评测基准光照。P2 是补充问法。两种单目深度方法从 RGB 预测深度。主评测不读取仿真深度或右目图。

## 结果怎样解读

穿越测试基准光照下，首次可见即停、TRACE、固定等待、分类别目标框阈值和融合估距分别成功 224、733、988、1,518、1,694 次。第二光照的 TRACE 和固定等待分别为 654 和 958 次。

混合任务的主比较在穿越开发集上确定。融合估距判对 436/540，外部基线中最好的分类别目标框阈值判对 422/540。参数冻结后，独立的混合测试结果如下。

|光照|方法|判对 / 2,160|成功 / 1,296|误停 / 864|平均逻辑查询数|
|---|---|---:|---:|---:|---:|
|基准|融合估距|1,413 (65.42%)|781|232|24.13|
|基准|分类别目标框阈值|1,350 (62.50%)|744|258|23.47|
|第二|融合估距|1,300 (60.19%)|679|243|23.51|
|第二|分类别目标框阈值|1,265 (58.56%)|663|262|22.84|

两档正确率差分别为 +2.92 和 +1.62 个百分点，按路线重采样 10,000 次的 95% 区间为 [0.51, 5.28] 和 [−0.51, 3.84]。每次保留同一路线的三位裁判。每档九个世界与裁判组合分别做双侧精确 McNemar 检验并用 Holm 校正，仅基准光照下月球 × Nova 通过。路线族分解用于描述。第二光照的多样穿越路线少判对 12 个。

**范围限制**。Qwen 7B 的连续回答一致性有所提高，穿越测试 TRACE 成功数为 220/720，3B 为 225/720。OpenFly 已见场景闭环小样中，13 对里 5 对缺少有效动作，8 个完整配对中原生成功 3 次、融合成功 1 次，均有 5 次进入成功区。

## [组件消融](https://wwwwws12.github.io/space-vla-benchmark/index.zh-CN.html#ablation)

在穿越任务的基准光照下，三位裁判分别判断同一批 720 条测试路线。每个条件共 2,160 次判断，成功率指停在成功区内的比例。固定首次 Yes 和停车参数，每次只改一项。

| 配置 | Qwen 框 | 变化（百分点） | 渲染框 | 变化（百分点） |
|---|---:|---:|---:|---:|
| 完整算法 | 78.43% | — | 88.43% | — |
| 改用全部历史 | 73.56% | −4.86 | 90.32% | +1.90 |
| 取消 400 像素门槛 | 77.50% | −0.93 | 86.76% | −1.67 |
| 同一世界共用尺寸先验 | 73.75% | −4.68 | 82.96% | −5.46 |

用 Qwen 预测框时，去掉滑动窗口后少成功 105 次。换用仿真渲染框后，去掉窗口反而多成功 41 次。窗口的收益随框来源而变。渲染框仅作诊断。

只用同一世界另外两个场景的 40 条开发路线标定和选参，合计成功率为 77.31%。只用另外两个世界的 120 条开发路线时，成功率降至 19.72%。未见类别使用训练侧各类别先验的中位数。 留出舱内时，720 次判断中有 699 次看见目标并获得合格框。最小估计距离为 1.60 米，始终高于该折 1 米的停车阈值。

<details><summary>如何读三份消融表</summary>

- `ablation.csv` 含 21 个条件的合计及分世界结果。每组与相同框来源的 `full` 比较。三个单因素分别使用全部历史、把面积下限降为 1 像素、改用世界内合并先验。`gained` 和 `lost` 是由失败变为成功及反向变化的判断数。`mean_p0` 和 `mean_p4` 是回放时的平均查询数。渲染框无需定位查询。
- 里程每步乘以 scale × exp(σZ − σ²/2)，渲染框面积平方根乘以 exp(σZ)。Z 为标准正态随机量，随机种子 20261129，每条路线同一误差类型共用一次抽样。零误差、单位尺度见对应 `full`。差值区间以路线为单位重采样 10,000 次，三位裁判绑定，不包含重复抽取噪声的变异。
- `holdout.csv` 含 9 个场景和 3 个世界的留出折。仅在来源开发集拟合类别 log(框面积平方根 × 距离) 中位数，按成功数选择先验权重、窗口和阈值比例。`fallback_pairs` 统计缺少类别标定的判断数，留出验证使用来源类别中位数的中位数。
- `paired_ablations.csv` 含 19 项对照各 9 组双侧精确 McNemar 检验。Holm 校正在每项对照内部进行。合并成功率仅作描述，混合任务的主要检验保持不变。

</details>

## 鲁棒性与场景迁移

**图像扰动**。从混合任务基准光照测试集中选取 144 条路线，其中 92 条应停、52 条应继续。每条路线由三位裁判分别判断。六种扰动各设三级，每种规则得到 7,776 个原图与扰动图的配对。每个原图判断复用 18 次。 融合估距正确率从 70.60% 降至 65.84%（−4.76 个百分点，95% 区间 [−8.10, −1.32]），分类别框阈值从 65.28% 降至 62.90%（−2.38，区间 [−5.38, +0.71]）。 按整条路线重采样 10,000 次，保留同一路线的裁判和扰动组合。区间描述每种规则自身的变化，不能用来断定两种规则的抗扰性有显著差异。自动核验通过 7,753 对，另对 12 条明确肯定目标可见的 Lance 截断回答逐条人工确认，并补测 11 组 Nova。

**OpenFly · SmallCity 闭环导航** 在未见过的 SmallCity，替换停车规则后，成功率从 15.61%（49/314）降至 2.23%（7/314）。两组进入成功区的比例都在 81% 左右。融合方法在区外主动停车的次数更少，但有 177 条路线走满 100 步仍未停车，原生组为 20 条。 成功率差为 −13.38 个百分点，95% 配对区间为 [−17.52, −9.24]。

346 条常规轨迹中有 1 条缺少可识别目标。其余 345 条均已执行，31 对未进入配对统计，其中 24 对动作解码失败、4 对解码结果无法确定、3 对续行动作无法确定。未把无效向量记作主动停车。 回放与闭环使用重叠的路线，分别统计，样本数不能相加。 [OpenFly · SmallCity 闭环导航](site/dist/downloads/smallcity_closed_loop.csv)

**OpenFly · SmallCity 固定轨迹回放** OpenFly 的 SmallCity 未见场景提供了 346 条常规示范轨迹，另有 58 条特殊轨迹单列。我们按固定顺序回放图像，读取原生 STOP 和两种融合规则的停点，不执行模型预测的运动动作。停车位置距示范终点严格小于 20 个评测单位才算成功。 在 319 条共同可评轨迹上，原生 STOP 成功 74 次，原融合 17 次，尺度校正融合 23 次。 1 条轨迹的目标无法辨认。另有 26 条保留了原生输出，但八维动作取整后全为零。官方解码器默认返回动作 0，严格评测仅将首位为 1、其余为 0 的向量视为明确 STOP，因此这 26 条未进入配对。与原生 STOP 相比，尺度校正融合的成功率低 15.99 个百分点（95% 区间 −21.00 至 −10.97）。它减少了区外误停，却有 268 条轨迹走到终点仍未停车。各方法的观察长度不同，进入成功区的比例按停车前缀计算，相差 5.02 个百分点。 单独比较两种融合规则时，345 条轨迹可配对。尺度校正使成功数从 18 增到 26，差值为 +2.32 个百分点（95% 区间 −0.58 至 +5.22）。固定轨迹结果未显示可靠的迁移收益。

<a id="data-index"></a>

## 展示内容与数据位置

|官网内容|仓库相对路径|
|---|---|
|[穿越任务 · 路线划分与主结果](https://wwwwws12.github.io/space-vla-benchmark/index.zh-CN.html#approach-results)|[results/route_splits.json](results/route_splits.json)<br>[results/summary.json](results/summary.json)<br>[results/rollouts.jsonl.gz](results/rollouts.jsonl.gz)|
|[场景视频与逐帧距离](https://wwwwws12.github.io/space-vla-benchmark/index.zh-CN.html#approach)|[site/dist/video-context.json](site/dist/video-context.json)<br>[results/videos.json](results/videos.json)|
|[算法、阈值与教程](https://wwwwws12.github.io/space-vla-benchmark/index.zh-CN.html#distance)|[v11/predict.py](v11/predict.py)<br>[v11/config/fusion.json](v11/config/fusion.json)<br>[v11/config/b4.json](v11/config/b4.json)<br>[v11/guide.zh-CN.md](v11/guide.zh-CN.md)|
|[两项任务与主比较](https://wwwwws12.github.io/space-vla-benchmark/index.zh-CN.html#v11-results)|[v11/results/table2.csv](v11/results/table2.csv)<br>[v11/results/paired.json](v11/results/paired.json)|
|[路线族分解](https://wwwwws12.github.io/space-vla-benchmark/index.zh-CN.html#families)|[site/dist/downloads/route-families.csv](site/dist/downloads/route-families.csv)|
|[定位检查、基线选择、较大模型与迁移](https://wwwwws12.github.io/space-vla-benchmark/index.zh-CN.html#limitations)|[site/dist/downloads/validation.csv](site/dist/downloads/validation.csv)|
|[图像变化如何影响停车？](https://wwwwws12.github.io/space-vla-benchmark/index.zh-CN.html#robustness)|[stopping.csv](site/dist/downloads/stopping.csv)<br>[visibility.csv](site/dist/downloads/visibility.csv)<br>[comparison.csv](site/dist/downloads/comparison.csv)|
|[组件消融](https://wwwwws12.github.io/space-vla-benchmark/index.zh-CN.html#ablation)|[ablation.csv](site/dist/downloads/ablation.csv)<br>[holdout.csv](site/dist/downloads/holdout.csv)<br>[paired_ablations.csv](site/dist/downloads/paired_ablations.csv)|
|[OpenFly · SmallCity](https://wwwwws12.github.io/space-vla-benchmark/index.zh-CN.html#smallcity)|[smallcity_closed_loop.csv](site/dist/downloads/smallcity_closed_loop.csv)<br>[smallcity.csv](site/dist/downloads/smallcity.csv)<br>[smallcity_pairs.csv](site/dist/downloads/smallcity_pairs.csv)|
|[深度和双目数量](https://wwwwws12.github.io/space-vla-benchmark/index.zh-CN.html#dataset)|[site/dist/v11/coverage.csv](site/dist/v11/coverage.csv)|
|[提交格式](https://wwwwws12.github.io/space-vla-benchmark/index.zh-CN.html#submit)|[v11/validate_v11_submission.py](v11/validate_v11_submission.py)|
|[下载和校验](https://wwwwws12.github.io/space-vla-benchmark/index.zh-CN.html#dataset-downloads)|[site/dist/downloads/dataset-downloads.json](site/dist/downloads/dataset-downloads.json)<br>[site/dist/v11/downloads.json](site/dist/v11/downloads.json)<br>[SHA256SUMS](SHA256SUMS)|

表 2 的 22 行含对照、历史记录和未评测项。榜单只列模型可用方法，基准光照 11 种，第二光照 9 种。空值不代表零。validation.csv 中 queries 为总次数，median_iou 为中位数，其余为计数。

在穿越任务中，开发集标定、几何尺寸近似和 Qwen 估计典型宽高分别成功 1,694、1,665 和 1,228 次，每组 2,160 次判断。[尺寸对照](v11/results/prior_comparison.csv) · [同帧问法差异](v11/results/p1_p2.csv) · [阶段成本](v11/results/stages.csv) · [服务端区间](v11/results/p4_service_interval.csv)

在基准光照下，同一测试帧分别询问目标是否在指定半径内、相机是否足够近可以停车。按 Qwen、Lance、Nova 的顺序，穿越任务的回答变化率为 9.05%、5.72%、20.97%，混合任务为 6.57%、5.49%、16.15%。分母仅含两问均有效的帧对。

## 本地复核

用[公开开发集评分教程](v11/guide.zh-CN.md)和 PNG 目录包即可评测自己的预测。无需模型服务或测试真值。

在完整仓库根目录运行以下命令，使用 Python 3.12 标准库。前两条校验公开汇总，第三条读取穿越任务已保存的回放。区间复核限于核对公开数值。

~~~shell
python -B scripts/verify_results.py
python -B v11/check_results.py
python -B analysis/summarize_results.py
~~~

安装 NumPy 后可运行合成输入示例。独立代码包内省略 v11/ 前缀。

~~~shell
python -m pip install "numpy>=1.26"
python -B v11/predict.py v11/examples/route.json
~~~

## 数据下载

[帧索引和开发标注](https://github.com/wwwwws12/space-vla-benchmark/releases/download/dataset-v1.1-png/space-vla-v1.1-png-catalog.zip) · [九景 PNG 与校验和](https://github.com/wwwwws12/space-vla-benchmark/releases/tag/dataset-v1.1-png) · [使用教程](v11/guide.zh-CN.md)

九个场景的帧索引覆盖两档光照。目录包提供 180 条开发路线的 10,744 帧输入记录及仿真标注，以及 720 条测试路线的 43,330 帧匿名输入记录。

默认提供 54,074 帧原始无损 PNG（1920 × 1080，67 卷，35.01 GB）。选定世界、光照和划分后，下载该组合的全部编号卷。每卷均包含完整路线，可独立解压。[Q85 模型输入和 Lite 小图](https://github.com/wwwwws12/space-vla-benchmark/releases/tag/dataset-v1.1-rgb)沿用相同帧号。复现实验时使用已发布的 Q85 文件（5.43 GB），预览可选 Lite（1.80 GB）。[火星 A 首批样本](https://github.com/wwwwws12/space-vla-benchmark/releases/tag/dataset-v1.1-starter)仍可下载。测试标签保密，深度、双目和模型回答未随包发布。

线上评分尚未开放。原版[穿越数据 v1.0](https://github.com/wwwwws12/space-vla-benchmark/releases/tag/dataset-v1.0) 仍可下载。
