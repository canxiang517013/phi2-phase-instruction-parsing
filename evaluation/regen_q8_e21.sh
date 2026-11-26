#!/bin/bash
# E21 再生成 3x Q8_0（从保留的 merged safetensors；llama.cpp 构建与 10-27 量化时一致）
set -e
PKG="/home/abc/桌面/syc/syc-quant/quant3seeds_20261028_v2/server_pkg_quant3seeds_20261028"
OUT="/home/abc/桌面/syc/syc-quant/e21_run_20261120/models"
mkdir -p "$OUT"
for S in 20261027 20261028 20261029; do
  echo "[convert] seed $S ..."
  python "$PKG/llama.cpp/convert_hf_to_gguf.py" "$PKG/phi2-v5_s$S-merged" \
    --outfile "$OUT/v5_s$S-fp16.gguf" --outtype f16
  echo "[quantize] seed $S ..."
  "$PKG/llama.cpp/build/bin/llama-quantize" \
    "$OUT/v5_s$S-fp16.gguf" "$OUT/v5_s$S-Q8_0.gguf" Q8_0
  rm -f "$OUT/v5_s$S-fp16.gguf"
  echo "[sha256] seed $S:"
  sha256sum "$OUT/v5_s$S-Q8_0.gguf"
  echo "[done] seed $S"
done
echo "ALL_REGEN_DONE"
sha256sum "$OUT"/*.gguf
