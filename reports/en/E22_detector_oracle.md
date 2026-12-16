# E22 — Detector recall and oracle-count bias

**Question.** Is oracle counting unbiased, and does detector recall alone determine the error?

**Setup.** Detector proxy with threshold grid φ_min = 0.05–0.80 and A_min = 20–320 px², two cameras, six views, 10 seeds. Oracle decomposition at 20/50/80% open, nadir and 45° along rows, 10 seeds.

**Key numbers.**

- Oracle count bias (pp) at nadir for 20/50/80% open: **+2.1 / −2.1 / −9.8**; at 45° along rows: **+4.7 / +0.5 / −7.7**.
- At close nadir, only **3 of 45** threshold settings keep the mean error within ±10 pp; the minimum all-open recall is **0.27** (visible-open recall 0.83).
- At 20 m nadir, **no** setting meets ±10 pp.
- At oblique views many settings meet the tolerance, but this is not monotone in recall because open and closed bolls have different visibility rates.

**Interpretation.** Counting is not automatically preferable to area fraction. An oracle count is not uniformly unbiased, and a single recall number is not a sufficient statistic for the error: the view, threshold, and stage matter.

**Limitations.** The detector is a hypothetical threshold model, not a trained detector; recall is defined by visibility fraction/area, not annotations.

**Verify.** [T28](../../results/tables/T28_detector_recall_summary.csv), [T29](../../results/tables/T29_oracle_decomposition_summary.csv), [T43](../../results/tables/T43_required_recall.csv). Full report: [E22](../E22-detector-recall-oracle.md). Extra figure: [E22 oracle](../../figures/extra/E22_oracle.webp).
