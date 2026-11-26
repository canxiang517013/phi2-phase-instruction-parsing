# archive/packages/

放原始交付包/回传包，保留原始 zip 与 `SHA256SUMS.txt`，不二次压缩。

候选（未移动）：
- `server_pkg_quant3seeds_20261028/` + `.zip`
- `server_pkg_F10seeds_20261027/`、`server_pkg_20261027/`
- `training_3d_*_bundle` 4 目录 + 4 zip
- `返还主机_20261022/`（428MB，含 13_/14_ 量化回传）

规则：
- zip 保留原文件名；目录内代码只作快照，不作为源码（源码以 `src/` 为准）。
- 每个包记录来源、日期、SHA256、对应实验 E-ID。
- 与 `results/` 重复的文本结果只保留一份，另一份放指针 README。
