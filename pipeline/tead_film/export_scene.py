#!/usr/bin/env python3
"""
Export exact atomic coordinates from the verified PDB entries into a plain JSON
bundle that a Blender script can read without needing gemmi/rdkit inside Blender.

NOTHING here invents geometry. Every coordinate is read straight out of the
mmCIF / SDF files in assets/. The only derived quantities are:
  - covalent bonds, inferred by interatomic distance (standard practice)
  - van der Waals radii, from a fixed element table
  - the pocket centroid, a mean of ligand atom positions (used to aim the camera)

Usage:  python3 -I export_scene.py
"""
import json, math, sys
from pathlib import Path
import gemmi

HERE = Path(__file__).resolve().parent
ASSETS = HERE / "assets"
OUT = HERE / "blender" / "scene_data.json"

# van der Waals radii (Angstrom), Bondi 1964 / Rowland-Taylor
VDW = {"H":1.20,"C":1.70,"N":1.55,"O":1.52,"S":1.80,"F":1.47,"P":1.80,
       "CL":1.75,"BR":1.85,"I":1.98,"SE":1.90}
# covalent radii for bond inference
COV = {"H":0.31,"C":0.76,"N":0.71,"O":0.66,"S":1.05,"F":0.57,"P":1.07,
       "CL":1.02,"BR":1.20,"I":1.39,"SE":1.20}

def el(a):
    return a.element.name.upper()

def atom_rec(a):
    p = a.pos
    e = el(a)
    return {"e": e, "p": [round(p.x,3), round(p.y,3), round(p.z,3)],
            "r": VDW.get(e, 1.70), "n": a.name}

def infer_bonds(atoms, slack=0.45):
    """Distance-based covalent bond inference. O(n^2) but n is small here."""
    bonds = []
    n = len(atoms)
    for i in range(n):
        ei = atoms[i]["e"]; pi = atoms[i]["p"]
        ri = COV.get(ei, 0.76)
        for j in range(i+1, n):
            ej = atoms[j]["e"]; pj = atoms[j]["p"]
            rj = COV.get(ej, 0.76)
            cut = ri + rj + slack
            dx = pi[0]-pj[0]; dy = pi[1]-pj[1]; dz = pi[2]-pj[2]
            if dx*dx + dy*dy + dz*dz <= cut*cut:
                bonds.append([i, j])
    return bonds

def load(name):
    st = gemmi.read_structure(str(ASSETS / name))
    st.setup_entities()
    st.remove_alternative_conformations()
    st.remove_hydrogens()
    return st

def is_aa(res):
    info = gemmi.find_tabulated_residue(res.name)
    return bool(info and info.is_amino_acid())

def chain_by_name(model, want):
    for ch in model:
        if ch.name == want:
            return ch
    raise SystemExit(f"chain {want} not found; have {[c.name for c in model]}")

def read_sdf(path):
    """Minimal V2000 SDF reader - no rdkit needed, no geometry altered."""
    lines = Path(path).read_text().splitlines()
    na = int(lines[3][0:3]); nb = int(lines[3][3:6])
    atoms, bonds = [], []
    for k in range(4, 4+na):
        L = lines[k]
        x, y, z = float(L[0:10]), float(L[10:20]), float(L[20:30])
        e = L[31:34].strip().upper()
        if e == "H":
            continue
        atoms.append({"e": e, "p": [round(x,3), round(y,3), round(z,3)],
                      "r": VDW.get(e,1.70), "n": e})
    keep = na  # we dropped H, so re-infer bonds by distance for safety
    bonds = infer_bonds(atoms)
    return atoms, bonds

# ---------------------------------------------------------------- hero shot
# 7CNL chain B = TEAD3 YAP-binding domain (crystallographic).
# VT3989_modelled_in_7CNL.sdf = MODELLED pose, flagged everywhere downstream.
st = load("7CNL.cif")
model = st[0]
ch = chain_by_name(model, "B")

protein, ca_trace = [], []
for res in ch:
    if not is_aa(res):
        continue
    for a in res:
        protein.append([round(a.pos.x,3), round(a.pos.y,3), round(a.pos.z,3),
                        VDW.get(el(a), 1.70)])
    ca = res.find_atom("CA", "*")
    if ca:
        ca_trace.append([round(ca.pos.x,3), round(ca.pos.y,3), round(ca.pos.z,3),
                         res.seqid.num])

# pocket wall residues verified earlier + the palmitoylation cysteine
WALL = {232, 248, 249, 364, 372}
CYS = 368
wall_atoms, cys_atoms = [], []
for res in ch:
    if not is_aa(res):
        continue
    if res.seqid.num in WALL:
        wall_atoms += [atom_rec(a) for a in res]
    if res.seqid.num == CYS:
        cys_atoms += [atom_rec(a) for a in res]

lig_atoms, lig_bonds = read_sdf(ASSETS / "VT3989_modelled_in_7CNL.sdf")

cen = [sum(a["p"][i] for a in lig_atoms)/len(lig_atoms) for i in range(3)]

data = {
    "source": {
        "protein": "PDB 7CNL chain B (TEAD3 YAP-binding domain), crystallographic",
        "ligand": "VT3989_modelled_in_7CNL.sdf - MODELLED POSE, NOT EXPERIMENTAL",
        "note": "coordinates copied verbatim; bonds inferred by distance only",
    },
    "protein_spheres": protein,          # [x,y,z,vdw] for surface density grid
    "ca_trace": ca_trace,                # [x,y,z,resnum] in residue order
    "wall": {"atoms": wall_atoms, "bonds": infer_bonds(wall_atoms)},
    "cys": {"atoms": cys_atoms, "bonds": infer_bonds(cys_atoms)},
    "ligand": {"atoms": lig_atoms, "bonds": lig_bonds},
    "pocket_center": [round(c,3) for c in cen],
}

OUT.parent.mkdir(parents=True, exist_ok=True)
OUT.write_text(json.dumps(data))
print(f"protein atoms    : {len(protein)}")
print(f"CA trace         : {len(ca_trace)} residues "
      f"({ca_trace[0][3]}-{ca_trace[-1][3]})")
print(f"wall atoms       : {len(wall_atoms)}  bonds {len(data['wall']['bonds'])}")
print(f"Cys{CYS} atoms     : {len(cys_atoms)}")
print(f"ligand atoms     : {len(lig_atoms)}  bonds {len(lig_bonds)}")
print(f"pocket center    : {data['pocket_center']}")
print(f"-> {OUT}  ({OUT.stat().st_size/1024:.0f} KB)")
