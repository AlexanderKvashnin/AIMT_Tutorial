#!/bin/sh
# Extract lattice parameter and stresses (kbar) from output.relax.* files
# data.cell : alat (bohr)
# data.c11  : sigma_xx (kbar) -> gives C11 for the strain along x
# data.c12  : sigma_yy (kbar) -> gives C12
# data.c13  : sigma_zz (kbar) -> gives C13

rm -f data.cell data.c11 data.c12 data.c13    # start from empty files

for i in 0990 0995 1000 1005 1010
do

cat output.relax.$i | grep alat | awk '{print $5}'| head -1 >> data.cell
cat output.relax.$i | grep "total   stress" -A1 | tail -1 | awk '{print $4}' >> data.c11
cat output.relax.$i | grep "total   stress" -A2 | tail -1 | awk '{print $5}' >> data.c12
cat output.relax.$i | grep "total   stress" -A3 | tail -1 | awk '{print $6}' >> data.c13

done
