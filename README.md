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
- Vanadium calibration of channel efficiencies and final-energy offsets;
  detector mask.
- Conversion to (h, k, l, ℏω) with the SPICE UB matrix, including sample tilts.
- **Slicing Mode**: grid binning in (U, V, ℏω) or (|Q|, ℏω) using the ratio of
  sums; 3D slices, 2D maps, 1D cuts and cuts along arbitrary directions.
- **Scattering Mode**: scatter plots of the unbinned data with range and
  isolation filters.
- **TAS Mode**: one-dimensional scans of a single analyzer-detector channel.
- Window smoothing, background subtraction ("pixel" and "detector" modes) and
  detailed-balance correction (χ'').
- Scan simulation, counting-time estimation, angle calculator and conversion
  tools; export of maps and cuts as CSV files.

## Documentation

- [User manual](docs/manual.md)
- [Developer notes](docs/developer_notes.md) – code organization

## Running ASYURA

Standalone applications for Windows and macOS are distributed by the HODACA
team. To run from source (Python 3.11 or later):

```bash
pip install numpy scipy matplotlib sympy Pillow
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
| 4.1.1 | Bug fixes, example data and user manual. |
| 4.1.0 | Conversion to (h, k, l) with the SPICE UB matrix read from the data files. Bins, cuts and smoothing windows use the ratio of sums (summed counts and summed efficiency-corrected monitors). Faster smoothing, data loading and scan simulation. |
| 4.0 | Conversion to (h, k, l) with a UB matrix calculated by ASYURA, including sample tilts. If U and V were entered in the opposite order to scattering vectors 1 and 2 in SPICE, maps could be mirrored as in 3.x. |
| 3.x | Conversion without the UB matrix: the in-plane axes were built from the entered U and V vectors alone. Depending on the order in which U and V were entered, the resulting coordinate system could be left-handed instead of right-handed and thus inconsistent with the SPICE UB matrix; maps made with 3.x can therefore be mirrored with respect to the crystal axes [e.g., (h, h, 0) shown as (−h, −h, 0)]. |

## Citation

If you use ASYURA, please cite:

- H. Kikuchi *et al.*, "ASYURA: Data Analysis Software for the Multiplexing
  Spectrometer HODACA", J. Phys. Soc. Jpn. (submitted).
- H. Kikuchi *et al.*, J. Phys. Soc. Jpn. **93**, 091004 (2024) (HODACA).

## Contact

Please open an issue on GitHub.
