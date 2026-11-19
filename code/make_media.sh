#!/usr/bin/env bash
# 批量生成复核用录像: 先跑主实验, 再跑这个.
# 每次只跑一个 highlights, 避免多个 MuJoCo 渲染进程抢内存.
set -u
PY=${PY:-/usr/bin/python3}
cd "$(dirname "$0")"

rec () {
  echo "== $*"
  $PY highlights.py "$@" 2>&1 | grep -vE "AdroitHand|shader cache|libGL|MESA"
}

# 1) 真正有用的改动: C4 第 1 轮 (31% -> 53%, 门控唯一接受的)
rec --run v2_c4 --round 1 --kinds gained --max 2

# 2) 全接受条件下的大改动: C3 第 1 轮 (+18) 与第 3 轮 (+25/-11, 边改边坏)
rec --run v2_c3 --round 1 --kinds gained --max 1
rec --run v2_c3 --round 3 --kinds gained,lost --max 1

# 3) 被门控拒掉的灾难补丁: C4-crash 第 8 轮 (+4/-23) 与第 11 轮 (+3/-23)
rec --run v2_c4crash --round 8 --kinds lost --max 2
rec --run v2_c4crash --round 11 --kinds lost --max 1

# 4) 被接受但当天就掉分的: C4-crash 第 9 轮 (+27/-17)
rec --run v2_c4crash --round 9 --kinds lost --max 1

echo
echo "完成. 索引在各 runs/media/*_index.json"

# 5) C3 崩盘: 第 19 轮 (dev 41%->25%, sealed 35%->17%)
rec --run v2_c3 --round 19 --kinds lost --max 1

# 6) 补录: 上一轮因渲染后端冲突漏掉的 C4-crash 第 11 轮
rec --run v2_c4crash --round 11 --kinds lost --max 1
