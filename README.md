# ASYURA

**ASYURA** (Advanced SYstem for User data Reduction and Analysis) is the data
reduction, visualization and analysis software for **HODACA**, the
multiplexing cold-neutron spectrometer at the JRR-3 research reactor (C1-1).

HODACA records 24 analyzer-detector channels at a fixed final energy of
3.635 meV. ASYURA converts these data to reciprocal-space and energy
coordinates, applies the vanadium calibration, and provides maps, cuts,
background subtraction and experiment-planning tools through a graphical
interface.

Current version: **4.1.1**

## Features

- Reads SPICE `.dat` scan files and SPICE UB `.ini` files; single-crystal and
  powder data are recognized automatically.
- Vanadium calibration of channel efficiencies and final-energy offsets.
- Conversion to (h, k, l, ℏω) with the SPICE UB matrix, including sample tilts.
- Grid binning in (U, V, ℏω) or (|Q|, ℏω) with correct propagation of counting
  statistics; 3D slices, 2D maps, 1D cuts and cuts along arbitrary directions.
- Scatter-plot display of the unbinned data with range and isolation filters.
- Window smoothing, background subtraction ("pixel" and "detector" modes) and
  detailed-balance correction (χ'').
- Scan simulation, counting-time estimation, angle calculator and conversion
  tools.
- Export of all maps and cuts as CSV files.

## Documentation

- [User manual](docs/manual.md)
- [Developer notes](docs/developer_notes.md) – code organization

## Running ASYURA

Standalone applications for Windows and macOS are distributed by the HODACA
team. To run from source (Python 3.11 or later):

```bash
pip install numpy scipy matplotlib sympy Pillow pyperclip
python ASYURA2.py
```

### Building a standalone application

```bash
# Windows
python -m PyInstaller --clean --noconsole --onedir --noupx --icon "ASYURA_logo.ico" --add-data "ASYURA_logo.ico;." "ASYURA2.py"
```

On macOS, use `--windowed` instead of `--noconsole` and
`--add-data "ASYURA_logo.ico:."` (colon instead of semicolon).

## Example data

The [`example/`](example/README.md) directory contains a CsFeCl₃ data set
(merged scan file, vanadium calibration, SPICE UB file and ASYURA sample
parameters) with step-by-step instructions and the binning settings for
reproducing the constant-energy maps.

## Tests

```bash
python -m pytest tests
```

## Version history

| Version | Main changes |
|---|---|
| 4.1.1 | **merge** keeps all columns: the data rows of all files are concatenated unchanged under the header of the first file (previously only a fixed subset of columns was written, dropping `rx`/`ry`). Files without `rx`/`ry` columns can be loaded (the tilts of the reference reflection are used). CSV exports are written as UTF-8 with ASCII headers (saving the foreground/background table failed on Windows with a non-Japanese locale). Runs on Python 3.11. In Scattering Mode, the colour bar of the 3D view no longer overlaps the ℏω tick labels. Example data and documentation added. The channel-efficiency correction is normalized to the mean vanadium intensity of the channels in use (masked channels excluded) instead of channel D12, so that the result does not depend on a single detector; all intensities change only by a common constant factor. The xMin/xMax/… boxes of the plot windows support Ctrl+A, double-click and mouse-drag selection, and copy/cut/paste. The 2D, 1D and Advanced views (and the powder 1D cuts) integrate the individual data points over the exact integration ranges instead of combining whole grid cells, whose centres lay in the range (this rounded the range to the cell boundaries). Reciprocal-space axis labels show the unit (r.l.u.). 1D cuts: Advanced **hkl vs I** labels the ticks with the correct (h, k, l) when the cut runs mainly along V (U and V were swapped), draws a cut with equal numbers of U and V bins once instead of twice, and no longer fails when both end points lie in the same bin. All 1D cuts are drawn as open circles with error bars without connecting lines; the automatic y range includes every error bar (negative intensities were hidden), stays positive on a log axis and is widened by **add** overlays; the y-axis label is χ″ for χ″ data; an empty cut or a negative width is reported instead of doing nothing. The title of the 3D-slice, 2D and scatter windows (ℏω, H, L …) is placed at the same position, centred above the plot, in all views (it overlapped the frame in the 3D constant-E slice and floated higher in the others). |
| 4.1.0 | Bins, cuts and smoothing windows use the ratio of sums (summed counts and summed efficiency-corrected monitors), giving correct statistical uncertainties; powder binning uses the same method. Much faster window smoothing, data loading and scan simulation. Fixes for buttons and save menus used before data were available, for the standalone application, and for the χ'' sign at negative energy transfer. |
| 4.0 | Conversion to (h, k, l) with the SPICE UB matrix and the reference reflection, including sample tilts. |
| 3.x | Conversion without the UB matrix: the in-plane axes were built from the entered U and V vectors alone. Depending on the order in which U and V were entered, the resulting coordinate system could be left-handed instead of right-handed and thus inconsistent with the SPICE UB matrix; maps made with 3.x can therefore be mirrored with respect to the crystal axes [e.g., (h, h, 0) shown as (−h, −h, 0)]. |

## Citation

If you use ASYURA, please cite:

- H. Kikuchi *et al.*, "ASYURA: Data Analysis Software for the Multiplexing
  Spectrometer HODACA", J. Phys. Soc. Jpn. (submitted).
- H. Kikuchi *et al.*, J. Phys. Soc. Jpn. **93**, 091004 (2024) (HODACA).

## Contact

Use **Support → contact developer** in the application, or open an issue on
GitHub.
