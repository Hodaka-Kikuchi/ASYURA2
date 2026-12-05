# ASYURA User Manual

ASYURA (Advanced SYstem for User data Reduction and Analysis) is the data
reduction and visualization software for **HODACA**, the multiplexing
cold-neutron spectrometer at JRR-3 (C1-1). HODACA has 24 analyzer-detector
channels arranged at 2° intervals, all measuring the same final energy
(E<sub>f</sub> = 3.635 meV). ASYURA converts the counts of all channels to
reciprocal-space and energy coordinates, applies the instrument corrections,
and provides maps, cuts and planning tools.

This manual describes version **4.1.1**.

---

## Contents

1. [Getting started](#1-getting-started)
2. [Input files](#2-input-files)
3. [The main window](#3-the-main-window)
4. [Quick start: a single-crystal data set](#4-quick-start-a-single-crystal-data-set)
5. [Dataset Information](#5-dataset-information)
6. [Sample Information](#6-sample-information)
7. [AnalysisHub: Single Crystal](#7-analysishub-single-crystal)
8. [AnalysisHub: Powder](#8-analysishub-powder)
9. [AnalysisHub: ScanSim, AngleCalc and Toolbox](#9-analysishub-scansim-anglecalc-and-toolbox)
10. [Saving data](#10-saving-data)
11. [Data reduction details](#11-data-reduction-details)
12. [Troubleshooting](#12-troubleshooting)

---

## 1. Getting started

### Standalone application

Standalone applications for Windows and macOS are distributed by the
HODACA team. Start the application by double-clicking it; no Python
installation is required. The first start can take some time while the
bundled libraries are unpacked.

### Running from source

ASYURA requires Python 3.11 or later and the following packages:

```
numpy  scipy  matplotlib  sympy  Pillow  pyperclip
```

Tkinter is part of the standard Python installation on Windows and macOS.

```bash
pip install numpy scipy matplotlib sympy Pillow pyperclip
python ASYURA2.py
```

The window title shows the version number (`ASYURA    ver: 4.1.1`).

---

## 2. Input files

| File | Content | Used for |
|---|---|---|
| Foreground data (`.dat`) | SPICE scan files of the sample | the data to be analyzed |
| Background data (`.dat`) | SPICE scan files for background subtraction (optional) | Sec. [5.4](#54-background-data-files) |
| Calibration data (`.dat`) | an energy scan of vanadium through the elastic line | channel efficiencies and E<sub>f</sub> offsets |
| UB file (`.ini`) | the SPICE UB configuration file | lattice parameters and the reference reflection (Peak1) |

**Single crystal or powder.** ASYURA decides this automatically from the
header of the first foreground file: single-crystal scans contain the
UB-matrix line written by SPICE.

**Columns.** ASYURA reads the columns by name from the column-header line
(`# Pt. ...`). The required columns are `Pt.`, `c2`, `a2`, `time-act`,
`e`, `ei` and `D01`–`D24`. `mcu` is the monitor. The sample tilts `rx` and
`ry` are read when present; if a file has no `rx`/`ry` columns, the tilts
are taken to be those of the reference reflection (Peak1).

Points with `time-act = 0` (an interrupted last point) are ignored.

**Merging files.** The **merge** buttons write the selected files into one
`.dat` file: the header of the first file followed by all data rows of all
files, unchanged. All files must have identical column headers; otherwise
merging stops with an error. A merged file can be loaded like any other
data file.

> Files merged with ASYURA versions earlier than 4.1.1 contain only a
> subset of the columns and no `rx`/`ry`. They can still be loaded, but
> re-merging the original scan files is recommended.

---

## 3. The main window

The window has three sections:

- **Dataset Information** – data, background and calibration files, intensity
  type, tolerances, background subtraction, detector mask and the reference
  channel.
- **Sample Information** – lattice, scattering plane, reference reflection and
  the **load data file(s)** button.
- **AnalysisHub** – tabs for **Single Crystal**, **Powder**, **ScanSim**,
  **AngleCalc** and **Toolbox**.

Plots open in separate Matplotlib windows. Data are saved from the
**Save Data (s.c.)** and **Save Data (p.)** menus.

The axis and colour ranges of a plot window can be changed in the **xMin**,
**xMax**, **yMin**, **yMax**, **zMin** and **zMax** boxes; press Enter (or
click outside the box) to apply. In these boxes, Ctrl+A (Cmd+A on macOS) or a
double click selects the whole value, dragging with the mouse selects part of
it, and Ctrl+C, Ctrl+X and Ctrl+V copy, cut and paste.

If an action cannot be performed (for example, a plot is requested before
the data have been binned), ASYURA shows a message that explains what to do
next.

---

## 4. Quick start: a single-crystal data set

1. **Dataset Information → Data File(s) → ForeGround Data File(s) → select**:
   choose the sample scan files.
2. **Calibration Data File → select**, then **fit**: choose the vanadium energy
   scan. ASYURA fits the elastic line of every channel.
3. (Optional) **BackGround Data File(s) → select**: choose the background files
   and the **Subtraction Method** (Sec. [5.6](#56-subtraction-method)).
4. **Sample Information → initialize**: choose the SPICE UB `.ini` file. This
   fills in the lattice parameters and the reference reflection (Peak1).
5. Enter the scattering-plane vectors **U1–U3**, **V1–V3**, their labels and
   **N_mcu** (the monitor to which intensities are normalized).
6. Click **load data file(s)**.
7. **AnalysisHub → Single Crystal → Slicing Mode**: click **auto bin**, adjust
   the ranges and bin widths if necessary, and click **re-bin**.
8. Use **3D view**, **2D view**, **1D view** or **Advanced** to display the
   data.

**save param** / **load param** store and restore the Sample Information
fields as a CSV file.

---

## 5. Dataset Information

### 5.1 Foreground data files

| Button | Action |
|---|---|
| select | add scan files to the list |
| Remove selected | remove the highlighted files |
| clear | empty the list |
| merge | write the listed files into one `.dat` file (Sec. [2](#2-input-files)) |

### 5.2 Calibration data file

Select the vanadium energy scan and click **fit**. For every channel *n*,
ASYURA fits a Gaussian plus a constant to the elastic line and stores

- the integrated intensity, used as the relative channel efficiency
  η<sub>n</sub>;
- the peak centre δE<sub>f</sub><sup>(n)</sup>, the deviation of the channel's
  final energy from 3.635 meV;
- the FWHM.

The calibrated final energy E<sub>f</sub><sup>(n)</sup> = 3.635 meV +
δE<sub>f</sub><sup>(n)</sup> is used both for k<sub>f</sub> and for the energy
transfer of every data point (Sec. [11.1](#111-coordinates)).

### 5.3 Intensity Type

- **S(q,ω)** – the monitor-normalized intensity. **factor** multiplies the
  background before subtraction (for example, to account for a different
  sample-environment transmission).
- **χ(q,ω)** – the detailed-balance-corrected intensity,
  χ'' ∝ (1 − exp(−ℏω/k<sub>B</sub>T)) S. **T_fg** and **T_bg** are the
  temperatures of the foreground and background data. Each data set is
  corrected at its own temperature before subtraction (Sec. [11.6](#116-detailed-balance)).

### 5.4 Background data files

Same buttons as for the foreground files. Background data are optional.

### 5.5 Tolerance

The **fg** row applies to the foreground data and the **bg** row to the
background data.

| Field | Meaning |
|---|---|
| ±δℏω (fg) | energy-transfer tolerance for grouping data into energy slices when the **ℏω cell** option is off. Empty: the spread of the calibrated E<sub>f</sub> offsets. With **ℏω cell** on, the label changes to δℏω and the value is the smoothing-window width along ℏω. |
| δU, δV | smoothing-window widths along U and V (Sec. [11.4](#114-window-smoothing)). Empty: no smoothing. The labels follow the U and V labels. |
| δQ | smoothing-window width along Q (powder). |
| ±Δℏω (bg) | energy tolerance for matching background to foreground points ("detector" mode). Empty: 0.01 meV. |
| ±δA2, ±δC2 (bg) | A2 and C2 tolerances for averaging background points ("detector" mode without **nearest**). Empty: no restriction. |

The background row has its own δU, δV and δQ, so the background can be
smoothed with a larger window than the foreground.

### 5.6 Subtraction Method

- **pixel** – the background is measured on the same C2 grid as the
  foreground and is binned in exactly the same way; the two histograms are
  then subtracted. Use this mode when the background depends on the sample
  angle (for example, Bragg tails) or when accurate uncertainties of the
  subtracted data are needed.
- **detector** – the background measured by each detector is applied to the
  foreground points of the same detector over a range of C2, assuming that the
  background does not depend on C2 in that range. With **nearest**, the
  background point at the nearest C2 is used; without it, all background
  points within the ±δA2, ±δC2 and ±Δℏω tolerances are averaged. A single
  background measurement (for example, an empty-can scan at one C2) can be
  applied to the whole foreground range.
- **trans NaN** – when checked, a cell becomes empty (NaN) if either the
  foreground or the background is missing. When unchecked, a missing
  background is treated as zero, so such cells show the unsubtracted
  foreground. Checking this option is recommended.

See Sec. [11.5](#115-background-subtraction) for the uncertainties.

### 5.7 Detector Mask

Check the channels to exclude (for example, a malfunctioning detector).
**select all** / **clear all** change all check boxes.

### 5.8 Reference angle of A2

SPICE records A2 for one reference channel; the other channels are offset in
2° steps. Choose the reference channel (default **D12**) or **arbitral** to
enter the offset of the reference angle from D12 in degrees
(D01 → −22, D12 → 0, D24 → +24).

---

## 6. Sample Information

| Field | Meaning |
|---|---|
| a, b, c, α, β, γ | lattice parameters (Å, degrees) |
| N_mcu | monitor count to which all intensities are normalized |
| U1–U3, V1–V3 | Miller indices of the two vectors that define the scattering plane |
| U label, V label | axis labels used in plots and file names |
| Reference peak1 | the reference reflection: ref H, K, L, ref c2, a2, rx, ry, Ei, Ef |

| Button | Action |
|---|---|
| initialize | read the lattice parameters and Peak1 from a SPICE UB `.ini` file |
| save param / load param | save or restore all fields as a CSV file |
| load data file(s) | read and convert all listed files |

The **UB matrix** is read from the header of the first foreground file. The
**reference reflection** (Peak1) fixes the zero of the sample rotation and of
the sample tilts. Use the `.ini` file that belongs to the same experiment as
the data files.

U and V need not be orthogonal. For display, ASYURA chooses orthogonal plot
axes in the scattering plane; for hexagonal and trigonal lattices with
(1, 0, 0) and (0, 1, 0) in the plane, it uses (1, 0, 0) and (−1, 2, 0).

---

## 7. AnalysisHub: Single Crystal

### 7.1 Slicing Mode (grid binning)

| Control | Action |
|---|---|
| min / max / bin for ℏω, U, V | grid limits and bin widths |
| ℏω cell | on: bin ℏω on a regular grid; off: group the measured energy transfers (Sec. [5.5](#55-tolerance)) |
| auto bin | set the ranges automatically from the data |
| re-bin | rebin with the current settings (no need to reload the files) |
| axis type, grid, Intensity min/max | plot appearance (linear/log colour scale) |
| clear, auto scale | clear the intensity limits / set them from the data |

Display tabs:

- **3D view** – browse constant-ℏω, constant-U and constant-V slices with a
  slider; the step equals the bin width.
- **2D view** – maps integrated over a range: U–V at fixed ℏω, and U–ℏω or
  V–ℏω at fixed V or U. The **±** fields set the integration half-widths.
- **1D view** – cuts: **ℏω vs I** at fixed (U, V), and I vs U or I vs V at fixed
  ℏω. The **add** buttons overlay further cuts on the same figure.
  Cuts are drawn as open circles with error bars (no connecting lines). If the
  I range in the main window is empty, the y range covers every point including
  its error bar, also below zero after background subtraction; an **add**
  overlay widens it when the new cut does not fit, unless the range has been set
  in the main window or in the yMin/yMax boxes. The y-axis label is χ″ when
  χ″ is selected as the Intensity Type. The same applies to the Advanced and
  powder 1D cuts.
- **Advanced** – cuts and maps along arbitrary directions:
  **hkl vs ℏω** and **hkl vs I** along a path from (h, k, l) **from** to
  **to**, and **ℏω vs I** at an arbitrary (h, k, l). **±δhkl(hor)** and
  **±δhkl(ver)** are the integration half-widths along U and V.

The 2D, 1D and Advanced views integrate the individual data points over the
given ranges, so an integration range such as U = 0.33 ± 0.05 is used exactly,
independent of the bin width (Sec. [11.3](#113-binning-and-uncertainties)). The
output bins (pixels of a 2D map, points of a 1D cut) are the bins of the grid,
including window smoothing. A half-width of 0 selects the single bin nearest to
the given centre. In the Advanced views, the points within ±δhkl of the line
from **from** to **to** are used (±0: half a bin).
- **TAS mode** – the raw counts and √N errors of one channel of the first
  foreground file, plotted against a chosen motor (**x-axis**). **detector**
  selects the channel; **add data** overlays another channel. This mode is
  useful for alignment scans and for measurements performed like a
  conventional triple-axis scan.

### 7.2 Scattering Mode (scatter plots)

Each measured point is drawn at its (U, V, ℏω) position, coloured by its
intensity; no bins are used. Options:

- **Intensity min/max** and the coordinate ranges select the points to show.
- The isolation filter (**Qr**, **±δℏω**, **min pts**) removes a point if fewer
  than **min pts** other points lie within Qr (Å⁻¹) and ±δℏω of it. This
  suppresses isolated noise and Bragg tails.
- **linear / log**, **color off**, **point size**, **grid** control the
  appearance.
- **3D view** and **2D view** show all points or the points in a slice.

---

## 8. AnalysisHub: Powder

The powder tab bins the data on a (|Q|, ℏω) grid with the same statistics as
the single-crystal mode.

- **min / max / bin** for ℏω and Q, **ℏω cell**, **auto bin**, **re-bin** as in
  Sec. [7.1](#71-slicing-mode-grid-binning).
- **2D view** – **Q vs ℏω** map.
- **1D view** – **ℏω vs I** at fixed Q ± range and **Q vs I** at fixed ℏω ±
  range, with **add** buttons. As in the single-crystal mode, the data points
  are integrated over the exact ranges.
- **TAS mode** – as in Sec. [7.1](#71-slicing-mode-grid-binning).

---

## 9. AnalysisHub: ScanSim, AngleCalc and Toolbox

### ScanSim

Simulates the region of (U, V, ℏω) or (|Q|, ℏω) covered by a planned scan
before the measurement.

- Single crystal: enter the A2, C2 and ℏω ranges and steps (**min / inc /
  max**) and click **const E** or the constant-U/V buttons; **add** buttons
  overlay further scans. The Sample Information must be filled in.
- Powder: enter A2 and ℏω ranges and click **simu** / **add simu**.
- **calc** estimates the counting time of the planned scan (**h**, **m**),
  taking into account the wavelength dependence of the incident flux.

A step of 0 calculates a single setting.

### AngleCalc

Calculates the instrument angles (C1, A1, C2, A2, rx, ry) for a given
(h, k, l) and ℏω using the current sample information, and warns when an
angle is outside the instrument limits.

### Toolbox

Conversions between ℏω, E<sub>f</sub>, λ, k, 2θ, d and Q, Bragg angles for
(h, k, l), and the λ/2 and 2λ harmonics.

---

## 10. Saving data

All saved files are CSV text files in UTF-8 encoding.

**Save Data (s.c.)**

| Menu item | Content |
|---|---|
| foreground / background table data | every converted data point (coordinates, ℏω, intensity, error) |
| 2D U vs V, 2D V vs ℏω, 2D U vs ℏω | the maps of the 2D view |
| 1D ℏω vs I, 1D U vs I, 1D V vs I | the cuts of the 1D view |
| advanced 2D / 1D … | the maps and cuts of the Advanced tab |
| 3D / 2D … scattering data | the points shown in the Scattering Mode |

**Save Data (p.)**: foreground/background table data, 2D Q vs ℏω, 1D ℏω vs I,
1D Q vs I.

The files contain the integration ranges and labels. A menu item can be used
only after the corresponding plot has been drawn; otherwise ASYURA explains
what to do first.

---

## 11. Data reduction details

### 11.1 Coordinates

For channel *n*, the scattering vector in the laboratory frame is

Q<sub>lab</sub> = k<sub>i</sub> − k<sub>f</sub><sup>(n)</sup>,

with k<sub>f</sub><sup>(n)</sup> calculated from the calibrated
E<sub>f</sub><sup>(n)</sup> and the energy transfer
ℏω = E<sub>i</sub> − E<sub>f</sub><sup>(n)</sup>. The channel angles are
A2<sup>(n)</sup> = A2<sub>ref</sub> + 2°(n − n<sub>ref</sub>).

Miller indices follow from the UB matrix and the inverse sample rotations,

(h, k, l) = (1/2π) (UB)⁻¹ R<sub>tilt</sub>⁻¹ R<sub>ω</sub>⁻¹ Q<sub>lab</sub>,

where the sample rotation ω and the tilts are measured from the reference
reflection (Peak1). All angles are positive for counter-clockwise rotation
seen from above. The resulting (h, k, l) agree with the values that SPICE
records for the reference channel.

### 11.2 Channel efficiency

HODACA has a single incident-beam monitor, whose count M<sub>i</sub> is
common to all 24 channels of a measurement point. Differences in detection
efficiency between the channels are corrected with the vanadium calibration:
the monitor count of each data point *i* is scaled by the efficiency of its
channel,

M<sub>i</sub><sup>eff</sup> = M<sub>i</sub> η<sub>n(i)</sub> / η<sub>ref</sub>,

where η<sub>ref</sub> is the mean of η<sub>n</sub> over the channels in use
(channels checked in the detector mask are excluded). Earlier releases used
channel D12 as the reference; the change only rescales all
intensities by a common constant.

### 11.3 Binning and uncertainties

For a bin containing the data points *i*,

I = N<sub>0</sub> Σ D<sub>i</sub> / Σ M<sub>i</sub><sup>eff</sup>,
σ<sub>I</sub> = N<sub>0</sub> √(Σ D<sub>i</sub>) / Σ M<sub>i</sub><sup>eff</sup>,

where D<sub>i</sub> are the detector counts and N<sub>0</sub> is **N_mcu**. The
counts are summed first and the normalization is applied to the sum, so the
counting statistics are propagated correctly. Integrations in the 2D, 1D and
Advanced views are one large bin containing all points in the integration
range: the converted data points themselves are selected (lo ≤ x ≤ hi), not
the grid cells whose centres lie in the range, so the range does not depend on
the bin width. (Up to commit e171ce8, whole cells were combined, which rounded the
range to the cell boundaries.) Foreground and background are
integrated over the same range and then subtracted (Sec. 11.5). The statistical uncertainties of the vanadium calibration
and of the monitor are neglected. A bin with zero counts has zero
uncertainty; take this into account when fitting.

### 11.4 Window smoothing

With δU (δV) larger than the bin width ΔU (ΔV), each cell uses all points in
a window extended by (δU − ΔU)/2 on each side, and Eqs. of Sec. 11.3 are
applied to that window. Example: bin 0.5, window 1 → the window extends 0.25
beyond each side of the cell.

Because neighbouring windows share data points, the uncertainties of
neighbouring smoothed cells are correlated. Smoothing is intended for
visualization; obtain cuts for quantitative fitting from unsmoothed data.

### 11.5 Background subtraction

The subtracted intensity is I<sub>fg</sub> − f I<sub>bg</sub> with
σ = √(σ<sub>fg</sub>² + f² σ<sub>bg</sub>²), where *f* is the **factor**
(S(q,ω)) or 1 (χ(q,ω)).

In the **detector** mode, one background measurement can be applied to many
foreground points. Its statistical fluctuations are then common to all these
points, but ASYURA treats them as independent. When the background is
comparable to the signal, the uncertainty of the subtracted intensity is
therefore underestimated. Use the **pixel** mode when accurate uncertainties
are needed.

### 11.6 Detailed balance

χ'' is obtained by multiplying the intensity and its uncertainty by
|1 − exp(−ℏω/k<sub>B</sub>T)|, using the bin-centre energy. When the
background is a measurement of the same sample at another temperature
T<sub>ref</sub>, each data set is corrected at its own temperature before
subtraction, giving χ''(T) − χ''(T<sub>ref</sub>). This equals χ''(T) when the
magnetic scattering at T<sub>ref</sub> is negligible in the region of interest
and the remaining contributions (for example, harmonic phonons) have a
temperature-independent χ''. Backgrounds that do not depend on temperature in
S (ambient background, sample environment) do not cancel and should be small
or removed beforehand.

---

## 12. Troubleshooting

| Message or symptom | Cause and remedy |
|---|---|
| A message asks for files first | Select the foreground files (and the calibration file) before **load data file(s)**. |
| "Please bin the data first" | Click **auto bin** or **re-bin** before plotting. |
| Merge stops with "column headers differ" | The selected files were written with different column sets; merge them separately. |
| Maps appear at wrong (h, k, l) | Check that the `.ini` file (Peak1) belongs to the same experiment as the data files, and that U and V are correct. |
| Empty cells in a map | The bins are smaller than the point spacing; increase the bin width or use window smoothing. |
| Very large error bars in some cells | Few counts or a small monitor in that cell; increase the bin or the integration range. |

For questions and bug reports, use **Support → contact developer** in the
application or open an issue on GitHub.
