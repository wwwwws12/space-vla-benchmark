# Space VLA Benchmark v1.1 · Publication scope / 发布范围

[Mixed-task RGB](https://github.com/wwwwws12/space-vla-benchmark/releases/tag/dataset-v1.1-rgb) · [Guide](v11/guide.md) · [Results](v11/results/table2.csv)

The catalog spans nine scenes and two lighting conditions. It contains 10,744 input records with simulation labels for 180 development routes and 43,330 anonymous input records for 720 test routes. All 54,074 frames are available. Choose the original model inputs (1920 × 1080 Q85 JPEG, 12 ZIPs, 5.43 GB) or the smaller copies (960 × 540 Lite, 4 ZIPs, 1.80 GB). For Q85, each world and light has a development ZIP and an anonymous test ZIP. The [Mars A sample](https://github.com/wwwwws12/space-vla-benchmark/releases/tag/dataset-v1.1-starter) also includes original PNGs for 20 development routes. Test labels remain private. Depth, stereo and model responses are excluded.

[混合任务 RGB](https://github.com/wwwwws12/space-vla-benchmark/releases/tag/dataset-v1.1-rgb) · [教程](v11/guide.zh-CN.md) · [权利说明](v11/RIGHTS.md)

九个场景的帧索引覆盖两档光照。目录包提供 180 条开发路线的 10,744 帧输入记录及仿真标注，以及 720 条测试路线的 43,330 帧匿名输入记录。 全部 54,074 帧均可下载。任选 1920 × 1080 Q85 模型输入（12 卷，5.43 GB）或 960 × 540 Lite 小图（4 卷，1.80 GB）。Q85 每个世界、每档光照均分开发和匿名测试两卷。[火星 A 样本](https://github.com/wwwwws12/space-vla-benchmark/releases/tag/dataset-v1.1-starter)另含 20 条开发路线的原始 PNG。测试标签保密，深度、双目和模型回答未随包发布。

## v1.0 archive / 原版资料


The project website and `dataset-v1.0` dataset Release are public as of 2026-11-08.

- [English project page](https://wwwwws12.github.io/space-vla-benchmark/)
- [中文介绍页](https://wwwwws12.github.io/space-vla-benchmark/index.zh-CN.html)
- [Dataset Release](https://github.com/wwwwws12/space-vla-benchmark/releases/tag/dataset-v1.0): 29 independent ZIPs, 45.24 GB, plus the manifest and SHA256 checksum list.
- [Code repository](https://github.com/wwwwws12/space-vla-benchmark): core source, protocol, frozen splits and numerical results.

The Release assets retain their original bytes, filenames and SHA256 values. Each dataset group contains 300 routes (60 dev + 240 test); the two lightings share 900 unique paired routes in total.

The static website is deployed from `site/dist/` through the manual GitHub Pages workflow. Source changes require a manual deployment after the reviewed commit is pushed.

Authors, affiliations and code/data licenses remain pending owner confirmation. Third-party material retains its attribution and distribution terms; see [asset documentation](docs/ASSETS.md) and [dataset attribution](docs/DATASET_ATTRIBUTION.md).

The public code scope is described in [CODE_SCOPE.md](docs/CODE_SCOPE.md). Original experiment audits and machine-local data remain in the development workspace.

中文：项目介绍页及数据集Release已公开。中英文下载面板使用实际发布附件链接；完整数据按三个世界、两种光照分成六组。署名和代码/数据许可证状态以相应文档为准。
