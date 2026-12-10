"""
bands.py - plot the electronic band structure of diamond (LAB #3)

Reads
    C_bands.dat.gnu  - output of bands.x  (two columns: k-distance, energy; bands separated by blank lines)
    output.scf       - output of pw.x scf (top of the valence band, "highest occupied level")
    input.5.bands    - k-path (labels of the high-symmetry points)
Writes
    bands.png

Run:  python3 bands.py
"""
import re
import numpy as np
import matplotlib.pyplot as plt

# ---------- 1. band energies ----------
# the bands are separated by empty lines -> split the file into blocks
blocks = open("C_bands.dat.gnu").read().strip().split("\n\n")
bands = np.array([np.loadtxt(b.splitlines())[:, 1] for b in blocks])   # shape (n_bands, n_k)
k = np.loadtxt(blocks[0].splitlines())[:, 0]                           # distances along the path

# ---------- 2. top of the valence band from the scf output ----------
scf = open("output.scf").read()
m = re.search(r"highest occupied, lowest unoccupied level \(ev\):\s+(\S+)\s+(\S+)", scf)
E_VBM = float(m.group(1))

# ---------- 3. high-symmetry points from the bands input ----------
lines = open("input.5.bands").read().split("K_POINTS")[1].splitlines()[1:]
npts = int(lines[0].split()[0])
labels, nseg = [], []
for line in lines[1:1 + npts]:
    parts = line.split("!")
    nseg.append(int(parts[0].split()[3]))
    labels.append(parts[1].split()[0])
# index of each high-symmetry point in the list of k-points
idx = np.concatenate([[0], np.cumsum(nseg[:-1])])

# a segment with only 1 point (e.g. X|M) is a "jump" between two parts of the path:
# bands.x gives both points the same coordinate, we only join their labels
for i in range(len(idx) - 1):
    if nseg[i] == 1:
        labels[i + 1] = labels[i] + "|" + labels[i + 1]
        labels[i] = None
ticks = [k[i] for i, lab in zip(idx, labels) if lab is not None]
names = [lab.replace("G", r"$\Gamma$") for lab in labels if lab is not None]

# ---------- 4. plot ----------
plt.rcParams["figure.dpi"] = 150
fig, ax = plt.subplots(figsize=(7, 5))
# do not draw a line across the jump: split the path where k does not change
breaks = np.where(np.diff(k) < 1e-8)[0] + 1
for b in bands:
    color = "tab:blue" if b.max() <= E_VBM + 1e-3 else "tab:red"
    for kk, bb in zip(np.split(k, breaks), np.split(b, breaks)):
        ax.plot(kk, bb - E_VBM, color=color, lw=1)
for t in ticks:
    ax.axvline(t, color="k", lw=0.5, alpha=0.5)
ax.axhline(0, color="k", ls="--", lw=0.8)
ax.set_xticks(ticks, names)
ax.set_xlim(k[0], k[-1])
ax.set_ylim(-22, 12)
ax.set_ylabel(r"$E - E_\mathrm{VBM}$ (eV)")
ax.set_title("Diamond (8-atom cubic cell), PBE band structure")
fig.tight_layout()
fig.savefig("bands.png")
print("saved bands.png")
