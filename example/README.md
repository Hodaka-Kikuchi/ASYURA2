# Example: CsFeCl₃

This directory contains a single-crystal data set of CsFeCl₃ measured on
HODACA (2023 commissioning, experiment 5). It can be used to check an
installation and to reproduce constant-energy maps and dispersion slices of
CsFeCl₃.

CsFeCl₃ is hexagonal (a = 7.187 Å, c = 6.017 Å). The scattering plane is
spanned by U = (1, 1, 0) and V = (0, 0, 1).

## Files

| File | Content |
|---|---|
| `v4_exp05_mergedata.dat` | sample scans (C2 scans at energy transfers from −0.4 to 6.9 meV), merged into one file with all SPICE columns |
| `v4_exp_calibration.dat` | vanadium energy scan through the elastic line (−0.5 to 0.5 meV) |
| `v4_exp05.ini` | SPICE UB file: lattice parameters, UB matrix and the reference reflection (0, 0, 1) |
| `v4_exp05_param.csv` | ASYURA Sample Information (lattice, N_mcu = 1, U, V, labels, reference reflection) |

## Reproducing the maps (ASYURA 4.1.1)

1. **Dataset Information → ForeGround Data File(s) → select**:
   `v4_exp05_mergedata.dat`.
2. **Calibration Data File → select**: `v4_exp_calibration.dat`, then **fit**.
3. **Sample Information → load param**: `v4_exp05_param.csv`.
   (Alternatively, **initialize** with `v4_exp05.ini` and enter U = (1, 1, 0),
   V = (0, 0, 1), the labels H and L, and N_mcu = 1.)
4. **load data file(s)**.
5. **AnalysisHub → Single Crystal → Slicing Mode**: click **auto bin**, then set

   | | min | max | bin |
   |---|---|---|---|
   | H (along U) | −0.27 | 1.30 | 0.05 |
   | L (along V) | −1.39 | 2.17 | 0.05 |

   Keep the ℏω settings proposed by **auto bin** (with **ℏω cell** off, the
   default, the measured energy transfers are grouped automatically) and
   leave the smoothing windows (δU, δV) empty. Click **re-bin**.
6. **3D view**: move the ℏω slider to browse the constant-energy maps; the
   constant-H and constant-L slices give the dispersion along (0, 0, l) and
   (h, h, 0).

**auto bin** proposes bin widths of about 0.03 (H) and 0.04 (L) r.l.u. The
wider bins above avoid empty cells without smoothing.

## Check of the reciprocal-space conversion

The (h, k, l) values that ASYURA calculates for the reference channel (D12)
agree with the `h`, `k`, `l` columns written by SPICE to within 10⁻³ r.l.u.
for all 3,778 points of `v4_exp05_mergedata.dat`.
