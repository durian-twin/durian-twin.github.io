#!/bin/bash
# Dựng lần lượt 3 video (CPU, nice 10, trần RAM 1800M). Mỗi video một lượt, không chạy song song.
cd /path/to/durian
export CUDA_VISIBLE_DEVICES=""
for k in 1 2 3; do
  echo "== ca $k $(date +%T)"
  experiments/problem_4_3d_association_tracking/125_drift_fix_many_trees/cap.sh 1800M .venv/bin/python work/cf_demo/tools/render_process.py $k || echo "LỖI ca $k"
done
echo "== XONG $(date +%T)"
