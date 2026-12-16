# E06 — Resolution convergence

## Purpose
Verify the effect of rendering resolution on OB.

## Setup
Reference configuration; 128/192/256/384/512/768 px; nadir and 45°.

## Results
| res | el | OB |
|---|---|---|
| 128.000 | 90.000 | 0.307 |
| 128.000 | 45.000 | 0.893 |
| 192.000 | 90.000 | 0.301 |
| 192.000 | 45.000 | 0.874 |
| 256.000 | 90.000 | 0.301 |
| 256.000 | 45.000 | 0.871 |
| 384.000 | 90.000 | 0.303 |
| 384.000 | 45.000 | 0.877 |
| 512.000 | 90.000 | 0.304 |
| 512.000 | 45.000 | 0.874 |
| 768.000 | 90.000 | 0.302 |
| 768.000 | 45.000 | 0.875 |

## Conclusion
OB is stable from 192 px onward; the main text uses 384².

## Limitations
Convergence was tested only for the reference configuration.

## Reproduction and artifacts
Run `python experiments\E06_resolution_convergence\run.py`; table `T06_convergence.csv`.
