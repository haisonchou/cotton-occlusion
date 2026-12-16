# E24 — Leaf-area matching

## Purpose
Scale up leaf length to match the green fraction of real imagery, observe how the white/green composition and nadir OB change on 6/30 and 7/30; test whether the July composition difference is caused by underestimated leaf area.

## Setup
Same dates and accumulated temperature as E05/E25; leaf_scale=1.0/1.25/1.5/1.75/2.0/2.5/3.0/4.0; close/far cameras; nadir and 45° along-row; 384², seed 0; image green comes from the 14 plot-strip full-resolution protocol of E25.

## Results
Matching green fraction by date/camera:

| date | camera | image_green | best_leaf_scale | model_green | model_white | model_wg | image_white | image_wg | wg_ratio | OB_nadir |
|---|---|---|---|---|---|---|---|---|---|---|
| 2024-06-30 | close | 0.880 | 4.000 | 0.694 | 0.000 | 0.000 | 0.005 | 0.006 | 0.000 | 0.000 |
| 2024-06-30 | far | 0.880 | 4.000 | 0.619 | 0.000 | 0.000 | 0.005 | 0.006 | 0.000 | 0.000 |
| 2024-07-30 | close | 0.327 | 1.750 | 0.321 | 0.003 | 0.009 | 0.022 | 0.062 | 0.147 | 0.091 |
| 2024-07-30 | far | 0.327 | 2.500 | 0.351 | 0.000 | 0.001 | 0.022 | 0.062 | 0.009 | 0.010 |

All scales for 7/30 (nadir/45):

| camera | leaf_scale | LAI | el | model_white | model_green | model_wg | OB |
|---|---|---|---|---|---|---|---|
| close | 1.000 | 2.318 | 90.000 | 0.043 | 0.162 | 0.209 | 0.843 |
| close | 1.000 | 2.318 | 45.000 | 0.070 | 0.118 | 0.374 | 1.482 |
| far | 1.000 | 2.318 | 90.000 | 0.026 | 0.109 | 0.192 | 0.773 |
| far | 1.000 | 2.318 | 45.000 | 0.047 | 0.091 | 0.339 | 1.333 |
| close | 1.250 | 3.622 | 90.000 | 0.019 | 0.223 | 0.077 | 0.438 |
| close | 1.250 | 3.622 | 45.000 | 0.047 | 0.171 | 0.217 | 1.215 |
| far | 1.250 | 3.622 | 90.000 | 0.011 | 0.154 | 0.069 | 0.393 |
| far | 1.250 | 3.622 | 45.000 | 0.032 | 0.133 | 0.196 | 1.088 |
| close | 1.500 | 5.215 | 90.000 | 0.008 | 0.274 | 0.029 | 0.223 |
| close | 1.500 | 5.215 | 45.000 | 0.033 | 0.218 | 0.132 | 1.000 |
| far | 1.500 | 5.215 | 90.000 | 0.005 | 0.193 | 0.025 | 0.188 |
| far | 1.500 | 5.215 | 45.000 | 0.024 | 0.174 | 0.121 | 0.915 |
| close | 1.750 | 7.098 | 90.000 | 0.003 | 0.321 | 0.009 | 0.091 |
| close | 1.750 | 7.098 | 45.000 | 0.023 | 0.261 | 0.082 | 0.809 |
| far | 1.750 | 7.098 | 90.000 | 0.002 | 0.231 | 0.009 | 0.087 |
| far | 1.750 | 7.098 | 45.000 | 0.018 | 0.212 | 0.079 | 0.779 |
| close | 2.000 | 9.271 | 90.000 | 0.001 | 0.366 | 0.003 | 0.033 |
| close | 2.000 | 9.271 | 45.000 | 0.016 | 0.302 | 0.051 | 0.643 |
| far | 2.000 | 9.271 | 90.000 | 0.001 | 0.269 | 0.003 | 0.033 |
| far | 2.000 | 9.271 | 45.000 | 0.014 | 0.251 | 0.053 | 0.663 |
| close | 2.500 | 14.486 | 90.000 | 0.000 | 0.447 | 0.000 | 0.008 |
| close | 2.500 | 14.486 | 45.000 | 0.008 | 0.380 | 0.022 | 0.416 |
| far | 2.500 | 14.486 | 90.000 | 0.000 | 0.351 | 0.001 | 0.010 |
| far | 2.500 | 14.486 | 45.000 | 0.008 | 0.328 | 0.025 | 0.474 |
| close | 3.000 | 20.860 | 90.000 | 0.000 | 0.524 | 0.000 | 0.000 |
| close | 3.000 | 20.860 | 45.000 | 0.004 | 0.454 | 0.008 | 0.211 |
| far | 3.000 | 20.860 | 90.000 | 0.000 | 0.440 | 0.000 | 0.000 |
| far | 3.000 | 20.860 | 45.000 | 0.005 | 0.409 | 0.011 | 0.304 |
| close | 4.000 | 37.085 | 90.000 | 0.000 | 0.694 | 0.000 | 0.000 |
| close | 4.000 | 37.085 | 45.000 | 0.000 | 0.598 | 0.000 | 0.010 |
| far | 4.000 | 37.085 | 90.000 | 0.000 | 0.619 | 0.000 | 0.000 |
| far | 4.000 | 37.085 | 45.000 | 0.001 | 0.570 | 0.001 | 0.064 |

## Conclusion
Matching the image green fraction on 30 July requires leaf_scale≈1.75 (close) / 2.50 (far); at this point the white fraction is instead too low (ratio of model W/(W+G) to image: 0.147 / 0.009), indicating that increasing leaf area alone cannot explain the original 3.4× composition difference; on 6/30 even leaf_scale=4 does not reach the image green fraction (model 0.694 vs image 0.880), and coverage/leaf-area construction and boll number overestimation (21%) etc. still need to be handled separately.

## Limitations
leaf_scale only changes leaf length, not leaf number/boll number/boll position; single seed; image white segmentation is sensitive to threshold; the 21% boll number overestimation is not simulated separately; close/far are parameterized camera models, not real oblique views.

## Reproduction and artifacts
Run `python experiments\E24_leaf_area_match\run.py`, then `python tools\make_r5_tables.py`; tables `T31_leaf_area_match.csv`, `T44_leaf_area_match_fit.csv`.
