#!/usr/bin/env bash
set -euo pipefail

cd "$(dirname "$0")"
stage=$(mktemp -d)
trap 'rm -rf -- "$stage"' EXIT
engine=${TECTONIC:-tectonic}
python=${RSI_PDF_PYTHON:-python3}

"$engine" "$@" --outdir "$stage" rsi-final-report.tex
"$engine" "$@" --outdir "$stage" rsi-poster.tex
"$python" - "$stage" <<'PY'
from pathlib import Path
import sys

from pypdf import PdfReader, PdfWriter

stage = Path(sys.argv[1])
report = stage / "rsi-final-report.pdf"
poster = stage / "rsi-poster.pdf"
if not 1 <= len(PdfReader(report).pages) <= 6:
    raise SystemExit("Report exceeds the course page limit")
if len(PdfReader(poster).pages) != 1:
    raise SystemExit("Poster must fit on one sheet")

writer = PdfWriter(clone_from=report)
clips = {
    "A - Tabletop recovery.mp4": "../../media/flash_c4_seed2290_comparison.mp4",
    "B - Elevated recovery.mp4": "../../media/flash_elevated_gain_s2754.mp4",
    "C - Rejected regression.mp4": "../../media/flash_clear_regression_s3415.mp4",
    "D - Release comparison.mp4": "../../media/flash_release_difference_s2570.mp4",
    "E - Bowl grasp recovery (manual).mp4": "../../experiments/libero-demo/presentation/dev_000-manual-comparison.mp4",
    "F - Bowl placement recovery (manual).mp4": "../../experiments/libero-demo/presentation/dev_002-manual-comparison.mp4",
    "G - Drawer opening (manual).mp4": "../../experiments/libero-demo/presentation/dev_052-drawer-comparison.mp4",
}
for title, filename in clips.items():
    writer.add_attachment(title, Path(filename).read_bytes())
writer.write(Path("../../output/pdf") / report.name)
PY
cp "$stage/rsi-poster.pdf" ../../output/pdf/rsi-poster.pdf
