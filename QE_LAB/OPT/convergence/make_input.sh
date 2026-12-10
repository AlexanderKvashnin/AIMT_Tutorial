#!/bin/bash
# usage: make_input.sh ECUT K  -> prints a pw.x scf input for diamond (8-atom cubic cell)
ECUT=$1; K=$2
cat <<EOI
 &control
    calculation  = 'scf'
    prefix       = 'C_${ECUT}_${K}'
    pseudo_dir   = '../'   ! the UPF file is in the OPT folder
    outdir       = './tmp'
    tstress      = .true.
    tprnfor      = .true.
 /
 &system
    ibrav=0
    nat=8
    ntyp=1
    ecutwfc=${ECUT}
    occupations = 'smearing'
    degauss=0.05
 /
 &electrons
    conv_thr = 1d-10
    mixing_beta=0.3
 /
ATOMIC_SPECIES
C 12 C.pbe-n-rrkjus_psl.1.0.0.UPF
ATOMIC_POSITIONS {crystal}
C 0.250000 0.750000 0.250000
C 0.000000 0.000000 0.500000
C 0.250000 0.250000 0.750000
C 0.000000 0.500000 0.000000
C 0.750000 0.750000 0.750000
C 0.500000 0.000000 0.000000
C 0.750000 0.250000 0.250000
C 0.500000 0.500000 0.500000
CELL_PARAMETERS {Angstrom}
3.570400 0.000000 0.000000
0.000000 3.570400 0.000000
0.000000 0.000000 3.570400
K_POINTS {automatic}
  ${K} ${K} ${K} 1 1 1
EOI
