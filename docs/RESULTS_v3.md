# v3 matched-budget results

All candidates were generated with `deepseek-flash`. CaPV0 scored 34/100 on the new holdout.
Gains compare each finalist with CaPV0 on the same split.

| Procedure | Run | Selected round | Dev gain (pp) | Holdout success | Holdout gain (pp) | Gain gap (pp) |
| --- | ---: | ---: | ---: | ---: | ---: | ---: |
| Independent | 1 | 12 | +22 | 56/100 | +22 | +0 |
| Iterative C4 | 1 | 2 | +60 | 92/100 | +58 | -2 |
| Independent | 2 | 1 | +22 | 56/100 | +22 | +0 |
| Iterative C4 | 2 | 4 | +61 | 98/100 | +64 | +3 |

Each procedure has two independent model runs.

- **Independent** averaged +22.0 pp with a range of +22 to +22 pp.
- **Iterative C4** averaged +61.0 pp with a range of +58 to +64 pp.

Offline verification replayed the C4 decisions and checked the four finalist hashes.

## Budget and failure counts

| Run | Requests | Full dev evals | Zero flips | Duplicate | Invalid | API error | Input tokens | Output tokens | Token records | Minutes | Estimated cost |
| --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| v3_independent_1 | 20 | 13 | 0 | 0 | 7 | 0 | 30920 | 123512 | 20 | 18.5 | $0.07–$0.15 |
| v3_iterative_1 | 20 | 20 | 0 | 0 | 0 | 0 | 36829 | 93575 | 20 | 18.7 | $0.06–$0.12 |
| v3_independent_2 | 20 | 13 | 0 | 0 | 7 | 0 | 30920 | 118618 | 20 | 16.2 | $0.07–$0.14 |
| v3_iterative_2 | 20 | 20 | 10 | 0 | 0 | 0 | 35640 | 103041 | 20 | 19.2 | $0.06–$0.13 |

Token totals cover responses that reported usage. Output tokens include reasoning where reported by the provider.
Cost ranges apply the off-peak and peak rates for `deepseek-flash` to reported tokens. [DeepSeek rate card](https://api-docs.deepseek.com/quick_start/pricing/)
