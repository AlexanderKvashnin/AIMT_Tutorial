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
