## **LAB #2**
### **Electronic density of states**

[Back to the QE lab contents](../README.md) · Post-processing: [`QE_LAB.ipynb`](../QE_LAB.ipynb), section 2

Before we can run the density of states (DOS) calculation the structure should be fully relaxed (see [LAB #1](../OPT/LAB1.OPT.md)).
We use the lattice constant obtained in the relaxation (`OPT/output.opt`, a = 3.570387 Å). We should not directly use the experimental lattice constant: with a given functional and pseudopotential it would correspond to a non-zero stress in the system.

Files of this lab (folder `DOS`):

| File | What it is |
|---|---|
| `input.2.scf` | step 1: self-consistent (scf) calculation |
| `input.3.nscf` | step 2: non-self-consistent (nscf) calculation on a dense k-mesh |
| `input.4.dos` | step 3: input of `dos.x` |
| `output.scf`, `output.nscf`, `output.dos`, `C.dos.dat` | reference outputs |
| `dos.py` | script that plots the DOS and finds the band gap → `dos.png` |
| `job` | runs all steps: `bash job` |

The DOS calculation consists of three steps.

(一). **scf** calculation: find the ground-state electron density for the relaxed structure. In `input.2.scf`
```
calculation = 'scf'
occupations = 'fixed'     ! diamond is an insulator
nbnd        = 24          ! 16 occupied + 8 empty bands
```
and the k-point mesh from the convergence test of LAB #1
```
K_POINTS {automatic}
  8 8 8  0 0 0
```
Run
```
pw.x < input.2.scf > output.scf
```
With `occupations = 'fixed'` and empty bands (`nbnd` larger than the number of occupied bands) QE prints the band edges on the k-mesh:
```
grep "highest occupied" output.scf
     highest occupied, lowest unoccupied level (ev):    13.2774   17.4376
```
which already gives an estimate of the band gap: 17.4376 − 13.2774 = 4.16 eV.

> **How many bands are occupied?** Carbon has 4 valence electrons (see `z_valence` in the UPF file), so the 8-atom cell has 32 electrons, i.e. 16 doubly occupied bands. QE prints `number of electrons = 32.00` and `number of Kohn-Sham states = 24` in the output.

(二). **nscf** calculation (`input.3.nscf`). The electron density is taken from the scf step and the Kohn–Sham equations are solved once on a **denser** k-mesh:
```
calculation = 'nscf'
occupations = 'tetrahedra'   ! tetrahedron method: the best choice for DOS
K_POINTS {automatic}
  16 16 16  0 0 0
```
`ecutwfc`, the structure, `outdir` and `prefix` must be the **same** as in the scf step, because the nscf calculation reads the charge density from `outdir/prefix.save`.
```
pw.x < input.3.nscf > output.nscf
```

> **Symmetry.** In the original version `nosym = .true.` was used. This switches the symmetry off, so QE has to calculate (almost) all k-points of the full mesh: 868 k-points for the 12×12×12 mesh of the original version, while with symmetry our denser 16×16×16 mesh has only 165 irreducible k-points – the result is the same, but the calculation is several times slower. Use `nosym` only if you really need the full mesh (e.g. for some post-processing codes).

> **Diagonalization.** We use `diagonalization = 'cg'` in the nscf step. With the default Davidson algorithm and an ultrasoft pseudopotential we obtained one spurious eigenvalue at −50 eV at the Γ point (a numerical artefact that is not present in the scf). Always look at the eigenvalues in the output (`verbosity = 'high'`) – the lowest valence band of diamond must be at ≈ 21–22 eV below the top of the valence band.

(三). **DOS**. The input file `input.4.dos` for `dos.x`:
```
 &DOS
    prefix  = 'C'
    outdir  = './'
    fildos  = 'C.dos.dat'   ! name of the text file with DOS
    emin    = -30.0         ! energy window (eV)
    emax    =  30.0
    DeltaE  =  0.01         ! energy step (eV)
 /
```
(the comments after `!` are allowed inside a namelist; `#` is **not** allowed). Run
```
dos.x < input.4.dos > output.dos
```
The DOS is written to `C.dos.dat` (columns: energy in eV, DOS in states/eV per cell, integrated DOS). The first line contains the Fermi energy found by the tetrahedron method.

(四). **Plot** the DOS:
```
python3 dos.py
```
The script reads `C.dos.dat` and the eigenvalues from `output.nscf`, finds the top of the valence band (VBM) and the bottom of the conduction band (CBM), and plots the DOS with the energy measured from the VBM.

> **Fermi energy of an insulator.** For an insulator the "Fermi energy" printed by QE can be anywhere in the gap, depending on the method (smearing, tetrahedra). It is therefore better to measure energies from the VBM. The band gap is CBM − VBM; it should not be read from the position of the Fermi level.

For diamond we get a PBE band gap of ≈ 4.1–4.2 eV (indirect). The experimental gap is 5.47 eV. The underestimation of the band gap by ~25–50 % is a well-known feature of the LDA/GGA functionals.

## **HOMEWORK**
(一). Run the DOS calculation for your structure.

(二). Adapt and use the python script `dos.py` to plot the density of states.

(三). Define the correct Fermi energy and the band gap of your semiconductor.

(四). Compare your result with available literature data (experimental or theoretical). Explain the difference, if any.

As a result, for the SiO2 structure you should obtain this electronic DOS
![image](https://github.com/user-attachments/assets/e4049c78-4643-4436-bbd6-f74611bd56fa)

## **Advanced HOMEWORK**
(五). Try to use meta-GGA functionals to obtain a more accurate value of the band gap. You can use `TB09` or others available in `Quantum ESPRESSO` by specifying the `input_dft` keyword in the scf and nscf input files:
```
"tpss"  = "sla+pw+tpss+tpss"  = TPSS Meta-GGA
"m06l"  = "nox+noc+m6lx+m6lc" = M06L Meta-GGA
"tb09"  = "sla+pw+tb09+tb09"  = TB09 Meta-GGA
```
#### Comments
* To do this you need to compile `Quantum ESPRESSO` with the [Libxc](https://libxc.gitlab.io/) library (`./configure --with-libxc ...`), see the [QE user guide](https://www.quantum-espresso.org/documentation/).
* In QE meta-GGA functionals work only with **norm-conserving** pseudopotentials (not with ultrasoft or PAW). Download, for example, a norm-conserving pseudopotential from [PseudoDojo](http://www.pseudo-dojo.org/) and check the cutoff again.
* An alternative way to get better gaps is a hybrid functional (`input_dft = 'hse'`), which is much more expensive.

(六). Plot the densities of electronic states calculated with different meta-GGA functionals and compare them with the PBE one.
