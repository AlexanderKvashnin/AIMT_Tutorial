## **LAB #4**
### **Phonon calculations**

[Back to the QE lab contents](../README.md) · Post-processing: [`QE_LAB.ipynb`](../QE_LAB.ipynb), section 4

In `Quantum ESPRESSO`, the phonon dispersion is calculated with the `ph.x` program, which implements density functional perturbation theory (DFPT). The example is GaAs (zinc-blende structure, 2-atom fcc primitive cell, `ibrav = 2`).

Files of this lab (folder `PH`):

| File | What it is |
|---|---|
| `input.opt` | (optional) vc-relax of GaAs |
| `input.scf` | step 1: scf calculation |
| `ph.in` | step 2: DFPT on a 2×2×2 q-mesh |
| `q2r.in` | step 3: force constants in real space |
| `matdyn.in.freq` | step 4: phonon dispersion along a path |
| `matdyn.in.dos` | step 5: phonon DOS |
| `Ga.pbe-dn-kjpaw_psl.1.0.0.UPF`, `As.pbe-n-kjpaw_psl.1.0.0.UPF` | PAW pseudopotentials |
| `output.*`, `ph.out`, `GaAs.dyn*`, `GaAs.fc`, `GaAs.freq*`, `GaAs.dos`, ... | reference outputs |
| `bands.py`, `dos.py` | plotting scripts → `phonon_bands.png`, `phonon_dos.png` |
| `job` | runs all steps: `bash job` |

Here are the steps for calculating the phonon dispersion (the structure must be fully relaxed: phonons are second derivatives of the energy at the **minimum**, otherwise you get wrong or imaginary frequencies):

(一). Perform the SCF calculation with `pw.x`
```
pw.x < input.scf > output.scf
```
#### Comments
* Usually higher cutoff energies and tighter `conv_thr` are used for phonon calculations to get better accuracy.
* In the case of two-dimensional systems, use `assume_isolated = '2D'` in the `SYSTEM` namelist to avoid negative or imaginary acoustic frequencies near the Γ point. Read more [here](https://doi.org/10.1103/PhysRevB.96.075448).
* The keyword `wf_collect` used in old versions of this input is obsolete (since QE 6.x the wavefunctions are always saved in a portable format) and was removed.

(二). Calculate the dynamical matrices on a uniform mesh of q-points with `ph.x`. The input file `ph.in`:
```
&INPUTPH
  outdir = '.'
  prefix = 'GaAs'          ! the same as in input.scf
  tr2_ph = 1d-14           ! convergence threshold of the DFPT self-consistency
  ldisp = .true.           ! calculate phonons on a uniform q-mesh nq1 x nq2 x nq3
!  recover = .true.
  nq1 = 2
  nq2 = 2
  nq3 = 2
  fildyn = 'GaAs.dyn'      ! dynamical matrices: GaAs.dyn0 (list of q), GaAs.dyn1, GaAs.dyn2, ...
/
```
```
ph.x < ph.in > ph.out
```
The 2×2×2 q-mesh gives 3 irreducible q-points (`GaAs.dyn1`–`GaAs.dyn3`). This calculation is computationally demanding (tens of minutes on a laptop); for your own material start with a simple system and a small q-mesh.

For an insulator `ph.x` also calculates at q = Γ the high-frequency dielectric constant ε∞ and the Born effective charges Z\* (see `ph.out`). They are needed to describe the splitting of the longitudinal (LO) and transverse (TO) optical modes at Γ in polar crystals.

### Comments
* You can restart an interrupted `ph.x` calculation with `recover = .true.` in the `INPUTPH` namelist of `ph.in`. You can cleanly stop a running calculation by creating an empty file named `{prefix}.EXIT` (here `GaAs.EXIT`) in the working directory.

(三). Perform the inverse Fourier transform of the dynamical matrices to obtain the interatomic force constants in real space with `q2r.x`:
```
q2r.x < q2r.in > q2r.out
```
(四). Finally, perform the Fourier transform of the real-space force constants to get the dynamical matrix (and frequencies) at any `q` with `matdyn.x`. The input `matdyn.in.freq`:
```
&INPUT
  asr   = 'crystal'           ! acoustic sum rule: acoustic frequencies at Gamma = 0
  flfrc = 'GaAs.fc'           ! force constants from q2r.x
  flfrq = 'GaAs.freq'         ! output: frequencies (GaAs.freq.gp is the file for plotting)
  flvec = 'GaAs.modes'        ! output: eigenvectors
  q_in_band_form   = .true.   ! q-points below are the corners of the path
  q_in_cryst_coord = .true.   ! ... given in crystal coordinates (units of b1, b2, b3)
/
6
0.500 0.500 0.500   25 ! L
0.000 0.000 0.000   30 ! G
0.500 0.000 0.500   15 ! X
0.500 0.250 0.750   10 ! W
0.375 0.375 0.750   30 ! K
0.000 0.000 0.000    1 ! G
```
```
matdyn.x < matdyn.in.freq > matdyn.freq.out
```

> **Important (error in the original version).** The coordinates of the path are given in units of the reciprocal lattice vectors (crystal coordinates). By default `matdyn.x` reads q-points in Cartesian coordinates (units 2π/a), so without `q_in_cryst_coord = .true.` the points L, X, K were in fact other points and the plotted "dispersion" was calculated along a wrong path. In Cartesian coordinates the same points are Γ = (0,0,0), X = (1,0,0), W = (1,½,0), K = (¾,¾,0), L = (½,½,½) (up to symmetry).

(五). Plot the phonon dispersion of GaAs:
```
python3 bands.py
```
The script reads `GaAs.freq.gp` (first column – distance along the path, next 6 columns – the 3 × 2 = 6 phonon branches) and the labels from `matdyn.in.freq`.

You should obtain three acoustic branches going to zero at Γ (two transverse TA, one longitudinal LA) and three optical branches (2 TO + 1 LO) at about 220–255 cm⁻¹. The experimental values are ω_TO(Γ) = 268 cm⁻¹ and ω_LO(Γ) = 292 cm⁻¹. PBE underestimates the phonon frequencies of GaAs by a few percent because it overestimates the lattice constant (softer bonds).

> **Why is there almost no LO–TO splitting?** In `ph.out` you can find the dielectric constant ε∞ ≈ 392, while the experimental value is 10.9. The reason is that PBE strongly underestimates the band gap of GaAs: with these settings the gap is only 0.17 eV (experiment 1.42 eV), and the electronic screening becomes huge. The LO–TO splitting is proportional to Z\*²/ε∞, so it almost disappears. This is a limitation of the functional, not of the phonon method. To get a realistic splitting you can use the experimental ε∞, a denser k-mesh together with a hybrid functional / DFT+U, or the experimental lattice constant (larger gap).

(六). Now we can calculate the phonon density of states. The input file for the phonon DOS is `matdyn.in.dos`:
```
&INPUT
  asr   = 'crystal'
  flfrc = 'GaAs.fc'
  flfrq = 'GaAs.dos.freq'
  flvec = 'GaAs.dos.modes'
  dos   = .true.               ! calculate the DOS on a uniform q-mesh nk1 x nk2 x nk3
  fldos = 'GaAs.dos'           ! output: frequency, total DOS, projected DOS on Ga and As
  nk1   = 25
  nk2   = 25
  nk3   = 25
/
```
```
matdyn.x < matdyn.in.dos > matdyn.dos.out
```
And plot the phonon DOS with the corresponding python script:
```
python3 dos.py
```
Because As (74.9 u) and Ga (69.7 u) have very similar masses, both atoms contribute almost equally to all modes (compare with a material with very different masses, e.g. GaN). The integral of the total DOS must be 3 × (number of atoms) = 6 (the script prints ≈ 5.9 because of the finite q-mesh and energy grid).

## **HOMEWORK**
(一). Run all the steps for GaAs (or for your material from LAB #1) and plot the phonon dispersion and DOS.

(二). Label the acoustic (TA, LA) and optical (TO, LO) branches on the dispersion plot.

(三). Plot the phonon dispersion and the phonon DOS side by side (as in the notebook [`QE_LAB.ipynb`](../QE_LAB.ipynb)).

(四). (Advanced) Use the phonon DOS to calculate the heat capacity C_V(T) in the harmonic approximation and compare it with the Debye model.
