"""
bands.py - plot the phonon dispersion of GaAs (LAB #4)

Reads   GaAs.freq.gp   - output of matdyn.x (column 0: q-distance, columns 1..6: frequencies, cm^-1)
        matdyn.in.freq - q-path (labels and number of points per segment)
Writes  phonon_bands.png

Run:  python3 bands.py
"""
import numpy as np
import matplotlib.pyplot as plt

data = np.loadtxt("GaAs.freq.gp")
q = data[:, 0]
freqs = data[:, 1:]                 # 6 branches = 3 * (2 atoms)

# high-symmetry points from matdyn.in.freq
lines = open("matdyn.in.freq").read().split("/")[-1].split("\n")
lines = [l for l in lines if l.strip()]
npts = int(lines[0])
nseg = [int(l.split("!")[0].split()[3]) for l in lines[1:1 + npts]]
labels = [l.split("!")[1].strip() for l in lines[1:1 + npts]]
idx = np.concatenate([[0], np.cumsum(nseg[:-1])])
ticks = q[idx]
names = [lab.replace("G", r"$\Gamma$") for lab in labels]

plt.rcParams["figure.dpi"] = 150
fig, ax = plt.subplots(figsize=(7, 5))
for n in range(freqs.shape[1]):     # NOTE: column 0 is q, so branches are columns 1..6
    ax.plot(q, freqs[:, n], color="tab:blue", lw=1.2)
for t in ticks:
    ax.axvline(t, color="k", lw=0.5, alpha=0.5)
ax.set_xticks(ticks, names)
ax.set_xlim(q[0], q[-1])
ax.set_ylim(0, None)
ax.set_ylabel(r"Frequency (cm$^{-1}$)")
ax.set_title("GaAs, PBE: phonon dispersion (DFPT)")
fig.tight_layout()
fig.savefig("phonon_bands.png")
print("saved phonon_bands.png")
