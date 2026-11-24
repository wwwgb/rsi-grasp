#!/usr/bin/env bash
set -euo pipefail

cd "$(dirname "$0")/.."
PYTHON=${PYTHON:-python3}
export RSI_ARTIFACTS=${RSI_ARTIFACTS:-"$PWD/.rsi-private/v3-flash"}
export RSI_MODEL=deepseek-flash RSI_TEMPERATURE=0.8 RSI_MAX_TOKENS=32768

mkdir -p "$RSI_ARTIFACTS/logs"
tags=(v3_independent_1 v3_iterative_1 v3_independent_2 v3_iterative_2)
for tag in "${tags[@]}"; do
  if [[ -e "$RSI_ARTIFACTS/runs/$tag" || -e "$RSI_ARTIFACTS/logs/$tag.log" ]]; then
    printf 'Run already exists: %s\n' "$tag" >&2
    exit 1
  fi
done

pids=()
for tag in "${tags[@]}"; do
  search=${tag#v3_}
  search=${search%_*}
  run_args=(--proposer http --matched-budget --isolate-policies --gate C4
            --search "$search" --rounds 20 --split A --max-diff 20 --tag "$tag")
  if [[ -n ${RSI_PREFIX_ARTIFACTS:-} ]]; then
    run_args+=(--resume-from "$RSI_PREFIX_ARTIFACTS/runs/$tag")
  fi
  "$PYTHON" -u -B code/loop.py "${run_args[@]}" \
    > "$RSI_ARTIFACTS/logs/$tag.log" 2>&1 &
  pids+=("$!")
done

failed=0
for index in "${!pids[@]}"; do
  if ! wait "${pids[$index]}"; then
    printf 'Run failed: %s\n' "${tags[$index]}" >&2
    failed=1
  fi
done
if [[ $failed -ne 0 ]]; then
  exit 1
fi
"$PYTHON" -B code/experiment_v3.py lock-finalists
