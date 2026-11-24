# v3 billing interruption

On 2026-11-19 (Shenzhen time), DeepSeek returned HTTP 402 before all four runs had reached 20 generated responses. The scorer was blocked before locking finalists or reading the holdout.

| Run | Model responses | Candidates fully evaluated | Billing rejections |
| --- | ---: | ---: | ---: |
| Independent 1 | 9 | 8 | 11 |
| Independent 2 | 9 | 6 | 11 |
| Iterative 1 | 8 | 8 | 12 |
| Iterative 2 | 8 | 8 | 12 |

The entries rejected for billing are preserved in the original trace and have no candidate or usage. Under the original request-attempt interpretation the runs reached 20 attempts, but the provider interruption created an unequal generation budget. These partial runs cannot serve as the formal primary comparison.

## Formal comparison switches to Flash

After the interruption, the project owner selected `deepseek-flash` for the formal comparison. The four Flash runs start afresh. The Pro prefixes are exploratory and are excluded from finalist selection.

## Same-model recovery

The continuation protocol preserves every pre-interruption response and its decision, including malformed and duplicate candidates. It omits only the consecutive suffix of provider billing rejections because those requests never produced an output, then requests the missing responses until each run has 20 usable budget slots. Transport or parse failures unrelated to billing retain their original treatment. Keep the interrupted logs and record their SHA-256 in the continuation metadata.

The same model, thinking settings, per-request token limit, development cases, prompt, and decision rule apply. The continuation replays the baseline and recovered incumbent before generating another patch. Run timing spans separate sessions and will be disclosed. The original preregistration and the [untouched holdout hash](V3_HOLDOUT.json) remain the reference.

If a future Flash run is interrupted by billing, set `RSI_PREFIX_ARTIFACTS` to the original artifact directory and `RSI_ARTIFACTS` to a fresh one before calling `bash code/run_v3.sh`. Keep both directories. Once all runs finish and finalist sources are locked, score once according to the [v3 protocol](PREREGISTRATION_v3.md).

[DeepSeek API error codes](https://api-docs.deepseek.com/quick_start/error_codes/)
