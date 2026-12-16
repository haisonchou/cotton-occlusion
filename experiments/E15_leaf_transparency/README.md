# E15_leaf_transparency

**Leaf transparency control (B8)**

## Purpose
Separate the two mechanisms of "leaves occluding cotton bolls" and "leaves/stems entering the denominator": normal rendering vs. a control rendering in which non-leaf organs are not occluded by leaves. T is unchanged (still based on the area of all organs), and leaves enter the image only when visible after non-leaf organs.

## Inputs
- E01 parameter set (reference configuration: topping 15, 18.5 plants/m², full canopy)

## Outputs
- `out/leaf_transparency.csv`

## Run
```powershell
python experiments\E15_leaf_transparency\run.py
```
