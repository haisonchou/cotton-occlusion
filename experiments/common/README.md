# Common frozen inputs

## `field_params.csv`

The E27, E28, E29 and E32 render scripts derive the base canopy parameters from
the Changji field measurements in `src/scripts/fieldcal.py`.  The raw field
dataset is **not** redistributed here (see `docs/data_availability.md`).  To let
the render experiments run without it, this CSV freezes the scalar values that
`field_params()` consumes:

| column | field quantity |
|---|---|
| `density_plants_m2` | plant density, plants m^-2 |
| `nodes` | main-stem nodes |
| `internode_cm` | mean internode length (cm) |
| `leaf_angle_deg` | leaf inclination (deg) |
| `branch_angle_deg` | fruiting-branch inclination (deg) |
| `blade_width_mm` | blade width (mm) |
| `bolls_per_plant` | bolls per plant |
| `height_cm` | plant height (cm) |

The values are derived statistics computed with the same definitions as E01:
plant 1 internodes, median leaf/branch inclination, median blade width and
1.5 m x 2.05 m quadrats.  They are not raw data.

### How it is used

Each render entry point checks `DATA_ROOT` (and the presence of `data/changji`).
If the raw dataset is available it calls `read_field()`; otherwise it calls
`read_field_params("experiments/common/field_params.csv")`.  The two paths give
identical `Params` values (verified for E28 and E29; see the release notes).

E01-E26 still read the raw field data and are unchanged.  E31/E33 do not render
and read the E28 frozen features directly.
