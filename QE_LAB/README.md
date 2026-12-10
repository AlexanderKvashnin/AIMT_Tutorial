# Tutorial on Quantum ESPRESSO

QE tutorial for Skoltech courses on Computational Methods in Atomistic Simulations (CMAS), Thermodynamics of Materials (TM) and AI for Materials Science, Engineering and Technologies (AIMT).

This practical course gives hands-on experience in modelling real systems with density functional theory (DFT) as implemented in the `Quantum ESPRESSO` (QE) package: crystal structure optimisation, electronic and vibrational properties, and mechanical properties.

More details about the courses: [iocd.ru](https://iocd.ru/).
Original repository of this lab: [AlexanderKvashnin/QE_tutorial](https://github.com/AlexanderKvashnin/QE_tutorial).

> **Ready-to-run notebook.** All post-processing of this lab (convergence tests, DOS, band structure, phonons, elastic constants) is collected in [`QE_LAB.ipynb`](QE_LAB.ipynb). It reads only the files that are already in the sub-folders, so you can run it **without** Quantum ESPRESSO. Open it in Jupyter and run the cells from top to bottom.
> If you are new to the command line or Python, first look through [`Reminder_linux.md`](../Reminder_linux.md) and [`Reminder_python.md`](../Reminder_python.md).

## Lab works

| Lab | Folder | Topic | Material |
|---|---|---|---|
| [LAB #0](LAB0.INSTALL.md) | – | Installation of Quantum ESPRESSO (Linux / WSL) | – |
| [LAB #1](OPT/LAB1.OPT.md) | [`OPT`](OPT) | Optimisation of the crystal structure and convergence tests | diamond (C) |
| [LAB #2](DOS/LAB2.DOS.md) | [`DOS`](DOS) | Electronic density of states | diamond (C) |
| [LAB #3](BANDS/LAB3.BANDS.md) | [`BANDS`](BANDS) | Electronic band structure | diamond (C) |
| [LAB #4](PH/LAB4.PH.md) | [`PH`](PH) | Phonon dispersion and phonon DOS with DFPT | GaAs |
| [LAB #5](MECH/LAB5.MECH.md) | [`MECH`](MECH) | Elastic constants C11, C12, C13 from stress–strain | diamond (C) |
| [Notebook](QE_LAB.ipynb) | – | Python post-processing of all labs with plots | – |

## Recommended order of work

1. Install QE ([LAB #0](LAB0.INSTALL.md)) or use the computer class / cluster where QE is already installed.
2. Go through the labs in order: OPT → DOS → BANDS → PH → MECH. Every folder contains
   - input files (`input.*`, `*.in`),
   - pseudopotential files (`*.UPF`),
   - reference output files (`output.*`, `*.out`) obtained by us, so you can compare your results,
   - a small Python script for plotting,
   - a `job` script that runs all steps of the lab one after another.
3. Use [`QE_LAB.ipynb`](QE_LAB.ipynb) to process the outputs and to make the figures for your report.

## How to run a lab on your own computer

```bash
cd QE_LAB/OPT                        # go to the folder of the lab
mpirun -np 4 pw.x -in input.1.opt > output.opt   # 4 = number of CPU cores
# or simply (all steps of the lab):
bash job
```

> Do **not** run several labs in the same folder at the same time: they use the same `prefix` and `outdir` and will overwrite each other's temporary files.

## Pseudopotentials

All pseudopotentials used here are taken from the official [QE pseudopotential library (pslibrary 1.0.0)](https://pseudopotentials.quantum-espresso.org/legacy_tables). If you need another element, download a file from there or from [SSSP](https://www.materialscloud.org/discover/sssp/table/efficiency) and put it into the folder of the calculation (`pseudo_dir = './'`).

## Python version of the labs

If you would like to do the laboratory works using automated Python scripts, see the tutorial [QE_Laboratory_Work](https://github.com/hasaki77/QE_Laboratory_Work) created by Khasan Akhmadiev.

## What was changed compared with the original QE_tutorial

- Every lab now lives in its own folder together with its description (`LABn.NAME.md`); links are relative.
- LAB #0: updated to the newest Quantum ESPRESSO release (7.6, 2026) with download instructions from the official sources.
- Empty pseudopotential files (`As.pbe-n-kjpaw_psl.1.0.0.UPF`) were replaced by the real ones; missing pseudopotentials were added to DOS and BANDS.
- OPT: the input cell was slightly tetragonal (`c = 3.57232` instead of `3.573710`) – fixed; reference calculations of the convergence tests were added (`OPT/convergence`).
- DOS and BANDS: the cutoff energy is now the same in scf, nscf and bands steps (it was 90/40/50 Ry), the k-path for the band structure was corrected for the simple cubic Brillouin zone of the 8-atom cell, all reference outputs were recalculated; plotting scripts now work with the files in the folders.
- PH: the q-path in `matdyn.in.freq` is given in crystal coordinates, but the flag `q_in_cryst_coord = .true.` was missing, so the phonon dispersion was calculated along a wrong path – fixed and recalculated; script paths fixed.
- MECH: only the x-axis was taken from the relaxed structure while y and z were left unrelaxed, which created a residual stress – fixed and recalculated; the formula for the stress correction in the description was corrected.
- Cluster-specific paths in the `job` scripts were replaced by commands that work on any computer with QE in the `PATH`.
- The Windows line endings (CRLF) in the input files were converted to Linux ones.
