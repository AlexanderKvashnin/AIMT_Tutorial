"""
dos.py - plot the phonon density of states of GaAs (LAB #4)

Reads   GaAs.dos   - output of matdyn.x with dos=.true.
                     columns: frequency (cm^-1), total DOS, DOS projected on Ga, DOS projected on As
Writes  phonon_dos.png

Run:  python3 dos.py
"""
import numpy as np
import matplotlib.pyplot as plt

freq, dos, pdos_Ga, pdos_As = np.loadtxt("GaAs.dos", unpack=True)

plt.rcParams["figure.dpi"] = 150
fig, ax = plt.subplots(figsize=(7, 4))
ax.plot(freq, dos, c="k", lw=1.2, label="Total")
ax.plot(freq, pdos_Ga, c="tab:blue", lw=1, label="Ga")
ax.plot(freq, pdos_As, c="tab:red", lw=1, label="As")
ax.fill_between(freq, dos, color="0.85")
ax.set_xlabel(r"Frequency $\omega$ (cm$^{-1}$)")
ax.set_ylabel(r"Phonon DOS (states/cm$^{-1}$ per cell)")
ax.set_title("GaAs, PBE: phonon density of states")
ax.legend(frameon=False, loc="upper left")
ax.set_xlim(freq[0], freq[-1])
ax.set_ylim(0, None)
fig.tight_layout()
fig.savefig("phonon_dos.png")
print("saved phonon_dos.png")
# check: the integral of the total DOS must be 3 * (number of atoms) = 6
print("integral of DOS =", round(np.trapezoid(dos, freq), 2))
