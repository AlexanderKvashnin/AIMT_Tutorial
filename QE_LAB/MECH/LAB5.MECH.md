## **LAB #5**
### **Mechanical properties**

[Back to the QE lab contents](../README.md) · Post-processing: [`QE_LAB.ipynb`](../QE_LAB.ipynb), section 5

This LAB is devoted to the calculation of elastic properties of materials with density functional theory as implemented in `Quantum ESPRESSO`. The example is diamond (8-atom cubic cell, relaxed in [LAB #1](../OPT/LAB1.OPT.md)).

All required files are located in the `MECH` folder:

| File | What it is |
|---|---|
| `job` | the main script: creates the input files `input.relax.N`, runs `pw.x` for each of them, collects the data |
| `input.relax.N`, `output.relax.N` | inputs and reference outputs for the strains N = 0990 … 1010 |
| `get_data.sh` | extracts the lattice parameter and the stresses from the outputs |
| `data.c11`, `data.c12`, `data.c13`, `data.cell` | extracted data (reference) |

### **Idea of the method**
In the elastic regime the stress σ is a linear function of the strain ε (Hooke's law): σᵢ = Σⱼ Cᵢⱼ εⱼ (Voigt notation: 1 = xx, 2 = yy, 3 = zz, 4 = yz, 5 = xz, 6 = xy).
If we stretch or compress the crystal **only along x** (ε₁ = ε, all other strains are zero), then
```
sigma_xx = C11 * eps,    sigma_yy = C21 * eps = C12 * eps,    sigma_zz = C31 * eps = C13 * eps
```
So from one series of calculations with different ε along x we get C11, C12 and C13 as the **slopes** of the stress–strain lines. For a cubic crystal C12 = C13.

### **The script `job`**
The second idea of this LAB is to show that you can write a single script that performs many calculations. The main script is `job`. If you open it, you will find many lines of code.

The first lines are
```
#!/bin/bash
#SBATCH -J mech                # job name
#SBATCH -o job.%j.out          # stdout file
#SBATCH -N 1                   # number of nodes
#SBATCH -n 4                   # number of MPI tasks
#SBATCH -t 02:00:00            # wall time (hh:mm:ss)
```
These are service lines for the task scheduler (SLURM) installed on the cluster. Most HPC clusters work with schedulers like this. Here the information about your task is specified: the name of the job, the name of the standard output file `job.%j.out` (`%j` is replaced by the job ID), the number of compute nodes, the number of cores and the computational time. For `bash` these lines are just comments (they start with `#`), so the same script also works on your own computer.

Next line (commented out) is
```
# module load mpi/intel qe/7.6
```
On a cluster this command loads the "modules" – here Intel MPI for parallel computing and `Quantum ESPRESSO` ver. 7.6 installed on the cluster – so you can run the programs without knowing where they are located. Uncomment it on the cluster (the module names depend on the cluster; see `module avail`).

Then
```
NP=${NP:-4}                     # number of CPU cores; change it or run "NP=2 bash job"
RUN="mpirun -np $NP"            # use RUN="" to run in serial mode
DIR=$(pwd)
cd $DIR
```
`DIR` is the working directory (the folder from which you run the script). These variables exist only inside this script.

The relaxed lattice parameter from LAB #1:
```
A0=3.570386858
```

The next two lines define the `for` loop
```
for i in 0990 0995 1000 1005 1010
do
```
Here the variable `i` takes the values 0990, 0995, 1000, 1005, 1010, which define the relative deformation of the unit cell. Why are they specified in such a strange way? We use the same variable for the deformation and for the names of the files. `i` is the relative deformation times 1000, so 0990 means the ratio 0.990 (strain ε = −1 %), 1010 means 1.010 (ε = +1 %). File names with dots, like `input.relax.0.99`, are inconvenient and can be processed incorrectly by some programs, so we use 0990 instead of 0.99.

The variable `A` is the lattice parameter along x for which we perform the calculation:
```
A=$(echo "scale=10; $i/1000*$A0" | bc);
```
(`bc` is a command-line calculator; `scale=10` is the number of digits after the decimal point.)

Then there is a special construction ("here-document") that writes an entire input file:
```
cat << EOF2 > $DIR/input.relax.$i
...
EOF2
```
Here we create `input.relax.$i` in the `$DIR` folder. To use the value of a variable, put the `$` sign before its name. All lines below this one are written to the file until the line `EOF2` is met. Between them you find the lines you are familiar with. The most important part is the cell:
```
CELL_PARAMETERS {Angstrom}
$A 0.000000 0.000000
0.000000 $A0 0.000000
0.000000 0.000000 $A0
```
Instead of the lattice parameter along x we put the variable `$A`, while y and z are kept at the **relaxed** value `$A0`.

> **Error in the original version.** In the original script y and z were set to 3.573710 Å (the *starting*, not relaxed, value from LAB #1). Then the "undeformed" cell (i = 1000) was actually compressed along x by 0.1 % relative to y and z, and there was a residual stress of −2.5 kbar. Now all three directions use the relaxed lattice parameter, and the stress of the undeformed cell is ≈ 0.

> **`relax` and `tstress`.** We use `calculation = 'relax'` (only the atoms move; the cell is fixed – it is our deformation!) and `tstress = .true.` so that QE prints the stress tensor at the end of each calculation. The `&CELL` namelist of the original version was not needed for `relax` and was removed.

The last line of the loop runs `pw.x`:
```
$RUN pw.x -in input.relax.${i} | tee output.relax.${i}
```
`tee` writes the output both to the screen and to the file `output.relax.${i}`.

Run the script on your computer
```
bash job            # or: NP=2 bash job
```
or submit it to the queue on a cluster
```
sbatch job
```

## **Post-processing**

You will get several output files, which contain all the necessary information.
For convenience there is another script that extracts the data. Imagine that you have 1000 output files – how would you get the information from all of them?
The script `get_data.sh` is a Linux bash script that extracts the information from the output files. It is called automatically at the end of `job`, or you can run it yourself:
```
sh get_data.sh
```
After that you will get the files
```
data.c11     sigma_xx (kbar) for the 5 strains
data.c12     sigma_yy (kbar)
data.c13     sigma_zz (kbar)
data.cell    alat (bohr) = lattice parameter along x
```
How the script works: `grep "total   stress" -A1` finds the line with the stress tensor and prints the next line (the first row of the tensor); `awk '{print $4}'` takes the 4th number, i.e. the xx component in kbar (the first three numbers are in Ry/bohr³). The script deletes old `data.*` files at the start, so you can run it many times.

These are the stress–strain dependencies, which should be approximated by a linear function to find the Cᵢⱼ constants.

> **Sign convention and correction of the data (corrected formula).** QE prints the stress with the sign convention "positive = compressive" (positive pressure P means that the cell wants to expand). In mechanics the tensile stress is positive. Therefore, before fitting, convert the data as
> ```
> sigma = -( sigma_QE - sigma_QE(eps = 0) )
> ```
> i.e. change the sign and subtract the residual stress of the undeformed structure (ideally it is 0, in practice it is small but not exactly 0 because of the finite convergence thresholds). The formula `sigma_new = max(sigma_old) - sigma_old` given in the original version of this lab changes the sign correctly (so the slope C11 is right), but it shifts the whole curve: the stress of the undeformed structure becomes max(σ) instead of 0, which is physically wrong. Use the formula above.
>
> The strain is `eps = i/1000 - 1` = −0.010, −0.005, 0, 0.005, 0.010, and the slope in kbar must be divided by 10 to get GPa (1 GPa = 10 kbar).

Data from each file (`data.c11` etc.) can be plotted and approximated by a linear function as shown below (the notebook [`QE_LAB.ipynb`](../QE_LAB.ipynb) does it for you)
![image](https://github.com/user-attachments/assets/e2708b0f-30be-45f6-a74b-9dec2c8512d8)

For diamond we obtain C11 ≈ 1050 GPa and C12 = C13 ≈ 123 GPa (PBE); the experimental values are C11 = 1076 GPa, C12 = 125 GPa, C44 = 577 GPa.

## **HOMEWORK**
(一). Try to understand the physical meaning of the script.

(二). Construct the 6×6 (or at least 3×3) matrix of elastic constants containing C11, C22, C33 and all non-zero off-diagonal elements. For a cubic crystal there are only three independent constants: C11 = C22 = C33, C12 = C13 = C23, C44 = C55 = C66.

(三). How can we calculate the elastic constants C22, C33? (Hint: deform the cell along y or z.) How can we calculate C44? (Hint: a shear strain, e.g. change the xy element of the cell matrix, and look at σ_xy; for C44 you must use `relax`, because the atoms move inside the cell.)

(四). How many files do you obtain after the script `job` is finished?

(五). What output information do we obtain from the `get_data.sh` script?

(六). Why is this LAB limited to elastic deformations? How can we change the script to perform simulations of larger deformations (plastic regime)?

(七). (Advanced) Calculate the bulk modulus B = (C11 + 2 C12)/3 and compare it with the value from the equation of state (LAB #1, advanced homework).
