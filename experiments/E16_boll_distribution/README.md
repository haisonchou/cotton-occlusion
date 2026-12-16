# E16_boll_distribution

**Distribution and visibility of open/closed bolls along canopy height (B10)**

## Purpose
Provide the vertical distribution of open/closed bolls at 20%, 50%, and 80% open-boll states, as well as visible counts under top-down view and 45° along-row view,
to support the discussion of the premise that oracle counts are nearly unbiased.

## Inputs
- E01 parameter set (reference configuration, full canopy)

## Outputs
- `out/bolls_long.csv`
- `out/boll_distribution.csv`

## Run
```powershell
python experiments\E16_boll_distribution\run.py
```
