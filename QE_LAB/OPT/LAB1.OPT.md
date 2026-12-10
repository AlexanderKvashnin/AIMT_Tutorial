## **LAB #1**
### **Structure relaxation with QE**

[Back to the QE lab contents](../README.md) · Post-processing: [`QE_LAB.ipynb`](../QE_LAB.ipynb), section 1

There are two types of calculations for structural optimization in `Quantum ESPRESSO`:

(1) **relax**    : only the atomic positions are allowed to relax (the cell is fixed);

(2) **vc-relax** : both the atomic positions and the lattice (cell shape and volume) are relaxed ("vc" = variable cell).

Files of this lab (folder `OPT`):

| File | What it is |
|---|---|
| `input.1.opt` | input file for `vc-relax` of diamond (8-atom cubic cell) |
| `C.pbe-n-rrkjus_psl.1.0.0.UPF` | ultrasoft PBE pseudopotential of carbon |
| `output.opt` | reference output |
| `job` | script that runs the calculation (`bash job` or `sbatch job` on a cluster) |
| `convergence/` | reference convergence tests with respect to `ecutwfc` and the k-point mesh (see below) |

To run the calculation type (QE should be installed on your machine, see [LAB #0](../LAB0.INSTALL.md)):
```
pw.x < input.1.opt > output.opt
```
or in parallel on 4 cores
```
mpirun -np 4 pw.x -in input.1.opt > output.opt
```
After a while (about a minute on a laptop) you will find the `output.opt` file in the folder.

## **Useful scripts**
To get the energy values from `output.opt` just type
```
grep ! output.opt
```
The output is the following
```
!    total energy              =     -99.34993089 Ry
!    total energy              =     -99.34991548 Ry
!    total energy              =     -99.34996588 Ry
!    total energy              =     -99.34996588 Ry
!    total energy              =     -99.34993850 Ry
```
You can easily check how fast the energy converges with respect to the relaxation steps.

> **Why is the last energy slightly higher than the previous one?** At the end of a `vc-relax`, QE performs one more scf calculation for the final cell "from scratch" (with a new plane-wave basis set that corresponds to the new cell). The difference (here 0.03 mRy) shows the error caused by the change of the basis during the relaxation. If it is large, increase `ecutwfc`.

All required information about the structure is summarized in `output.opt`. A similar command to get the lattice parameters is
```
grep -A3 CELL_PARAMETERS output.opt | tail -3
```
which gives you the following information
```
   3.570386858   0.000000000   0.000000000
   0.000000000   3.570386858   0.000000000
   0.000000000   0.000000000   3.570386858
```
The experimental lattice constant of diamond is 3.567 Å; PBE usually overestimates lattice constants by about 0.1–1 %.

Other useful one-liners:
```
grep "P=" output.opt                       # pressure (kbar) at every step, should go to ~0
grep "Final enthalpy\|Final energy" output.opt
grep -A8 "ATOMIC_POSITIONS" output.opt | tail -8   # final atomic positions
```

(*) Try to write your own one-line script to get the atomic positions.

## **HOMEWORK**
(一). Choose the structure of a semiconductor (covalent material) from the Materials Project database (<https://next-gen.materialsproject.org/>).

(二). Perform the convergence test with respect to the k-point mesh (`K_POINTS`) and the cutoff energy (`ecutwfc`).

(三). Plot the dependence of the lattice constants and energy on the accuracy parameters.

(四). Choose the optimal parameters for further calculations and explain your choice.

## **Advanced HOMEWORK**
(五). Use the `relax` keyword in the input in order to calculate the equation of state (EOS), i.e. the `E(V)` dependence (several fixed volumes around the equilibrium one).

(六). Calculate the bulk modulus of your structure by fitting the EOS (for example, with the Birch–Murnaghan equation; QE has the program `ev.x` for this).

## **Almost line-by-line explanation of the input file for relaxation**
The description of all keywords of `pw.x` is [here](https://www.quantum-espresso.org/Doc/INPUT_PW.html).

As one can see from `input.1.opt`, the input file consists of **namelists** (blocks that begin with `&` and end with `/`) and **cards** (blocks such as `ATOMIC_SPECIES`, `K_POINTS`).

> **Comments.** In the explanation below comments are written after `!`. Inside a namelist (between `&...` and `/`) only `!` can be used for comments, the symbol `#` will cause an error. Outside the namelists (in the cards) whole lines starting with `#` or `!` are ignored.

The first namelist `control` describes the type of the task:
```
 &control
    calculation  = 'vc-relax'            ! type of the calculation, see the beginning of the LAB
    restart_mode = 'from_scratch'        ! start a new calculation (or 'restart' an interrupted one)
    pseudo_dir   = './'                  ! directory where the pseudopotential files are located
    outdir       = './'                  ! directory where the temporary and auxiliary files are stored
    prefix = 'C'                         ! prepended to the names of the temporary files
    forc_conv_thr=1.0d-4                 ! convergence threshold on forces (Ry/bohr)
    etot_conv_thr=1.0d-5                 ! convergence threshold on total energy between ionic steps (Ry)
    nstep=1000                           ! maximum number of ionic steps
 /
```

The second namelist describes the studied structure:
```
 &system
    ibrav=0                        ! type of the Bravais lattice (0 = given by CELL_PARAMETERS)
    nat=8                          ! number of atoms in the unit cell
    ntyp=1                         ! number of types of atoms in the unit cell
    ecutwfc=60.0                   ! kinetic energy cutoff (Ry) for wavefunctions
    occupations = 'smearing'       ! how the electronic states are occupied
    degauss=0.05                   ! smearing width (Ry) for the Brillouin-zone integration
 /
```
Our example is diamond. We use the cubic (conventional) unit cell of 8 carbon atoms and give the cell vectors explicitly, therefore `ibrav = 0`. You can also describe diamond with the primitive cell of 2 atoms by using `ibrav = 2` (face-centred cubic lattice) and `celldm(1)`; see [this](https://www.quantum-espresso.org/Doc/INPUT_PW.html#idm226).

> **Smearing in an insulator.** Diamond is an insulator, so `occupations = 'fixed'` (the default) would also work. Smearing is used here because it makes the relaxation more robust for any material, including metals. For band gaps (LABs #2 and #3) we use `'fixed'` and `'tetrahedra'`.

The third namelist `electrons` controls the self-consistent (scf) cycle for the electrons:
```
 &electrons
    conv_thr = 1d-12,         ! convergence threshold for self-consistency (Ry)
    mixing_beta=0.3,          ! mixing factor for self-consistency
    electron_maxstep = 100    ! maximum number of iterations in an scf step
 /
```

If the calculation type is `relax` or `vc-relax`, you need the namelist `IONS` for the ionic relaxation:
```
&IONS
  ion_dynamics='bfgs',                  ! BFGS quasi-Newton algorithm
  pot_extrapolation = "first_order",    ! extrapolation of the potential from preceding ionic steps
 /
```

In the case of `vc-relax` the namelist `CELL` is also required:
```
&CELL
   cell_dynamics = 'bfgs' ,         ! algorithm for the cell relaxation
   cell_factor = 1.5,               ! should exceed the maximum linear contraction of the cell during the run
   press = 0 ,                      ! target pressure (kbar)
/
```

Next lines define the atomic species via the pseudopotential files for each atomic type:
```
ATOMIC_SPECIES
C 12 C.pbe-n-rrkjus_psl.1.0.0.UPF
```
Here we specify the carbon atom with mass 12 and the pseudopotential file `C.pbe-n-rrkjus_psl.1.0.0.UPF`. This file should be placed in the folder specified by `pseudo_dir`. Pseudopotentials can be downloaded from the [QE pseudopotential library](https://pseudopotentials.quantum-espresso.org/) or [SSSP](https://www.materialscloud.org/discover/sssp/table/efficiency). The name tells you a lot: `pbe` – functional, `n` – nonlinear core correction, `rrkjus` – ultrasoft (`kjpaw` – PAW), `psl.1.0.0` – pslibrary version. Check the recommended cutoff in the header of the file (`Suggested minimum cutoff`).

Next block is atomic positions, which can be specified in different ways (please refer to [this](https://www.quantum-espresso.org/Doc/INPUT_PW.html#idm1495)). Here we use the `{crystal}` representation, i.e. fractions of the cell vectors:
```
ATOMIC_POSITIONS {crystal}
C 0.250000 0.750000 0.250000
C 0.000000 0.000000 0.500000
C 0.250000 0.250000 0.750000
C 0.000000 0.500000 0.000000
C 0.750000 0.750000 0.750000
C 0.500000 0.000000 0.000000
C 0.750000 0.250000 0.250000
C 0.500000 0.500000 0.500000
```
Next we specify the cell vectors of our structure (one vector per line):
```
CELL_PARAMETERS {Angstrom}
3.573710 0.000000 0.000000
0.000000 3.573710 0.000000
0.000000 0.000000 3.573710
```
Explicit specification of the cell is required only if `ibrav = 0`. Otherwise you do not need this block. See [this](https://www.quantum-espresso.org/Doc/INPUT_PW.html#idm226) for details.

> **Note.** In the original version of this file the last line was `0 0 3.57232`, i.e. the starting cell was slightly tetragonal. This breaks the cubic symmetry (QE finds fewer symmetry operations and the relaxed cell keeps a small artificial difference between `a` and `c`). Always check that the starting structure has the right symmetry: QE prints `Sym. Ops.` in the output.

The final block is the k-point mesh. Here we use an automatically generated uniform grid (Monkhorst–Pack):
```
K_POINTS {automatic}
  8 8 8 1 1 1
```
The first three numbers are the numbers of k-points along the three reciprocal vectors, the last three numbers (0 or 1) say whether the grid is shifted by half a step.

## **Convergence test for diamond**
The folder `convergence/` contains the reference convergence test for diamond with the same pseudopotential (run it yourself with `bash run_convergence.sh`):

- `ecut/scf.ecutN.*` – scf at the fixed lattice constant 3.5704 Å with `ecutwfc = N` Ry (k-mesh 6×6×6);
- `ecut/relax.ecutN.*` – vc-relax with the same parameters (gives the optimised lattice constant);
- `kpts/scf.kN.*`, `kpts/relax.kN.*` – the same for the k-mesh N×N×N (`ecutwfc = 60` Ry).

The input files are generated by the small script `make_input.sh ECUT K`. All the plots are made in [`QE_LAB.ipynb`](../QE_LAB.ipynb). Main results:

| ecutwfc (Ry) | 30 | 40 | 50 | 60 | 70 | 80 | 100 |
|---|---|---|---|---|---|---|---|
| E − E(100 Ry) (mRy/atom) | 6.5 | 0.78 | 0.44 | 0.25 | 0.09 | 0.01 | 0 |
| pressure at a = 3.5704 Å (kbar) | −87.9 | −7.8 | 2.2 | 0.0 | −0.2 | 1.9 | 2.0 |
| relaxed a (Å) | 3.547 | 3.568 | 3.571 | 3.5704 | 3.5703 | 3.5709 | 3.5710 |

| k-mesh | 1 | 2 | 3 | 4 | 5 | 6 | 8 | 12 |
|---|---|---|---|---|---|---|---|---|
| E − E(12) (mRy/atom) | 90.3 | 3.0 | 0.09 | −0.01 | −0.005 | 0.000 | 0.001 | 0 |
| relaxed a (Å) | 3.618 | 3.570 | 3.5702 | 3.5702 | 3.5704 | 3.5704 | 3.5704 | 3.5704 |

How to read these numbers:

- The usual criterion is a total-energy error of about **1 mRy/atom (≈ 14 meV/atom)** and a lattice-constant error well below 0.01 Å. For this pseudopotential the energy is converged to 1 mRy/atom already at 40 Ry, but the lattice constant and especially the pressure need more: `ecutwfc = 60` Ry (error 0.25 mRy/atom and 0.0006 Å) is a good choice, 80 Ry is fully converged.
- **Energy differences converge much faster than absolute energies**, because errors cancel. That is why the lattice constant is already good at 50–60 Ry.
- The **pressure** (stress) converges more slowly than the energy (the so-called Pulay stress). If you need accurate stresses (LAB #5), use a higher cutoff or check the convergence of the stress itself.
- Diamond is an insulator, so the k-mesh converges very fast: 4×4×4 for the 8-atom cell is already enough. For metals much denser meshes are needed.
- The computational time grows roughly as `ecutwfc^1.5` and linearly with the number of irreducible k-points – check the `WALL` time at the end of the outputs.

## **Convergence test for alpha-quartz**
Imagine that you choose the crystal structure of alpha-quartz (SiO2), which is shown below
![image](https://github.com/user-attachments/assets/b7f4dbbb-0b86-4eec-8f05-483c23ce9e70)

then after relaxation you can perform the convergence calculations, after which you will obtain such graphs, plotted with respect to the cutoff energy
![image](https://github.com/user-attachments/assets/c1545c31-a2d5-44d6-9690-e7c97ea5a4d3)

One can see that starting from 60 Ry the energy difference becomes sufficiently small.
Thus, for alpha-quartz, the optimal cutoff energy could be chosen as 60 Ry.

A similar graph can be obtained for the dependence of the energy on the number of k-points, as shown below
![image](https://github.com/user-attachments/assets/08d21ac2-e35e-436c-85a2-06c700f2c07e)

It is clearly seen that a k-mesh larger than 1×1×1 is enough to obtain good accuracy for this structure (alpha-quartz is a wide-gap insulator with a rather large unit cell, so its Brillouin zone is small).
