# E16 — Boll-height distribution

## Purpose
Provide the distribution of open and closed bolls along canopy height and visible counts under 20%/50%/80% boll opening states, and test the premise that oracle counts are approximately unbiased.

## Setup
Reference canopy, nadir and 45° along-row, 384²; height bin width 0.2 m.

## Results
| stage | bin | open | n | vis_nadir | vis_along45 |
|---|---|---|---|---|---|
| 50pct | 1 | 1 | 28 | 9 | 15 |
| 50pct | 2 | 0 | 32 | 2 | 7 |
| 50pct | 2 | 1 | 42 | 15 | 19 |
| 50pct | 3 | 0 | 38 | 19 | 26 |

## Conclusion
At the half-open state, open bolls are concentrated in the lower two height bins, while closed bolls remain in the top layer; the visibility distribution differs from the count target distribution, and "oracle counts are approximately unbiased" is a conditional result within the model.

## Limitations
There is no independent stratified boll-opening survey in the field; only the reference configuration was used.

## Reproduction and artifacts
Run `python experiments\E16_boll_distribution\run.py`; artifact `results/tables/T17_boll_distribution.csv`.
