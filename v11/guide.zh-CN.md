# Space VLA v1.1 · 离线教程

## 复核主要比较

在干净的 Python 3.12 环境中进入仓库 v11 目录或解压的独立代码目录。以下命令先按九个世界与裁判组核对表 2，再演示合成框输入。可选命令行工具需要 pip 和兼容的构建后端。

~~~shell
python -B check_results.py
python -m pip install "numpy>=1.26"
python -B predict.py examples/route.json
python -m pip install .
sfb-eval --help
~~~

## 输入与停车逻辑

参照 examples/route.json 提供有序路线。first_yes 是该裁判从 0 计数的首次 Yes，未触发填 null。box_areas 使用 1920 × 1080 原图上的 Qwen 有效框面积，无框填 0。odometry_m 是累计标称里程，单位为米。估计器不接收目标坐标或仿真距离。融合算法结合类别尺寸先验、近期有效框的表观大小与行进距离，在估距首次低于 cR 时停车。室外 c 为 0.6，舱内为 0.5。B4 在框面积平方根严格大于分类阈值时停车，未知类别回退到统一阈值。参数见 config/fusion.json。

目录包使用 gzip 压缩的 UTF-8 JSONL，每帧一行。按 split、route_id、lighting、frame_idx 联结。光照为 baseline 和 second。帧后动作 1、8、9 表示前进，2、3 表示左转和右转 30°，末帧填 null。三档前进距离室外为 3、6、9 米，舱内为 0.3、0.6、0.9 米。将 path 末尾的 .jpg 换为 .png，在 png.csv.gz 查原图所在分卷及 SHA256。以下 JPEG 字段对应独立的 JPEG 目录包。Q85 通过 images.json 按世界、光照和划分选择卷。archive 指向 Lite 卷，用 lite_sha256 校验。jpeg_sha256 对应原模型输入。深度为 float32 光轴米值，无效处为 NaN。仅室外有 0.4 米平行右图。冻结 RGB 任务不使用传感器扩展。

## 混合任务 · 目录与图像

[帧索引和开发标注](https://github.com/wwwwws12/space-vla-benchmark/releases/download/dataset-v1.1-png/space-vla-v1.1-png-catalog.zip) · [GitHub Release](https://github.com/wwwwws12/space-vla-benchmark/releases/tag/dataset-v1.1-png)

九个场景的帧索引覆盖两档光照。目录包提供 180 条开发路线的 10,744 帧输入记录及仿真标注，以及 720 条测试路线的 43,330 帧匿名输入记录。

默认提供 54,074 帧原始无损 PNG（1920 × 1080，67 卷，35.01 GB）。选定世界、光照和划分后，下载该组合的全部编号卷。每卷均包含完整路线，可独立解压。[Q85 模型输入和 Lite 小图](https://github.com/wwwwws12/space-vla-benchmark/releases/tag/dataset-v1.1-rgb)沿用相同帧号。复现实验时使用已发布的 Q85 文件（5.43 GB），预览可选 Lite（1.80 GB）。[火星 A 首批样本](https://github.com/wwwwws12/space-vla-benchmark/releases/tag/dataset-v1.1-starter)仍可下载。测试标签保密，深度、双目和模型回答未随包发布。

把目录包解压至 DATA，图像 ZIP 保持压缩状态，替换下面的 ZIP_FOLDER 为 PNG 分卷目录。追加 --require-all 可校验整套 PNG。

~~~shell
python -I -B DATA/verify_data.py --images ZIP_FOLDER
~~~

## 在公开开发集上给自己的预测打分

下载上面的 PNG 目录 ZIP，放到代码根目录。此步骤只用开发集索引和标注，无需下载图像。脚本按划分、路线、光照和帧号关联两个文件，它们的行顺序不同。第一次运行时请使用新的输出目录和文件名。

~~~shell
python -m pip install .
python -I -B prepare_dev.py space-vla-v1.1-png-catalog.zip mixed_dev
sfb-eval --split dev --data mixed_dev --predictions mixed_dev/never_stop.jsonl --out check.json
~~~

示例始终不停，用于检查文件和计分。每档 180 条中有 72 条无需停车，因此正确率为 40%，应停成功率和误停率均为 0%。换成自己的 JSONL，每行对应一条路线。每个模型与光照组合各交 180 个不同路线 ID。用下列字段，停车填从零开始的帧号，不停车填 null。queries 可省略。标注和距离只用于评分。

~~~json
{"split":"dev","route_id":"p3_cabin_a_A_000_06","lighting":"baseline","model":"example","stop_frame":null,"queries":0}
~~~

规则赛道使用固定回答、框及里程计。裁判赛道只允许当前及历史图像，每步最多两问。开放赛道声明所有输入。留一世界时在两个世界的开发集调参，留出第三个世界评测，三折分别报告并计算等权平均。隐藏测试由维护者按冻结配置评分。正式答案未分发，穿越任务 120,960 行逐票回放仍需另备模型回答。目录包可直接评分混合开发集预测。

config/parameters.json 摘录开发集冻结参数及原协议摘要。results/ 下的 prior_comparison.csv 比较三种尺寸来源，geometry_proxy.csv 和 vlm_prior.csv 给出相对开发标定的分组配对。两组各自按九个分组做 Holm 校正。p1_p2.csv 覆盖穿越与混合任务的基准光照开发集和测试集。按裁判分别比较同一帧的半径提问与停车提问，变化率为 (p1_only + p2_only) / valid。穿越测试集每位裁判有 26,390 个帧对，Qwen 排除 64 对，Nova 包含 21 条同输入补测。method_costs.csv 按查询数和各阶段均值估计已计时部分，定位时延留空。p4_service_interval.csv 仅统计认领至落账时间，详见官网。

## 检查提交

每种方法使用一个 UTF-8 JSON 数组。每个模型和光照组合须有 720 个不同的匿名路线 ID，取自 test-hidden 索引。stop_frame 从 0 计数，不停车填 null。queries 可选，填非负整数。下方单行仅演示格式，在线评分未开放。下面使用目录包中的索引。校验器输出 JSONL，不评分。输出路径须未被占用。模型回放数据未提供。

~~~json
[{"split":"test-hidden","route_id":"v11-0060df2f62a14573052e918e","lighting":"baseline","model":"qwen","stop_frame":null,"queries":4}]
~~~

~~~shell
python -I -B validate_v11_submission.py submission.json --frames DATA/test-hidden_frames.jsonl.gz --out submission.jsonl
~~~

应停路线在成功区内停车才算正确，不应停路线须全程不停。每档成功率和误停率的分母分别为 1,296 和 864 个配对。区间来自 10,000 次路线重采样，每条路线同时保留三位裁判。汇总核对不重新生成隐藏集重采样输入。旧版 test 与 v1.1 test-hidden 不可混用。
