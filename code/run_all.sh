#!/usr/bin/env bash
# 全流程复现脚本. 按顺序执行, 任一步失败即停.
#
#   bash run_all.sh            # 协议验收 -> 三条件各 20 轮 -> 密封评分 -> 出图 -> 报告
#
# 注意: 最后一步 SEALED_UNLOCK=1 是全流程唯一读密封集的地方, 且只应执行一次.
set -euo pipefail
cd "$(dirname "$0")"

PY=${PY:-/usr/bin/python3}
NOISE=${NOISE:-0.01}
ROUNDS=${ROUNDS:-20}
GATES=${GATES:-"C3 C4-crash C4"}
MAX_DIFF=${MAX_DIFF:-20}          # 改动行数上限; 0 = 不设限
SPLIT=${SPLIT:-A}
SUFFIX=${SUFFIX:-v3}              # 标签后缀, 便于和 v1 的 run 区分
TAGS=()

echo "== 0. 协议等价性（必须先过，用 v1 切分复现旧数字）"
$PY tests/test_protocol.py

echo "== 1. 闭环（每条条件 $ROUNDS 轮，split=$SPLIT，max_diff=$MAX_DIFF）"
for g in $GATES; do
  tag="${SUFFIX}_$(echo "$g" | tr 'A-Z-' 'a-z_')"
  echo "-- $g -> $tag"
  $PY -u loop.py --proposer http --gate "$g" --rounds "$ROUNDS" --noise "$NOISE" \
    --split "$SPLIT" --max-diff "$MAX_DIFF" --tag "$tag" \
    | grep -v AdroitHand
  TAGS+=("$tag")
done

echo "== 2. 密封集一次性评分（唯一的读取点；同一考卷的第二次读取会被拦下）"
SEALED_UNLOCK=1 $PY final_eval.py --runs "${TAGS[@]}"

echo "== 3. 出图"
$PY plot.py --runs "${TAGS[@]}" \
  --panels runs/fig_panels.png --bars runs/fig_bars.png

echo "== 4. 报告表"
$PY report.py --runs "${TAGS[@]}" --out runs/report.md

echo "== 完成"
