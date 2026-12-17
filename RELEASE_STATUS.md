# Space VLA Benchmark v1.1 · Publication scope / 发布范围

The v1.1 website and repository provide [reference code](v11/guide.md), [aggregate results](v11/results/table2.csv), a [leaderboard](https://wwwwws12.github.io/space-vla-benchmark/v11/) and an offline submission checker. The new images, depth and stereo data, and per-frame model outputs await distribution clearance. Hidden labels remain private. Online submissions are closed. [Rights and attribution](v11/RIGHTS.md)

v1.1 公开[参考代码与使用说明](v11/guide.zh-CN.md)、[汇总结果](v11/results/table2.csv)、[排行榜](https://wwwwws12.github.io/space-vla-benchmark/v11/index.zh-CN.html)和离线提交校验工具。新版图像、深度与双目、逐帧模型输出待分发许可确认，隐藏测试标签留在维护端。线上提交尚未开放。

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
