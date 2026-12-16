# E26_camera_20m_check

**Check the close/far camera models using measured composition from 20 m orthoimagery (R5-E10)**

## Purpose
Using the three-date real image fractions recomputed in E25, compare the 1.6 m/45° and 20 m/3.8° models on nadir white/green/W/(W+G) for the three dates; this is only a nadir consistency and composition check and cannot replace oblique-view validation.

## Inputs
- E25 `out/e05_measured.csv` (14 plot-strip visible light, full resolution)
- Same date/accumulated temperature/defoliation settings as E05 (6/30 full, 7/30 full, 9/30 defoliation 95%)
- seed 0, 384²

## Outputs
- `out/camera_20m_check.csv`

## Run
```powershell
python experiments\E26_camera_20m_check\run.py
```
