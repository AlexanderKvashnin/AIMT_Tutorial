"""
dos.py - plot the electronic density of states of diamond (LAB #2)

Reads
    C.dos.dat     - output of dos.x   (columns: E (eV), DOS, integrated DOS)
    output.nscf   - output of pw.x nscf (eigenvalues, used to find the band gap)
Writes
    dos.png

Run:  python3 dos.py
"""
import re
import numpy as np
import matplotlib.pyplot as plt

N_OCC = 16          # number of occupied bands = 32 valence electrons / 2

# ---------- 1. DOS from dos.x ----------
with open("C.dos.dat") as f:
    header = f.readline()
E_fermi_dosx = float(re.search(r"EFermi\s*=\s*(\S+)", header).group(1))
E, dos, idos = np.loadtxt("C.dos.dat", unpack=True)

# ---------- 2. band edges from the eigenvalues in output.nscf ----------
def read_eigenvalues(filename):
    """Return array (n_kpoints, n_bands) with Kohn-Sham energies in eV."""
    text = open(filename).read()
    # keep only the last block of eigenvalues (after 'End of band structure calculation')
    text = text.split("End of band structure calculation")[-1]
    blocks = re.findall(r"k =.*?bands \(ev\):\s*\n(.*?)(?=\n\s*\n\s*(?:k =|occupation|the Fermi|highest|Writing))",
                        text, re.S)
    eig = []
    for b in blocks:
        # numbers can stick together (e.g. -10.1234-9.8765), so use a regex
        vals = [float(x) for x in re.findall(r"-?\d+\.\d+", b)]
        eig.append(vals)
    return np.array(eig)

eig = read_eigenvalues("output.nscf")
VBM = eig[:, N_OCC - 1].max()       # top of the valence band
CBM = eig[:, N_OCC].min()           # bottom of the conduction band
gap = CBM - VBM
print(f"k-points read     : {len(eig)}")
print(f"E_Fermi (dos.x)   : {E_fermi_dosx:.3f} eV")
print(f"VBM = {VBM:.3f} eV,  CBM = {CBM:.3f} eV,  band gap = {gap:.3f} eV")

# ---------- 3. plot, energy measured from the top of the valence band ----------
plt.rcParams["figure.dpi"] = 150
fig, ax = plt.subplots(figsize=(7, 4))
x = E - VBM
ax.plot(x, dos, color="k", lw=1)
ax.fill_between(x, dos, where=(x <= 0), color="tab:blue", alpha=0.3, label="occupied states")
ax.axvspan(0, gap, color="gold", alpha=0.3, label=f"band gap = {gap:.2f} eV")
ax.axvline(0, color="k", ls="--", lw=0.8)
ax.set_xlim(-25, 15)
ax.set_ylim(0, None)
ax.set_xlabel(r"$E - E_\mathrm{VBM}$ (eV)")
ax.set_ylabel("DOS (states/eV per cell)")
ax.set_title("Diamond, PBE: electronic density of states")
ax.legend(frameon=False, loc="upper left")
fig.tight_layout()
fig.savefig("dos.png")
print("saved dos.png")
