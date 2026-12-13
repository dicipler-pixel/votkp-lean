# Which part of the half-reflection rule survives?

Jeromie Beasley · Zero Hour · 13 December 2026

**The original 41 labels separate under the widest-span rule. The separation fails across all eligible optical tables.** Every source tied for widest span passes on the original 81-point grid when eligibility is checked over the interpolation interval. Changing the source while keeping the wavelength grid fixed produces six misses. Changing to individual wavelengths produces 65 misses among 1,271 entries of the actual mixer. The original statement concerns averages.

![Mean scores for the four symbols with exceptions, plus two comparison labels](reflection.svg)

The chart shows the four symbols with 81-point exceptions and the two highest-scoring negative labels. Closely spaced values are offset vertically. The [full table](visible.csv) includes all 41 symbols. Each point represents one table of constants. Some are fitted or theoretical. File counts do not count independent measurements.

## Which calculation?

[The vacuum disk paper, §9](../../paper/votkp_vacuum_disk_v1/votkp_vacuum_disk_v1.md) and [OPTICS-01](../2026-11-07/scripts/optics_01.py) use the mean of 81 reflection scores from 380 through 780 nm. The [mixer export](../../paper/votkp_vacuum_disk_v1/mixer_film_src/mixer/mixer_data_01.py) stores n and k rounded to four decimals at 31 points from 400 through 700 nm. Keep the original six negative labels B, C, Ge, Se, Si and Te. The other 35 are the positive class in this particular test. This preserves the author's classification convention without deciding how metalloids should be grouped.

| Input or change | Result at half |
|---|---|
| Archived 31-point mixer averages | 41/41 agree. Te is 0.494009 and Nb is 0.502641. |
| Archived individual samples | 65/1,271 disagree across eight elements. [Counts](mixer.txt) |
| Strictly increasing tables across their entire ranges, 81 points | 209 files for 40 elements, five misses. Nb has no eligible file. The widest Zr file under this rule misses. |
| Require ordering only over the visible interpolation interval, 81 points | 215 files for 41 elements, six misses. All 66 widest-span files including ties agree. |
| Same 215 files, 31 points | Seven misses. A calculated Ta table crosses when the sampling interval changes. |

**Why there are two eligibility rules.** The [initial plan](design.md) rejected any malformed wavelength ordering, even well outside the band. Six files had a repeated or reversed wavelength outside the used interval. The [second calculation](exact.py) admits them only when the visible interpolation is unambiguous. This restores Nb and the widest Zr source. The seventh rejected file, Cu/Brimhall, lacks visible coverage. We retain both results. The archived loader picked the first file encountered in a span tie. Lexicographic order can select another file. [The original strict replay](tracks.txt) lists ties, exclusions and disagreements with the stored tracks.

## What actually failed?

| File group | Mean R, 81 points | Interpretation |
|---|---:|---|
| [Palm et al.](https://doi.org/10.1021/acsphotonics.8b01243), Zr, Ti, V | 0.315509, 0.410848, 0.414878 | Constants for 200 nm annealed films in the database. |
| [Rakić et al.](https://doi.org/10.1364/AO.37.005271), W | 0.493744, 0.494687 | Two model fits to optical data. |
| [Weaver et al.](https://doi.org/10.1103/PhysRevB.12.1293), W | 0.496097 | Added by the visible-only ordering check. |
| [Werner et al.](https://doi.org/10.1063/1.3243762), Ta | 0.519257 | DFT table. Only the 31-point mean misses, at 0.462401. |

A different global threshold cannot rescue the ranking on the full table set. For example the [Ge 20 nm film](https://doi.org/10.1016/j.mssp.2018.03.003) scores 0.489671, higher than the Zr film scored as positive by label. The records differ in preparation, thickness and method. No matched intervention on the same specimen was made.

## What the disk says exactly

For one interface from unit refractive index at normal incidence let

$$R(n,k)=\frac{(n-1)^2+k^2}{(n+1)^2+k^2}.$$

For positive n, R exceeds half precisely when (n−3)²+k² exceeds 8. The real axis k = 0 recovers the polynomial n²−6n+1 and the upper root 3+2√2. At fixed n, raising k² increases R. An intensity of 1/9 can come from real indices 2 or 1/2 with opposite reflection amplitudes.

[The five Lean declarations](../../VOTKP/VisibleWall.lean) cover this algebra. The [false control](../../FalseControls/VisibleWall.lean) tests the extension of the real-axis rule to n = k = 3. A single-interface calculation on effective constants does not model a finite film's two surfaces. The numerical tables cannot assign a storage time, a photon count or an ionization energy to a reflection amplitude. See the [separate ionization replay](https://github.com/dicipler-pixel/elemental-peeling-lean/blob/dd385ed9df9d20f1631ededbd5cebef429a6dada/EXTENDED_WINDOWS.md).

## Reproduce

Run from this folder with Python 3.12, standard assertions enabled. The first check uses the archived mixer only. The database is [M. N. Polyanskiy's refractiveindex.info database](https://github.com/polyanskiy/refractiveindex.info-database/tree/e6d15e364f70de1cad8a96a20f75689f2fba8b21), CC0. The original table references and sample comments can be read under `database/data/main/` followed by the file path in the table.

    python mixer.py
    python -m pip install -r requirements.txt
    git clone --no-checkout https://github.com/polyanskiy/refractiveindex.info-database.git ../optical-source
    git -C ../optical-source checkout --detach e6d15e364f70de1cad8a96a20f75689f2fba8b21
    bash replay.sh ../optical-source

The [strict calculation](tracks.py) uses NumPy and checks against the complex reflection formula. The second uses fractions for wavelengths, interpolation, scores and threshold decisions. All 209 common file means agree within 10⁻¹² and classifications match. The [exact receipt](exact.txt) lists the six additional files and every miss. The 31- and 81-point calculations change the interval and spacing together. Neither isolates which change mattered. This AI-assisted source audit is exploratory.
