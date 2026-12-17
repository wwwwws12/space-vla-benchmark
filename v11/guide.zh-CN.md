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

单独分发的数据集用 gzip 压缩的 UTF-8 JSONL，每帧一行。按 split、route_id、lighting、frame_idx 联结。光照为 baseline 和 second。帧后动作 1、8、9 表示前进，2、3 表示左转和右转 30°，末帧填 null。三档前进距离室外为 3、6、9 米，舱内为 0.3、0.6、0.9 米。按 archive 和 path 读取 960 × 540 JPEG，用 lite_sha256 校验。jpeg_sha256 对应原模型输入。深度为 float32 光轴米值，无效处为 NaN。仅室外有 0.4 米平行右图。冻结 RGB 任务不使用传感器扩展。

## 检查提交

每种方法使用一个 UTF-8 JSON 数组。每个模型和光照组合须有 720 个不同的匿名路线 ID，取自 test-hidden 索引。stop_frame 从 0 计数，不停车填 null。queries 可选，填非负整数。下方单行仅演示格式，在线评分未开放。下面的命令需要另行获准提供的数据目录和新的输出路径。第一行仅用开发数据，校验器输出 JSONL，不能访问测试标签。

~~~json
[{"split":"test-hidden","route_id":"v11-0060df2f62a14573052e918e","lighting":"baseline","model":"qwen","stop_frame":null,"queries":4}]
~~~

~~~shell
sfb-eval --data DATA/evaluation/data --split dev --rule fusion --out dev-score.json
python -I -B validate_v11_submission.py submission.json --frames DATA/test-hidden_frames.jsonl.gz --out submission.jsonl
~~~

应停路线在成功区内停车才算正确，不应停路线须全程不停。每档成功率和误停率的分母分别为 1,296 和 864 个配对。区间来自 10,000 次路线重采样，每条路线同时保留三位裁判。汇总核对不重新生成隐藏集重采样输入。旧版 test 与 v1.1 test-hidden 不可混用。
