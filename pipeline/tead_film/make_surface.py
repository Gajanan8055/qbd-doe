#!/usr/bin/env python3
"""
Build a smooth molecular surface mesh from the exact atom positions exported by
export_scene.py, and write it as a binary PLY for Blender to import.

Method: Gaussian ("blobby") density field, rho(x) = sum_i exp(-d*((|x-xi|/Ri)^2 - 1)),
iso-contoured at 1.0 by marching cubes. This is the standard smooth-surface
formulation (Blinn 1982); it does not move or invent atoms - it only draws a
boundary around the ones that are there.

Usage: python3 -I make_surface.py [--spacing 0.5] [--decay 2.2] [--probe 1.3]
"""
import json, struct, sys, time
from pathlib import Path
import numpy as np
from skimage import measure

HERE = Path(__file__).resolve().parent
BL = HERE / "blender"

def arg(flag, default, cast=float):
    if flag in sys.argv:
        return cast(sys.argv[sys.argv.index(flag) + 1])
    return default

SPACING = arg("--spacing", 0.5)
DECAY   = arg("--decay", 2.2)
PROBE   = arg("--probe", 1.3)

data = json.loads((BL / "scene_data.json").read_text())
A = np.asarray(data["protein_spheres"], dtype=np.float64)   # x,y,z,vdw
xyz, rad = A[:, :3], A[:, 3] + PROBE

lo = xyz.min(0) - (rad.max() + 2.0)
hi = xyz.max(0) + (rad.max() + 2.0)
dims = np.ceil((hi - lo) / SPACING).astype(int) + 1
print(f"atoms {len(xyz)}  grid {tuple(dims)} = {np.prod(dims)/1e6:.2f} M voxels"
      f"  spacing {SPACING} A")

rho = np.zeros(dims, dtype=np.float32)
t0 = time.time()
# Accumulate each atom's Gaussian into a local window only.
for (c, R) in zip(xyz, rad):
    reach = R * 1.9                       # beyond this the Gaussian is negligible
    i0 = np.maximum(((c - reach - lo) / SPACING).astype(int), 0)
    i1 = np.minimum(((c + reach - lo) / SPACING).astype(int) + 1, dims)
    if np.any(i1 <= i0):
        continue
    gx = lo[0] + np.arange(i0[0], i1[0]) * SPACING - c[0]
    gy = lo[1] + np.arange(i0[1], i1[1]) * SPACING - c[1]
    gz = lo[2] + np.arange(i0[2], i1[2]) * SPACING - c[2]
    d2 = (gx[:, None, None]**2 + gy[None, :, None]**2 + gz[None, None, :]**2)
    rho[i0[0]:i1[0], i0[1]:i1[1], i0[2]:i1[2]] += np.exp(
        -DECAY * (d2 / (R * R) - 1.0)).astype(np.float32)
print(f"density  {time.time()-t0:.1f}s   max {rho.max():.2f}")

verts, faces, normals, _ = measure.marching_cubes(rho, level=1.0, spacing=(SPACING,)*3)
verts = verts + lo
print(f"surface  {len(verts)} verts  {len(faces)} faces")

# ---- binary little-endian PLY with vertex normals -------------------------
out = BL / "surface.ply"
with open(out, "wb") as f:
    f.write(b"ply\nformat binary_little_endian 1.0\n")
    f.write(f"element vertex {len(verts)}\n".encode())
    f.write(b"property float x\nproperty float y\nproperty float z\n")
    f.write(b"property float nx\nproperty float ny\nproperty float nz\n")
    f.write(f"element face {len(faces)}\n".encode())
    f.write(b"property list uchar int vertex_indices\nend_header\n")
    vn = np.hstack([verts, -normals]).astype("<f4")
    f.write(vn.tobytes())
    fb = bytearray()
    for tri in faces.astype("<i4"):
        fb += b"\x03" + tri.tobytes()
    f.write(bytes(fb))
print(f"-> {out}  ({out.stat().st_size/1e6:.1f} MB)")
