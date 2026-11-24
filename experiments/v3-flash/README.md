# Flash v3 reproducibility archive

This folder contains the four locked finalist sources, all eighty round decisions and available usage measurements, the final score table input, and the holdout's hash and read receipt. The development split is in `code/split.json`. Candidates are recorded inline in the round traces. The local execution workspace retains raw model replies and the holdout seed file.

Run the offline verification and regenerate the main table from the repository root.

```bash
python3 code/report_v3.py experiments/v3-flash
```
