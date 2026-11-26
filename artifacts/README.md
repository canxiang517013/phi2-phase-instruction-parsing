# artifacts/：大文件清单与重建说明

本目录**不放实际大文件**，只放清单、校验和与重建命令。实际文件在确认后移到 `F:/phi2_artifacts/`。

## 当前策略

- GGUF / merged / models / ollama_models 不入 git；代码通过 `PHI2_ARTIFACT_ROOT` 解析。
- 移动前：`INVENTORY.tsv` 记录路径、大小、mtime；移动后：`MANIFEST.sha256` 记录 SHA256。
- 每个产物在 `REBUILD.md` 写“adapter + 基座 + 命令 + llama.cpp build”。
- 旧产物（`phi2-v5-*`、`phi2-v6-*`、`phi2-v6lc-*`、`dmpc-q6_k`）确认可重建后再移/删。

## 文件

- `INVENTORY.tsv`：当前根目录 GGUF、merged、models、ollama_models 的大小/时间。
- `MANIFEST.sha256`（待生成）：移动后校验。
- `REBUILD.md`：重建命令。
