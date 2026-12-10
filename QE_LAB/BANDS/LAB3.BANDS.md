## **LAB #3**
### **Electronic band structure**

[Back to the QE lab contents](../README.md) · Post-processing: [`QE_LAB.ipynb`](../QE_LAB.ipynb), section 3

Files of this lab (folder `BANDS`):

| File | What it is |
|---|---|
| `input.2.scf` | step 1: self-consistent calculation (the same as in LAB #2) |
| `input.5.bands` | step 2: eigenvalues along a path of high-symmetry k-points |
| `input.6.pp` | step 3: input of the post-processing program `bands.x` |
| `output.scf`, `output.bands`, `output.pp`, `C_bands.dat*` | reference outputs |
| `bands.py` | script that plots the band structure → `bands.png` |
| `job` | runs all steps: `bash job` |

Before the band calculation we need a single-point self-consistent field calculation for the relaxed structure:
```
pw.x < input.2.scf > output.scf
```
The next step is the band calculation. It is non-self-consistent in the sense that it uses the ground-state electron density, Hartree and exchange-correlation potentials determined in the previous step. `pw.x` only finds the Kohn–Sham eigenvalues and eigenfunctions for the given k-points, without updating the Hamiltonian. We need to specify the k-points for which we want to calculate the eigenvalues and the number of bands `nbnd` (empty bands are needed to see the conduction band).

> **Important.** `ecutwfc` (and `ecutrho`), the structure, `prefix` and `outdir` must be the **same** in the scf and bands steps. In the original version of this lab the cutoffs were different (90 Ry in scf, 50/400 Ry in bands). Now all steps use 60 Ry, the value chosen in [LAB #1](../OPT/LAB1.OPT.md).

```
pw.x < input.5.bands > output.bands
```

### **The k-path**
In `input.5.bands` the path is given in the `crystal_b` format: the coordinates of the corners of the path in units of the reciprocal lattice vectors and the number of points on the segment that starts at this corner.
```
K_POINTS {crystal_b}
8
  0.000 0.000 0.000  30  ! G
  0.500 0.000 0.000  30  ! X
  0.500 0.500 0.000  20  ! M
  0.000 0.000 0.000  40  ! G
  0.500 0.500 0.500  30  ! R
  0.500 0.000 0.000   1  ! X  (jump X|M: no points between them)
  0.500 0.500 0.000  20  ! M
  0.500 0.500 0.500   1  ! R
```

> **Which Brillouin zone?** The labels of the k-points depend on the **cell** used in the calculation. We use the 8-atom **simple cubic** cell of diamond, so the Brillouin zone is simple cubic with the points Γ (0,0,0), X (½,0,0), M (½,½,0), R (½,½,½), and the standard path is Γ–X–M–Γ–R–X|M–R. The points L, X, W, K, U that you see in textbooks belong to the face-centred cubic Brillouin zone of the 2-atom primitive cell (`ibrav = 2`). In the original version of this lab the fcc labels were used with the cubic cell, which was incorrect.
>
> Because the cubic cell is 4 times larger than the primitive one, its Brillouin zone is 4 times smaller and the bands are "folded": you see 4 times more bands than in the textbook picture of diamond. The physics (band gap, band widths) is the same. You can find a standard path for any structure with the [SeeK-path](https://www.materialscloud.org/work/tools/seekpath) tool.

### **Post-processing**
To get the data in a convenient form, use the `bands.x` program with `input.6.pp`:
```
bands.x < input.6.pp > output.pp
```
`bands.x` writes the file `C_bands.dat.gnu` (two columns: the distance along the path and the energy in eV; the bands are separated by empty lines) and prints in `output.pp` the positions of the high-symmetry points (`high-symmetry point: ... x coordinate ...`).

Now plot the band structure:
```
python3 bands.py
```
The script reads `C_bands.dat.gnu`, the labels from `input.5.bands` and the top of the valence band from `output.scf`, and saves `bands.png`. Valence bands are blue, conduction bands red; the energy is measured from the valence band maximum (VBM).

For diamond PBE gives an **indirect** band gap of 4.16 eV: the VBM is at Γ and the CBM is on the Γ–X line (in our picture at about 57 % of the Γ–X segment). The experimental gap is 5.47 eV.

> **Band folding in practice.** In the fcc zone of diamond the CBM lies at ≈ 0.75 of the Γ–X(fcc) line. The fcc X point (1,0,0)·2π/a is a reciprocal lattice vector of the cubic cell, so in the cubic cell it is folded onto Γ, and the CBM appears at 1 − 0.75 ≈ 0.25·2π/a on the Γ–X(sc) line. For the same reason the lowest conduction band at Γ in our plot (4.79 eV, 4-fold degenerate) comes from the fcc X point, while the "true" direct gap of diamond at Γ (Γ25' → Γ15) is the triply degenerate level at 5.6 eV (experiment: 7.3 eV).

## HOMEWORK
(一). Modify the python script to obtain a nice electronic band structure.

(二). Modify the script to plot the band structure and the density of states (from [LAB #2](../DOS/LAB2.DOS.md)) together, side by side with a common energy axis. An example is in the notebook [`QE_LAB.ipynb`](../QE_LAB.ipynb).

(三). (Advanced) Calculate the band structure of diamond with the 2-atom primitive cell (`ibrav = 2`, `celldm(1)` = a in bohr) along the fcc path Γ–X–W–K–Γ–L–U–W–L–K and compare it with the folded bands of the cubic cell.
