# Melting and Solidification of Metals with MEAM Potential in LAMMPS

A hands-on tutorial for students: simulating the melting–crystallization hysteresis of aluminum and copper in three geometries — bulk crystal, semi-infinite slab, and nanoparticle — and comparing the results with a Python script.

## Overview of the Tutorial Cases

| # | Topic / Section | What is modeled (one line) | Expected result |
|---|-----------------|----------------------------|-----------------|
| 1 | Introduction and Physics Background | Melting/supercooling concepts and the MEAM potential. | — |
| 2 | Required Files and Setup | The potential files `library.meam`, `AlSiMgCuFe.meam`, `Cu.meam` and project layout. | Working directory ready to run all input scripts. |
| 3 | Case 1 — Bulk Crystal (Al) | Al fcc crystal, `p p p`, heating 300→2000 K and cooling back to get hysteresis. | Sharp melting jump near ~900–1000 K; crystallization at ~700–800 K; wide hysteresis loop. |
| 4 | Case 2 — Semi-Infinite Slab (Al) | Al slab with two free surfaces, `p p s`, showing surface premelting. | Melting starts earlier than in bulk; narrower hysteresis loop due to surface nucleation. |
| 5 | Case 3 — Nanoparticle 5 nm (Al) | Isolated Al fcc nanoparticle, `s s s`, size-dependent (Gibbs–Thomson) melting. | T_m shifted down by 100–200 K; smoothest transition and smallest hysteresis. |
| 6 | Case 4 — Copper Variants | Same three geometries for Cu with higher temperature ranges. | Same qualitative ordering as Al, but all transitions shifted to higher T (bulk Cu ~1358 K). |
| 7 | Python Visualization Script | Reads `melt_*.txt` and plots all hysteresis curves on one graph. | One PNG (`hysteresis_Al.png` / `hysteresis_Cu.png`) with three curves for direct comparison. |
| 8 | Case 8 — Cu/Al Bilayer | Bottom half Cu + top half Al, relaxed then heated/cooled to reveal two-step hysteresis. | Two distinct melting/crystallization events (Al first, then Cu); wider loop with an intermediate plateau. |
| 9 | Control Questions | 11 questions to check understanding of the physics and results. | Estimated T_m, T_c, hysteresis widths, and physical interpretation for each case. |
| 10 | Further Reading | References on MEAM, LAMMPS, and melting theory. | — |
| 11 | Corrections in this version | What was changed compared with the original tutorial and why. | — |
| — | Installing LAMMPS with MEAM on Ubuntu | Install the Ubuntu package or build LAMMPS from source with `PKG_MEAM=yes`. | A `lmp` binary that recognizes `pair_style meam`. |

# 1. Introduction and Physics Background

When a solid is heated, it eventually melts at the melting temperature **T_m**. When the same liquid is cooled, it usually does not crystallize at **T_m** but at a lower temperature **T_c < T_m** — a phenomenon known as **supercooling**. The gap between the melting and crystallization temperatures produces a **hysteresis loop** in the energy–temperature curve.

The magnitude of the hysteresis depends on:

- **Heating/cooling rate** — faster rates shift both transitions away from equilibrium.
- **System geometry** — free surfaces and low dimensionality reduce the melting temperature (surface premelting, Gibbs–Thomson effect).
- **System size** — nanoparticles melt at significantly lower temperatures than the bulk.

In this tutorial we use the **Modified Embedded Atom Method (MEAM)** potential, which captures the directional bonding and surface energetics of metals much better than the simpler pairwise EAM potential. This is important for surface melting and nanoparticle behavior.

The three systems studied:

| System        | Boundary conditions | Physics probed                            |
|---------------|---------------------|-------------------------------------------|
| Bulk crystal  | `p p p`             | Homogeneous melting / volume nucleation   |
| Slab          | `p p s`             | Melting nucleated at free surfaces        |
| Nanoparticle  | `s s s`             | Size-dependent melting (Gibbs–Thomson)    |

---

## 2. Required Files and Setup

You need the following files in your working directory:

- `library.meam` — shared MEAM library of parameters (identical to `potentials/library.meam` of LAMMPS)
- `AlSiMgCuFe.meam` — MEAM parameters of Jelinek et al. (2012) for Al, Si, Mg, Cu, Fe and their alloys (from `potentials/` of LAMMPS). Used for **aluminum** and for the **Cu/Al bilayer**
- `Al.meam` — the aluminum parameter file of the original tutorial; it is **not** part of the LAMMPS distribution and is **not used** any more (with it fcc Al is unstable already at ~450 K, see section 11)
- `Cu.meam` — parameters for copper (identical to `potentials/Cu.meam` of LAMMPS)
- `CuAl.meam` — an alternative Cu–Al parameter file shipped with the original tutorial (origin unknown, see section 11)

All these files are already in this folder, nothing has to be copied. If you need them again, they are in the `potentials/` folder of the LAMMPS source code or of the Ubuntu package (`/usr/share/lammps/potentials/`):

```bash
cp $LAMMPS_DIR/potentials/library.meam .
cp $LAMMPS_DIR/potentials/Cu.meam .
cp $LAMMPS_DIR/potentials/AlSiMgCuFe.meam .
```

Then run any of the input scripts:

```bash
lmp -in melt_bulk_Al.in                 # one core
mpirun -np 4 lmp -in melt_bulk_Al.in    # 4 cores, recommended
```

**Run time.** Every script makes 0.8–1.1 million MD steps with 2000–5500 atoms. With MEAM this takes several hours on one core (about 20–50 s per 1000 steps for 2048 atoms). Use `mpirun -np N` and start the scripts in the evening. For a first quick test you can reduce all `run` values 10 times (the heating rate becomes 10 times faster and the hysteresis becomes wider).

Recommended project layout:

```text
project/
├── README.md
├── library.meam
├── Al.meam
├── Cu.meam
├── AlSiMgCuFe.meam
├── CuAl.meam
├── melt_bulk_Al.in
├── melt_slab_Al.in
├── melt_nano_Al.in
├── melt_bulk_Cu.in
├── melt_slab_Cu.in
├── melt_nano_Cu.in
├── melt_bilayer_CuAl.in
└── plot_hysteresis.py
```

---

## 3. Case 1 — Bulk Crystal (Al)

**File:** `melt_bulk_Al.in`

### Full listing

```lammps
# melt_bulk_Al.in - melting/crystallization hysteresis of bulk Al (MEAM)
units           metal
dimension       3
boundary        p p p
atom_style      atomic
timestep        0.002

lattice         fcc 4.05
region          box block 0 8 0 8 0 8
create_box      1 box
create_atoms    1 box

# Al: MEAM potential of Jelinek et al., Phys. Rev. B 85, 245102 (2012)
# (the five elements AlS SiS MgS CuS FeS must be listed, type 1 -> AlS)
pair_style      meam
pair_coeff      * * library.meam AlS SiS MgS CuS FeS AlSiMgCuFe.meam AlS

neighbor        0.3 bin
neigh_modify    delay 10

thermo          1000
thermo_style    custom step temp pe ke etotal press vol

compute         mype all pe
compute         mytemp all temp
fix             myout all ave/time 1 1 100 c_mytemp c_mype file melt_bulk_Al.txt

# NPT at zero pressure: the box expands on heating and on melting
velocity        all create 300.0 12345 dist gaussian mom yes rot yes
fix             npt_heat all npt temp 300.0 2000.0 0.1 iso 0.0 0.0 1.0
run             500000
unfix           npt_heat

fix             npt_cool all npt temp 2000.0 300.0 0.1 iso 0.0 0.0 1.0
run             500000
unfix           npt_cool

write_data      final_bulk_Al.data
```

### Command-by-command explanation

#### Setup

- **`units metal`** — selects the "metal" unit system: distances in Å, energy in eV, mass in g/mol, time in ps, temperature in K. This is the standard choice for metallic systems.
- **`dimension 3`** — three-dimensional simulation.
- **`boundary p p p`** — periodic boundary conditions (PBC) in all three directions. This mimics an *infinite* crystal: an atom leaving the right face re-enters on the left. No free surfaces exist.
- **`atom_style atomic`** — each atom is a single point particle (no bonds, no charges).
- **`timestep 0.002`** — integration step of 2 fs. This is a typical value for metals in `metal` units; larger values risk numerical instability.

#### Creating the lattice

- **`lattice fcc 4.05`** — defines a face-centered cubic lattice with a = 4.05 Å (the experimental lattice constant of Al). All subsequent `create_atoms` commands use this lattice.
- **`region box block 0 8 0 8 0 8`** — defines a rectangular region 8×8×8 *lattice units* (each lattice unit = one fcc cell = 4.05 Å). So the box is 32.4 Å on a side.
- **`create_box 1 box`** — creates the simulation box with 1 atom type.
- **`create_atoms 1 box`** — fills the box with atoms of type 1 on the fcc lattice. With 8³ fcc cells × 4 atoms/cell = **2048 atoms**.

#### Interatomic potential

- **`pair_style meam`** — use the MEAM potential. Note: old LAMMPS versions also had `meam/c`; in current versions `meam` itself is the C++ implementation and the name `meam/c` is no longer accepted (`ERROR: Pair style meam/c is no longer available`).
- **`pair_coeff * * library.meam AlS SiS MgS CuS FeS AlSiMgCuFe.meam AlS`** — the published MEAM potential of Jelinek et al. (2012) for Al. Argument order:
  - `* *` — apply to all atom-type pairs.
  - `library.meam` — global MEAM parameter library.
  - `AlS SiS MgS CuS FeS` — element names in the library. The file `AlSiMgCuFe.meam` refers to the elements by their number (1 = Al, 2 = Si, ...), so all five must be listed in this order, even if only Al is used.
  - `AlSiMgCuFe.meam` — system-specific parameter file.
  - final `AlS` — element assignment for atom type 1.

  For copper the line is simpler, `pair_coeff * * library.meam Cu Cu.meam Cu` (the Cu potential distributed with LAMMPS): element `Cu` from the library, parameter file `Cu.meam`, atom type 1 → `Cu`.

#### Neighbor list

- **`neighbor 0.3 bin`** — build a neighbor list with a 0.3 Å skin. Atoms within (cutoff + 0.3 Å) are considered neighbors.
- **`neigh_modify delay 10`** — rebuild the neighbor list only every 10 steps, unless atoms have moved more than half the skin.

#### Thermodynamic output

- **`thermo 100`** — print thermodynamic info to the screen every 100 steps.
- **`thermo_style custom step temp pe ke etotal press vol`** — specify what to print: step, temperature, potential energy, kinetic energy, total energy, pressure, volume.

#### Writing data to a file

- **`compute mype all pe`** — define a compute that returns the total potential energy.
- **`compute mytemp all temp`** — a compute returning the instantaneous temperature.
- **`fix myout all ave/time 1 1 100 c_mytemp c_mype file melt_bulk_Al.txt`** — every 100 steps, write the current values of `c_mytemp` and `c_mype` to a file. The three numbers `1 1 100` mean: Nevery=1 (use every step), Nrepeat=1 (one sample per average), Nfreq=100 (output every 100 steps). The output file has 3 columns: **Step, Temperature (K), Potential Energy (eV)**.

#### Heating stage

- **`velocity all create 300.0 12345 dist gaussian mom yes rot yes`** — assign random velocities drawn from a Gaussian distribution such that the instantaneous temperature is 300 K. The number `12345` is the random seed (must be a positive integer, unique per run). `mom yes rot yes` remove the total momentum and angular momentum, so the system does not drift or rotate.
- **`fix npt_heat all npt temp 300.0 2000.0 0.1 iso 0.0 0.0 1.0`** — Nosé–Hoover thermostat that linearly ramps temperature from 300 K to 2000 K over the run, together with a barostat that keeps the pressure at 0 (`iso 0.0 0.0 1.0`: target pressure 0 bar at the start and at the end, relaxation time 1 ps). The number `0.1` is the thermostat relaxation time in ps (`Tdamp`); the typical choice is ~100× timestep. Why NPT and not NVT: at constant volume the crystal cannot expand, at 1500–2000 K the pressure grows to more than 10 GPa (100 kbar) and the melting temperature increases artificially. Melting at zero pressure is what is measured in experiment.
- **`run 500000`** — 500 000 steps × 2 fs = 1 ns. Temperature rises by (2000 − 300) / 1 ns ≈ **1.7 K/ps**.
- **`unfix npt_heat`** — remove the heating thermostat before starting cooling.

#### Cooling stage

- **`fix npt_cool all npt temp 2000.0 300.0 0.1 iso 0.0 0.0 1.0`** — the same thermostat but with the target temperature decreasing from 2000 K to 300 K. This produces the **cooling branch** of the hysteresis loop.
- **`run 500000`** — 1 ns cooling.
- **`unfix npt_cool`** — clean up.
- **`write_data final_bulk_Al.data`** — save the final atomic configuration (useful for further analysis, e.g., common-neighbor analysis).

### What you should observe

Plotting PE vs T (the Python script does this), you should see:

- **Heating branch:** PE increases linearly (solid expands, anharmonicity), then at ≈ 900–1000 K there is a **jump** to higher PE — the crystal melts. The liquid continues to heat with the same slope but a larger intercept.
- **Cooling branch:** liquid cools, then at some lower temperature (≈ 700–800 K) the PE jumps down — the liquid crystallizes. Because of the finite cooling rate, the crystallization temperature is *lower* than the melting temperature.
- **Hysteresis loop:** the two branches do not coincide.

Note: a perfect periodic crystal heated at ~1.7 K/ps is superheated, so in the simulation the melting jump of bulk Al usually appears above 933 K (see section 11). The free surfaces of the slab and of the nanoparticle reduce this effect.

---

## 4. Case 2 — Semi-Infinite Slab (Al)

**File:** `melt_slab_Al.in`

### Full listing

```lammps
# melt_slab_Al.in - melting of an Al slab with two free (001) surfaces (MEAM)
units           metal
dimension       3
boundary        p p s
atom_style      atomic
timestep        0.002

lattice         fcc 4.05
region          box block 0 8 0 8 0 20
create_box      1 box
create_atoms    1 box

# Al: MEAM potential of Jelinek et al., Phys. Rev. B 85, 245102 (2012)
# (the five elements AlS SiS MgS CuS FeS must be listed, type 1 -> AlS)
pair_style      meam
pair_coeff      * * library.meam AlS SiS MgS CuS FeS AlSiMgCuFe.meam AlS

neighbor        0.3 bin
neigh_modify    delay 10

thermo          1000
thermo_style    custom step temp pe ke etotal press vol

compute         mype all pe
compute         mytemp all temp
fix             myout all ave/time 1 1 100 c_mytemp c_mype file melt_slab_Al.txt

# zero stress in the slab plane (x, y); z is the free (shrink-wrapped) direction
velocity        all create 300.0 12345 dist gaussian mom yes rot yes
fix             npt_heat all npt temp 300.0 1800.0 0.1 x 0.0 0.0 1.0 y 0.0 0.0 1.0 couple xy
run             500000
unfix           npt_heat

fix             npt_cool all npt temp 1800.0 300.0 0.1 x 0.0 0.0 1.0 y 0.0 0.0 1.0 couple xy
run             500000
unfix           npt_cool

write_data      final_slab_Al.data
```

### Differences from the bulk case

Only a few lines differ from the bulk script:

- **`boundary p p s`** — periodic in x and y, **shrink-wrapped** (non-periodic) in z. The top and bottom faces are open surfaces, the box boundaries in z follow the atoms. This creates a **slab** geometry. (The original script used `p p f`: with `f` the box faces are fixed walls at the outermost atoms, the first atoms that move outside are deleted and LAMMPS stops with `ERROR: Lost atoms`.)
- **`region box block 0 8 0 8 0 20`** — the box is now 20 lattice units thick in z (≈ 81 Å), so the slab has a well-defined thickness with two free surfaces. With a non-periodic z the atomic plane at z = 20 is also created: the slab has 41 (001) layers and **5248 atoms**.
- **`fix npt ... x 0.0 0.0 1.0 y 0.0 0.0 1.0 couple xy`** — the barostat acts only in the plane of the slab (x, y), so the slab can expand laterally. In z the slab expands freely.
- **Temperature ranges** are **300 → 1800 K → 300 K** instead of 300 → 2000 K, because surface melting begins earlier.

### Physics of the slab geometry

The two free surfaces act as **nucleation sites** for melting. In a real crystal, melting requires nucleating a liquid droplet inside the solid, which costs surface energy. A free surface removes that barrier: the liquid layer grows inward from the surface as temperature rises. This is called **surface premelting** and is responsible for the fact that a slab appears to melt at a *lower* temperature than the bulk.

During cooling, the two free surfaces again serve as nucleation sites — the liquid crystallizes at the surface and the crystalline front propagates inward. Because nucleation is easier, supercooling is smaller than in the bulk: the hysteresis loop is **narrower**.

### Additional note: atoms near a surface

You can verify this by computing a density profile along z (using `fix ave/chunk`), but that is beyond the scope of this tutorial. For now, the key observation is the *narrower* hysteresis loop compared to the bulk.

---

## 5. Case 3 — Nanoparticle 5 nm (Al)

**File:** `melt_nano_Al.in`

### Full listing

```lammps
# melt_nano_Al.in - melting of a 5 nm Al nanoparticle in vacuum (MEAM)
units           metal
dimension       3
boundary        s s s
atom_style      atomic
timestep        0.002

lattice         fcc 4.05
region          box block 0 16 0 16 0 16
create_box      1 box
create_atoms    1 box

# sphere of radius 25 A (diameter 5 nm) in the centre of the 16x16x16 box
variable        radius equal 25.0
variable        cx equal 32.4
variable        cy equal 32.4
variable        cz equal 32.4

region          sphere sphere ${cx} ${cy} ${cz} ${radius} units box
group           sphere_atoms region sphere
group           outside_atoms subtract all sphere_atoms
delete_atoms    group outside_atoms

# Al: MEAM potential of Jelinek et al., Phys. Rev. B 85, 245102 (2012)
# (the five elements AlS SiS MgS CuS FeS must be listed, type 1 -> AlS)
pair_style      meam
pair_coeff      * * library.meam AlS SiS MgS CuS FeS AlSiMgCuFe.meam AlS

neighbor        0.3 bin
neigh_modify    delay 10

thermo          1000
thermo_style    custom step temp pe ke etotal press vol

compute         mype all pe
compute         mytemp all temp
fix             myout all ave/time 1 1 100 c_mytemp c_mype file melt_nano_Al.txt

velocity        all create 300.0 12345 dist gaussian mom yes rot yes
fix             nvt_heat all nvt temp 300.0 1200.0 0.1
run             400000
unfix           nvt_heat

fix             nvt_cool all nvt temp 1200.0 300.0 0.1
run             400000
unfix           nvt_cool

write_data      final_nano_Al.data
```

### Command-by-command explanation

#### Setup

- **`boundary s s s`** — no periodicity at all (shrink-wrapped box in all directions). The system is an isolated cluster in vacuum. This is essential: a periodic image of a nanoparticle would be an artificial crystal of nanoparticles.
- **`region box block 0 16 0 16 0 16`** — a 16×16×16 lattice-unit box (64.8 Å on a side), large enough to contain a 50 Å sphere. (The original box of 12 lattice units = 48.6 Å was smaller than the sphere diameter: the sphere was cut by the box faces, and with `f f f` atoms were lost as soon as the particle expanded. With `s s s` the box follows the particle.)

#### Carving out the sphere

- **`variable radius equal 25.0`** — radius 25 Å = **diameter 5 nm**, as requested.
- **`variable cx/cy/cz equal 32.4`** — coordinates of the sphere center. Since the box is 64.8 Å on a side, the center is at (32.4, 32.4, 32.4) Å.
- **`region sphere sphere ${cx} ${cy} ${cz} ${radius} units box`** — a spherical region in absolute (Å) coordinates (the `units box` keyword means the coordinates are in Å, not in lattice units).
- **`group sphere_atoms region sphere`** — select all atoms inside the sphere.
- **`group outside_atoms subtract all sphere_atoms`** — define the complement: all atoms *outside* the sphere.
- **`delete_atoms group outside_atoms`** — remove atoms outside the sphere. What remains is a single fcc nanoparticle with free surfaces everywhere.

After this, the system contains **3997 atoms** (Al) forming an fcc nanoparticle with a free surface everywhere.

#### Thermostat

- **`fix nvt ...`** — for an isolated particle in vacuum the pressure is not defined (there is no periodic box), so a barostat is not needed and NVT is used. The particle can expand freely.
- **`velocity ... mom yes rot yes`** — important here: without it the particle could drift or rotate as a whole, and this kinetic energy would be counted as temperature.

#### Heating / cooling range

- **Temperature range 300 → 1200 → 300 K** — nanoparticles melt at much lower temperatures than the bulk, because a large fraction of atoms is on the surface. The **Gibbs–Thomson relation** predicts:

  ```
  T_m(d) = T_m_bulk · (1 − 4 σ_sl / (d · ρ_s · ΔH_f))
  ```

  where *d* is the particle diameter, σ_sl the solid–liquid interface energy, ρ_s the solid density, and ΔH_f the enthalpy of fusion. For a 5 nm Al particle, T_m is roughly 100–200 K below the bulk value.

#### Output

- **`write_data final_nano_Al.data`** — save the final configuration, useful for visualization (OVITO, VMD) or common-neighbor analysis to check crystallinity.

### Physics of the nanoparticle geometry

- **Large surface-to-volume ratio.** In a 5 nm particle, a substantial fraction of atoms lies within 1–2 atomic layers of the surface. These atoms have fewer neighbors and lower coordination, which lowers the effective cohesive energy of the particle.
- **Premelting of the surface layer.** As temperature rises, the outermost shell of the particle loses crystalline order first, forming a quasi-liquid skin. The liquid–solid interface then moves inward.
- **Gibbs–Thomson depression.** The melting temperature scales linearly with the inverse diameter. Smaller particles melt at lower temperatures.
- **Narrower hysteresis.** Because the liquid–solid interface is already present (the whole particle is essentially an interface), nucleation barriers are small — supercooling is modest.

---

## 6. Case 4 — Copper Variants

All three copper scripts are identical to the aluminum ones **except**:

1. Use `pair_coeff * * library.meam Cu Cu.meam Cu` instead of the Al line.
2. Replace the lattice constant: **a(Cu) = 3.615 Å** (instead of 4.05 Å).
3. Replace the sphere center coordinates in the nanoparticle script: the box is 16 lattice units of 3.615 Å = 57.84 Å on a side; the center is at **(28.92, 28.92, 28.92) Å**. The Cu particle contains **5473 atoms**.
4. Adjust temperature ranges:
   - Bulk Cu: 300 → 2200 → 300 K
   - Slab Cu: 300 → 2000 → 300 K
   - Nano Cu: 300 → 1500 → 300 K
5. Replace the output filenames: `melt_bulk_Cu.txt`, `melt_slab_Cu.txt`, `melt_nano_Cu.txt`.

### 6.1. Bulk Cu — `melt_bulk_Cu.in`

```lammps
# melt_bulk_Cu.in - melting/crystallization hysteresis of bulk Cu (MEAM)
units           metal
dimension       3
boundary        p p p
atom_style      atomic
timestep        0.002

lattice         fcc 3.615
region          box block 0 8 0 8 0 8
create_box      1 box
create_atoms    1 box

pair_style      meam
pair_coeff      * * library.meam Cu Cu.meam Cu

neighbor        0.3 bin
neigh_modify    delay 10

thermo          1000
thermo_style    custom step temp pe ke etotal press vol

compute         mype all pe
compute         mytemp all temp
fix             myout all ave/time 1 1 100 c_mytemp c_mype file melt_bulk_Cu.txt

# NPT at zero pressure: the box expands on heating and on melting
velocity        all create 300.0 12345 dist gaussian mom yes rot yes
fix             npt_heat all npt temp 300.0 2200.0 0.1 iso 0.0 0.0 1.0
run             500000
unfix           npt_heat

fix             npt_cool all npt temp 2200.0 300.0 0.1 iso 0.0 0.0 1.0
run             500000
unfix           npt_cool

write_data      final_bulk_Cu.data
```

### 6.2. Slab Cu — `melt_slab_Cu.in`

```lammps
# melt_slab_Cu.in - melting of a Cu slab with two free (001) surfaces (MEAM)
units           metal
dimension       3
boundary        p p s
atom_style      atomic
timestep        0.002

lattice         fcc 3.615
region          box block 0 8 0 8 0 20
create_box      1 box
create_atoms    1 box

pair_style      meam
pair_coeff      * * library.meam Cu Cu.meam Cu

neighbor        0.3 bin
neigh_modify    delay 10

thermo          1000
thermo_style    custom step temp pe ke etotal press vol

compute         mype all pe
compute         mytemp all temp
fix             myout all ave/time 1 1 100 c_mytemp c_mype file melt_slab_Cu.txt

# zero stress in the slab plane (x, y); z is the free (shrink-wrapped) direction
velocity        all create 300.0 12345 dist gaussian mom yes rot yes
fix             npt_heat all npt temp 300.0 2000.0 0.1 x 0.0 0.0 1.0 y 0.0 0.0 1.0 couple xy
run             500000
unfix           npt_heat

fix             npt_cool all npt temp 2000.0 300.0 0.1 x 0.0 0.0 1.0 y 0.0 0.0 1.0 couple xy
run             500000
unfix           npt_cool

write_data      final_slab_Cu.data
```

### 6.3. Nanoparticle Cu — `melt_nano_Cu.in`

```lammps
# melt_nano_Cu.in - melting of a 5 nm Cu nanoparticle in vacuum (MEAM)
units           metal
dimension       3
boundary        s s s
atom_style      atomic
timestep        0.002

lattice         fcc 3.615
region          box block 0 16 0 16 0 16
create_box      1 box
create_atoms    1 box

# sphere of radius 25 A (diameter 5 nm) in the centre of the 16x16x16 box
variable        radius equal 25.0
variable        cx equal 28.92
variable        cy equal 28.92
variable        cz equal 28.92

region          sphere sphere ${cx} ${cy} ${cz} ${radius} units box
group           sphere_atoms region sphere
group           outside_atoms subtract all sphere_atoms
delete_atoms    group outside_atoms

pair_style      meam
pair_coeff      * * library.meam Cu Cu.meam Cu

neighbor        0.3 bin
neigh_modify    delay 10

thermo          1000
thermo_style    custom step temp pe ke etotal press vol

compute         mype all pe
compute         mytemp all temp
fix             myout all ave/time 1 1 100 c_mytemp c_mype file melt_nano_Cu.txt

velocity        all create 300.0 12345 dist gaussian mom yes rot yes
fix             nvt_heat all nvt temp 300.0 1500.0 0.1
run             400000
unfix           nvt_heat

fix             nvt_cool all nvt temp 1500.0 300.0 0.1
run             400000
unfix           nvt_cool

write_data      final_nano_Cu.data
```

### Expected behavior

The resulting plots should show the same qualitative features as for Al, but shifted to higher temperatures (Cu melts at 1358 K in experiment, Al at 933 K). The hysteresis widths and relative ordering (bulk > slab > nano) should be preserved.

---

## 7. Python Visualization Script

**File:** `plot_hysteresis.py`

```python
#!/usr/bin/env python3
"""
plot_hysteresis.py - Plot melting hysteresis curves for Al or Cu
in three geometries: bulk, slab, nanoparticle (and the Cu/Al bilayer).

Usage:
    python plot_hysteresis.py            # Al by default
    python plot_hysteresis.py Cu         # Cu
    python plot_hysteresis.py Al --total # total PE instead of PE per atom

The energy is divided by the number of atoms (eV/atom), because the
systems contain different numbers of atoms. The number of atoms is read
from the final_*.data file written by LAMMPS; if that file does not exist
yet, the default values below are used.
"""

import os
import sys
import numpy as np
import matplotlib.pyplot as plt

# number of atoms created by the input scripts of this lab
DEFAULT_N = {
    'bulk_Al': 2048, 'slab_Al': 5248, 'nano_Al': 3997,
    'bulk_Cu': 2048, 'slab_Cu': 5248, 'nano_Cu': 5473,
    'bilayer_CuAl': 4096,
}


def read_lammps_output(filename):
    """
    Read the file produced by `fix ave/time`.
    Columns: step, temperature, potential energy.
    Returns three numpy arrays.
    """
    data = np.loadtxt(filename, comments='#')
    step = data[:, 0]
    temp = data[:, 1]
    pe = data[:, 2]
    return step, temp, pe


def number_of_atoms(tag):
    """Read 'N atoms' from final_<tag>.data, otherwise use DEFAULT_N."""
    fname = f'final_{tag}.data'
    if os.path.exists(fname):
        with open(fname) as f:
            for line in f:
                if line.strip().endswith('atoms'):
                    return int(line.split()[0])
    return DEFAULT_N[tag]


def smooth(y, window=11):
    """Moving average: removes thermal noise, keeps the jumps visible."""
    if len(y) < window:
        return y
    kernel = np.ones(window) / window
    padded = np.pad(y, window // 2, mode='edge')   # avoid artefacts at the ends
    return np.convolve(padded, kernel, mode='valid')


def main():
    args = [a for a in sys.argv[1:] if not a.startswith('--')]
    per_atom = '--total' not in sys.argv
    metal = args[0] if args else 'Al'

    cases = [
        (f'bulk_{metal}', f'Bulk {metal}', 'tab:blue'),
        (f'slab_{metal}', f'Slab {metal}', 'tab:orange'),
        (f'nano_{metal}', f'Nanoparticle {metal} (5 nm)', 'tab:green'),
        ('bilayer_CuAl', 'Cu/Al bilayer', 'tab:red'),
    ]

    fig, ax = plt.subplots(figsize=(8, 6))
    for tag, label, color in cases:
        fname = f'melt_{tag}.txt'
        if not os.path.exists(fname):
            print(f'{fname} not found - skipped')
            continue
        step, T, PE = read_lammps_output(fname)
        if per_atom:
            N = number_of_atoms(tag)
            PE = PE / N
            print(f'{fname}: {len(T)} points, N = {N} atoms')

        # heating and cooling branches: the turning point is the maximum of T
        turn = np.argmax(smooth(T))
        ax.plot(smooth(T[:turn]), smooth(PE[:turn]), '-', lw=1.6,
                color=color, label=f'{label}: heating')
        ax.plot(smooth(T[turn:]), smooth(PE[turn:]), '--', lw=1.6,
                color=color, label=f'{label}: cooling')

    ax.set_xlabel('Temperature (K)', fontsize=13)
    ax.set_ylabel('Potential energy (eV/atom)' if per_atom
                  else 'Potential energy (eV)', fontsize=13)
    ax.set_title(f'Melting hysteresis - MEAM {metal}', fontsize=14)
    ax.legend(fontsize=9)
    ax.grid(True, alpha=0.3)

    plt.tight_layout()
    plt.savefig(f'hysteresis_{metal}.png', dpi=200)
    print(f'saved hysteresis_{metal}.png')
    if os.environ.get('DISPLAY') or sys.platform in ('win32', 'darwin'):
        plt.show()


if __name__ == '__main__':
    main()
```

### What the script does

1. **`read_lammps_output`** — loads the three columns written by `fix ave/time`.
2. **Energy per atom** — PE is divided by the number of atoms (read from `final_*.data`), otherwise the curves of systems with different N cannot be compared (use `--total` to plot the total PE).
3. **Heating and cooling branches** — solid line for heating, dashed for cooling; a moving average removes the thermal noise. Missing files are skipped, so you can plot the results while other runs are still going.
4. **All curves on one plot** — bulk, slab, nanoparticle and (if present) the Cu/Al bilayer.
5. **Saves a PNG** — `hysteresis_Al.png` or `hysteresis_Cu.png`, ready for a report or a paper.

### Why it is useful

- It allows you to **directly compare** the three geometries.
- You can **measure T_m and T_c** from the graph as the points of the discontinuous jumps in PE.
- You can **quantify the hysteresis width** ΔT = T_m − T_c for each case.
- The CLI argument lets you reuse the same script for both metals without editing.

### Optional refinement — energy per atom

For a more physical plot, divide PE by the number of atoms and plot **energy per atom (eV/atom)**. You can obtain N from the LAMMPS log file (`grep "atoms" log.lammps`) or by adding a compute:

```lammps
variable natoms equal count(all)
```

The script of this lab already normalizes by N automatically.

---
## 8. Case 8 — Cu/Al Bilayer (Two Halves: Copper + Aluminum)

**File:** `melt_bilayer_CuAl.in`

### 8.1 Physics Motivation

In this case we build a **bilayer slab**: the bottom half is copper (fcc),
the top half is aluminum (fcc). Because Cu and Al have different melting points
(1358 K vs. 933 K experimentally), we expect **two separate transitions** in the
energy–temperature curve:

- On heating, the Al part melts **first** (around 900–1000 K), while the Cu part
  is still solid. Later, the Cu part melts (around 1400–1600 K).
- On cooling, the Cu part crystallizes first (higher T), then the Al part
  crystallizes at a lower temperature.

This produces a **two-step hysteresis loop** — an excellent demonstration of how
heterostructures behave differently from pure metals. The internal Cu–Al
interface also acts as a nucleation site for melting and crystallization.

For simplicity, we use a **compromise lattice constant** a = 3.8 Å (between Cu
3.615 Å and Al 4.05 Å), so both metals are slightly strained but the interface
is coherent. Fully periodic boundary conditions (`p p p`) are used, so we focus
on the internal Cu–Al interfaces without free surfaces (because of periodicity in z
there are two interfaces: at z ≈ 30 Å and at the top/bottom of the box). The barostat
(`npt ... aniso`) lets the box relax the misfit strain.

### 8.2 Full Listing

```lammps
# ============================================================
# melt_bilayer_CuAl.in - Melting hysteresis of a Cu/Al bilayer
# ============================================================
units           metal
dimension       3
boundary        p p p
atom_style      atomic
timestep        0.002

# ---------- Lattice ----------
# Compromise lattice constant between Cu (3.615 A) and Al (4.05 A)
lattice         fcc 3.8

# ---------- Box: 8x8x16 lattice units ----------
region          box block 0 8 0 8 0 16
create_box      2 box

# ---------- Fill the whole box with type 1 (Cu) ----------
create_atoms    1 box

# ---------- Top half becomes Al (type 2) ----------
# 7.9 instead of 8: the atomic plane at z = 8 belongs to the top half
region          al_reg block INF INF INF INF 7.9 INF
set             region al_reg type 2

group           cu_group type 1
group           al_group type 2

# ---------- MEAM potential for Cu-Al ----------
# Jelinek et al., Phys. Rev. B 85, 245102 (2012), file AlSiMgCuFe.meam from LAMMPS
# elements in the library: AlS SiS MgS CuS FeS ; type 1 -> CuS, type 2 -> AlS
pair_style      meam
pair_coeff      * * library.meam AlS SiS MgS CuS FeS AlSiMgCuFe.meam CuS AlS
# alternative (parameter file shipped with this tutorial, origin unknown):
# pair_coeff    * * library.meam Cu Al CuAl.meam Cu Al

neighbor        0.3 bin
neigh_modify    delay 10

# ---------- Thermodynamic output ----------
thermo          1000
thermo_style    custom step temp pe ke etotal press vol

# ---------- Write energy + temperature + step to file ----------
compute         mype all pe
compute         mytemp all temp
fix             myout all ave/time 1 1 100 c_mytemp c_mype file melt_bilayer_CuAl.txt

# ---------- Separate energies of the Cu and Al halves (section 8.4) ----------
compute         pe_cu cu_group pe/atom
compute         sum_cu cu_group reduce sum c_pe_cu
compute         pe_al al_group pe/atom
compute         sum_al al_group reduce sum c_pe_al
fix             out_sep all ave/time 100 1 100 c_mytemp c_sum_cu c_sum_al file melt_bilayer_sep.txt

# ---------- Relaxation at 300 K (the box relaxes the misfit strain) ----------
velocity        all create 300.0 12345 dist gaussian mom yes rot yes
fix             npt_relax all npt temp 300.0 300.0 0.1 aniso 0.0 0.0 1.0
run             100000
unfix           npt_relax

# ---------- Heating ----------
fix             npt_heat all npt temp 300.0 2000.0 0.1 aniso 0.0 0.0 1.0
run             500000
unfix           npt_heat

# ---------- Cooling ----------
fix             npt_cool all npt temp 2000.0 300.0 0.1 aniso 0.0 0.0 1.0
run             500000
unfix           npt_cool

write_data      final_bilayer_CuAl.data
```

### 8.3 Command-by-Command Explanation

#### Setup

- **`units metal`, `dimension 3`, `atom_style atomic`, `timestep 0.002`** —
  the same as in the previous cases: Å, eV, ps, K; 3D; point atoms; 2 fs step.
- **`boundary p p p`** — periodic in all directions. There are **no free
  surfaces**. The only interface in the system is the internal Cu–Al boundary.
  This isolates the effect of the heterointerface on melting.

#### Building the bilayer

- **`lattice fcc 3.8`** — compromise fcc lattice constant. Cu would prefer
  3.615 Å, Al 4.05 Å; 3.8 Å is a middle ground so both metals are mildly
  strained but the interface is coherent.
- **`region box block 0 8 0 8 0 16`** — the total simulation box:
  8 × 8 × 16 lattice units = 30.4 × 30.4 × 60.8 Å.
- **`create_box 2 box`** — create the box with **2 atom types** (Cu and Al).
- **`create_atoms 1 box`** — fill the whole box with atoms of **type 1** (Cu).
- **`region al_reg block INF INF INF INF 7.9 INF`** — the top half of the box
  (z from 7.9 lattice units to the top).
- **`set region al_reg type 2`** — change the type of all atoms in the top
  half to **type 2** (Al).

Why not two `create_atoms` commands for two regions (as in the original
version)? The atomic plane at z = 8 belongs to both regions `0 8` and `8 16`,
and it was created twice: 2048 Cu + 2176 Al atoms with 128 pairs of atoms at
the same positions (the simulation explodes). Changing the type of already
existing atoms avoids this problem.

After these commands, the system contains exactly 2048 Cu atoms and 2048 Al atoms
(4096 total), with a flat Cu–Al interface at z ≈ 30.4 Å.

#### Interatomic potential

- **`pair_style meam`** — the C++ implementation of MEAM, capable of
  handling multi-element systems (the old name `meam/c` is not accepted by
  current LAMMPS versions).
- **`pair_coeff * * library.meam AlS SiS MgS CuS FeS AlSiMgCuFe.meam CuS AlS`** — the argument list:
  - `* *` — apply to all type pairs (Cu–Cu, Al–Al, Cu–Al).
  - `library.meam` — global MEAM parameter library. The entries `AlS SiS MgS CuS FeS`
    are the single-element parameters of the Al–Si–Mg–Cu–Fe potential of
    Jelinek et al., Phys. Rev. B 85, 245102 (2012).
  - `AlSiMgCuFe.meam` — the file with the cross-interaction parameters (Cu–Al,
    Al–Si, ...) of the same potential. All five elements must be listed in the
    library part, even if only two are used.
  - final `CuS AlS` — mapping: atom type 1 → Cu, atom type 2 → Al.
  - The original line `pair_coeff * * library.meam Cu Al NULL Cu Al` does not
    describe the Cu–Al interaction at all: `library.meam` contains only
    single-element parameters, and with `NULL` LAMMPS uses default mixing
    rules for Cu–Al. The alternative file `CuAl.meam` of the original tutorial
    can be used as `pair_coeff * * library.meam Cu Al CuAl.meam Cu Al`, but its
    origin is unknown, so the published potential is used by default.

#### Output

- **`compute mype all pe`**, **`compute mytemp all temp`** — as before.
- **`fix myout all ave/time 1 1 100 c_mytemp c_mype file melt_bilayer_CuAl.txt`** —
  writes the file `melt_bilayer_CuAl.txt` with three columns:
  **Step, Temperature (K), Potential Energy (eV)**. The same format as the
  earlier cases, so the same Python script can read it.

#### Relaxation

- **`velocity all create 300.0 12345 dist gaussian`** — initial velocities
  corresponding to 300 K.
- **`fix npt_relax all npt temp 300.0 300.0 0.1 aniso 0.0 0.0 1.0`** — hold the system at 300 K and zero pressure
  for 100 000 steps (200 ps) to relax the Cu–Al interface and release any
  initial strain from the lattice mismatch (`aniso`: x, y and z of the box
  change independently).

#### Heating and cooling

- **`fix npt_heat all npt temp 300.0 2000.0 0.1 aniso 0.0 0.0 1.0`** — ramp from 300 K to
  2000 K over 1 ns.
- **`fix npt_cool all npt temp 2000.0 300.0 0.1 aniso 0.0 0.0 1.0`** — cool from 2000 K back to
  300 K over 1 ns.

The upper temperature (2000 K) is chosen above the melting point of Cu
(~1358 K experimentally) so that **both metals melt** during the heating
stage.

- **`write_data final_bilayer_CuAl.data`** — save the final configuration.

### 8.4 What You Should Observe

Plotting PE vs T for this system reveals a **two-step** behavior:

1. **First jump (~900–1000 K, heating):** the Al sublattice melts.
2. **Second jump (~1400–1600 K, heating):** the Cu sublattice melts.
3. **On cooling:** the reverse happens, but shifted to lower temperatures —
   Cu crystallizes first, then Al.

The hysteresis loop is thus **wider** than for pure Al or pure Cu, and it
contains a **plateau-like intermediate region** where one metal is liquid and
the other is still solid.

To see the two metals separately, the script also writes the energies of the two
halves (this block is already included in `melt_bilayer_CuAl.in`; note that
`compute pe` can only be used for the whole system, so per-group energies are
obtained by summing `pe/atom`):

```lammps
group cu_group type 1
group al_group type 2

compute pe_cu cu_group pe/atom
compute sum_cu cu_group reduce sum c_pe_cu
compute pe_al al_group pe/atom
compute sum_al al_group reduce sum c_pe_al

fix out_sep all ave/time 100 1 100 c_mytemp c_sum_cu c_sum_al file melt_bilayer_sep.txt
```

This produces a file `melt_bilayer_sep.txt` (columns: step, T, PE of Cu, PE of Al) with **two separate energy columns**, letting you track
the Cu and Al subsystems independently and cleanly resolve the two melting
events.

### 8.5 Python Script Update

The Python script from Section 7 already plots the bilayer curve if the file
`melt_bilayer_CuAl.txt` exists. The essential lines are:

```python
step_bil, T_bil, PE_bil = read_lammps_output('melt_bilayer_CuAl.txt')

ax.plot(T_bil, PE_bil, 'D-', ms=3, lw=1.2,
        color='tab:red', label='Cu/Al bilayer')
```

Because the bilayer contains 4096 atoms and the pure systems contain different
numbers, it is strongly recommended to **normalize by atom count** for a fair
comparison:

```python
PE_bulk /= 2048      # bulk Al
PE_slab /= 5248      # slab Al
PE_nano /= 3997      # nanoparticle Al
PE_bil  /= 4096      # Cu/Al bilayer
```

Now the y-axis reads **eV/atom** and all curves are directly comparable. The
bilayer curve will sit between the pure Al and pure Cu curves (because its
average cohesive energy is a weighted mixture of the two).


## 9. Control Questions

Answer these after running the simulations and producing the plots.

1. **Estimate T_m and T_c** for each of the three Al systems (bulk, slab, nano) from the energy–temperature curves. Report the numbers in a table.

2. **Compare the hysteresis widths** ΔT = T_m − T_c for bulk, slab, and nanoparticle. Which system has the widest loop? Which the narrowest? Explain this in terms of nucleation barriers.

3. **Why does the melting temperature decrease** when going from bulk → slab → nanoparticle? Which physical effect dominates in each case (surface premelting, Gibbs–Thomson, curvature-driven melting)?

4. **Estimate the number of atoms in a 5 nm Al nanoparticle** from the geometry (volume × atomic density). Compare with the actual number of atoms in your simulation.

5. **How does the heating rate affect** T_m and T_c? Predict what happens if you increase the number of steps from 500 000 to 2 000 000 (i.e., slow down the ramp). Test your prediction if you have time.

6. **What would change if the thermostat had a very small Tdamp** (e.g., 0.01 ps)? Very large (e.g., 1 ps)? How would the energy–temperature curve look?

7. **What role does the MEAM potential play** compared to a simple Lennard-Jones potential? Which physical properties of Al would be wrong with LJ?

8. **Compare Al and Cu.** Which metal has the higher melting temperature in the simulation? Does it match the experimental values (933 K vs. 1358 K)?

9. **Examine the shape of the energy–temperature curve** near the transition. Why is the transition *sharp* in a perfect bulk crystal but *smoother* in a nanoparticle? (Hint: think about the distribution of local environments.)

10. **What is the finite-size effect** on melting temperature? If you simulated a 10 nm particle instead of 5 nm, would T_m be higher or lower? Use the Gibbs–Thomson relation to make a quantitative prediction.
    
11. **Two-step melting in the bilayer.** From your energy–temperature curve for the Cu/Al bilayer, identify the two melting events and the two crystallization events. Estimate the four transition temperatures and compare them with the corresponding pure-metal values from Sections 3–6. Does the Cu–Al interface make Al melt *earlier* or *later* than in the pure case? Why? (Hint: think about strain, interface energy, and the fact that Cu is a higher-melting-point "substrate".)

---

## 10. Further Reading

- Foiles, S. M., Baskes, M. I., & Daw, M. S. (1986). *Embedded-atom-method functions for the fcc metals Cu, Ag, Au, Ni, Pd, Pt, and their alloys.* Phys. Rev. B, 33, 7983.
- Baskes, M. I. (1992). *Modified embedded-atom potentials for cubic materials and impurities.* Phys. Rev. B, 46, 2727.
- LAMMPS documentation:
  - [pair_style meam](https://docs.lammps.org/pair_meam.html)
  - [fix nvt / npt](https://docs.lammps.org/fix_nh.html)
  - [boundary](https://docs.lammps.org/boundary.html)
- Jelinek, B., Groh, S., Horstemeyer, M. F., Houze, J., Kim, S. G., Wagner, G. J., Moitra, A., & Baskes, M. I. (2012). *Modified embedded atom method potential for Al, Si, Mg, Cu, and Fe alloys.* Phys. Rev. B, 85, 245102.
  - [fix ave/time](https://docs.lammps.org/fix_ave_time.html)
- Frenkel, D., & Smit, B. (2002). *Understanding Molecular Simulation.* Academic Press. Chapter 6 (melting and freezing), Chapter 7 (free-energy calculations).
- Buffat, P., & Borel, J.-P. (1976). *Size effect on the melting temperature of gold particles.* Phys. Rev. A, 13, 2287. — classic experimental paper on nanoparticle melting.



---

## 11. Corrections in this version

The scripts of the original tutorial were tested with LAMMPS (version 10 Dec 2025, Ubuntu package and source build). The following problems were found and fixed. The listings above already contain the corrected versions.

| # | Script | Problem in the original version | Fix |
|---|--------|-------------------------------|-----|
| 1 | all Al scripts | `pair_coeff * * library.meam Al Al.meam Al`: `Al.meam` does not exist in LAMMPS and does not match the first `Al` entry of `library.meam` (there are three `Al` entries, LAMMPS takes the first one). A test NPT heating of an fcc Al crystal shows an energy **drop** at ~450 K: the fcc lattice is unstable with these parameters. Without `Al.meam` (`NULL`) the crystal is stable, but the liquid becomes unstable above ~2000 K. | The published potential of Jelinek et al. (2012), file `AlSiMgCuFe.meam` from LAMMPS: `pair_coeff * * library.meam AlS SiS MgS CuS FeS AlSiMgCuFe.meam AlS`. It gives a = 4.05 Å, E_coh = 3.35 eV and a clear melting jump. |
| 2 | slab Al/Cu | `boundary p p f`: the faces of the box in z are placed at the outermost atoms; atoms that move outside are deleted, LAMMPS stops with `ERROR: Lost atoms: original 5120 current 5067`. | `boundary p p s` (shrink-wrapped). With non-periodic z the plane z = 20 is also filled: 5248 atoms. |
| 3 | nano Al/Cu | The box of 12 lattice units (48.6 Å for Al, 43.4 Å for Cu) is smaller than the sphere diameter (50 Å): the particle was cut by the box faces, and with `f f f` atoms were lost on heating. | Box 16×16×16 lattice units, center at 8·a (32.4 Å for Al, 28.92 Å for Cu), `boundary s s s`. Al: 3997 atoms, Cu: 5473 atoms. |
| 4 | bulk, slab | NVT at the volume of the cold crystal: at 1900 K the pressure is ~12 GPa (120 kbar), which shifts the melting temperature up. | NPT at zero pressure (`iso` for bulk, `x y couple xy` for the slab). |
| 5 | bilayer | `pair_style meam/c`: `ERROR: Pair style meam/c is no longer available`. | `pair_style meam`. |
| 6 | bilayer | `create_atoms` in the regions `0 8` and `8 16` creates the plane z = 8 twice: 2048 Cu + 2176 Al atoms, 128 pairs of overlapping atoms. | `create_atoms 1 box`, then `set region al_reg type 2` for z ≥ 7.9 lattice units: exactly 2048 + 2048 atoms. |
| 7 | bilayer | `pair_coeff ... Cu Al NULL Cu Al`: no Cu–Al cross parameters at all. | Jelinek et al. (2012) potential with Cu–Al parameters, `npt aniso` to relax the misfit strain. |
| 8 | bilayer | `compute pe` for a group (section 8.4) is not allowed: `compute pe` must use group `all`. | Per-group energies from `compute pe/atom` + `compute reduce sum`. |
| 9 | `plot_hysteresis.py` | Total PE of systems with different N on one plot. | Energy per atom, heating/cooling branches, smoothing, missing files skipped. |
| 10 | Installation | `meam/c` mentioned as the modern style; no binary package option. | `sudo apt install lammps` (contains MEAM) or `git clone -b stable`; `pair_style meam`. |

**Quick test of the potentials.** A 500-atom fcc crystal was relaxed (`fix box/relax`) and heated at zero pressure from 300 K to 2000 K (Al) or 2400 K (Cu) in 100 ps:

| Potential | a (Å) | E_coh (eV/atom) | Melting jump at fast heating |
|-----------|-------|-----------------|------------------------------|
| Al, `library.meam Al Al.meam` (original) | 4.05 | 3.58 | fcc unstable at ~450 K |
| Al, Jelinek 2012 (`AlS`, used now) | 4.05 | 3.35 | ~1250 K |
| Cu, `library.meam Cu Cu.meam` (used now) | 3.62 | 3.54 | ~1650 K |
| Cu, Jelinek 2012 (`CuS`, used in the bilayer) | 3.62 | 3.54 | ~1500 K |

At such a fast heating rate (~17 K/ps) a perfect periodic crystal is strongly **superheated**: without free surfaces the liquid must nucleate homogeneously, and the jump appears 20–40 % above the thermodynamic melting point (933 K for Al, 1358 K for Cu). In the slab and in the nanoparticle the free surfaces remove this barrier, so the melting temperature is much closer to (or below) the real T_m. This is exactly what the comparison bulk – slab – nanoparticle in this lab demonstrates. Do not expect the bulk jump at 933 K; the expected values in sections 3 and 8.4 are rough estimates.


# Installing LAMMPS with MEAM Support on Ubuntu

To use LAMMPS with the MEAM (Modified Embedded Atom Method) potential on Ubuntu, either install the ready package or compile LAMMPS from source with the MEAM package enabled.

**Option A — Ubuntu package (simplest).** The package `lammps` of Ubuntu 22.04/24.04 already contains MEAM:

```bash
sudo apt update
sudo apt install lammps
lmp -h | grep -i meam      # must show "meam" among the pair styles
```

The potential files are installed in `/usr/share/lammps/potentials/`. The package version can be older than the current stable release; for this lab that is not a problem.

**Option B — build from source** (newest version, steps 1–4 below). The official download page is [lammps.org/download](https://www.lammps.org/download.html), the source code is on [GitHub](https://github.com/lammps/lammps).

---

## 1. Install Dependencies

Open your terminal and install the required build tools, C++ compiler, and MPI libraries:

```bash
sudo apt update
sudo apt install build-essential cmake git gfortran libopenmpi-dev openmpi-bin
```

---

## 2. Download LAMMPS Source Code

Clone the stable branch of the official LAMMPS repository (or download a stable tarball from [lammps.org/download](https://www.lammps.org/download.html)):

```bash
git clone -b stable https://github.com/lammps/lammps.git
cd lammps
mkdir build
cd build
```

---

## 3. Enable MEAM and Compile with CMake

Configure the build using `cmake` and enable the MEAM package (`PKG_MEAM`):

```bash
sudo apt install cmake      # if needed
```
```bash
cmake -D PKG_MEAM=yes ../cmake
cmake --build . -j4
```

> **Note:** Replace `4` in `-j4` with the number of CPU cores you want to use for fast compilation.

---

## 4. Verify and Use MEAM in LAMMPS

Once compiled, your executable (`lmp`, in the `build` folder) will have MEAM support built-in via `pair_style meam` (in current versions this is the C++ implementation; the old name `meam/c` is no longer accepted). Check it with `./lmp -h | grep meam`. In your LAMMPS input script, define the pair style as:

```lammps
pair_style meam
pair_coeff * * library.meam element1 element2 potential.file element1 element2
```
