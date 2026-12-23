# Blender 4.0 scene builder - photoreal Cycles render of the TEAD3 lipid pocket.
# Run:  blender -b -P blender/hero.py -- [--res 1920x1080] [--samples 96] [--out path]
#
# Every atom position comes from blender/scene_data.json, which export_scene.py
# copied verbatim out of assets/7CNL.cif and the modelled-pose SDF. This script
# only decides how those coordinates are LIT and SHADED. It moves nothing.
import bpy, bmesh, json, math, sys, os
from mathutils import Vector

# Works both as `blender -b -P hero.py -- ...` and as `python -m` with the
# pip-installed `bpy` module, where there is no `--` separator.
ARGV = sys.argv[sys.argv.index("--")+1:] if "--" in sys.argv else sys.argv[1:]
def arg(flag, default, cast=str):
    return cast(ARGV[ARGV.index(flag)+1]) if flag in ARGV else default

RES     = arg("--res", "1920x1080")
SAMPLES = arg("--samples", 96, int)
OUT     = arg("--out", "/tmp/claude-0/s/721966798707/scratchpad/hero.png")
SHOT    = arg("--shot", "pocket")
NOVOL   = "--novol" in ARGV          # drop the world volume scatter
NOTRANS = "--notrans" in ARGV        # drop glass-style transmission on the surface
FRAME_SCALE = arg("--framing", 0.0, float)   # override camera pull-back
ANIM    = "--anim" in ARGV
NFRAMES = arg("--frames", 200, int)
FDIR    = arg("--fdir", "blender/anim")
W, H    = (int(v) for v in RES.split("x"))

HERE = os.path.dirname(os.path.realpath(__file__))
D = json.load(open(os.path.join(HERE, "scene_data.json")))

# ----------------------------------------------------------------- palette
C_SURF  = (0.055, 0.345, 0.420, 1.0)   # TEAD surface, desaturated teal
C_RIB   = (0.090, 0.520, 0.600, 1.0)   # backbone ribbon
C_DRUG  = (0.180, 0.950, 0.560, 1.0)   # the compound
C_CYS   = (0.980, 0.820, 0.180, 1.0)   # Cys368
C_WALL  = (0.650, 0.380, 0.950, 1.0)   # pocket wall residues

def clear():
    bpy.ops.wm.read_factory_settings(use_empty=True)

def mat(name, base, rough=0.35, metal=0.0, trans=0.0, sss=0.0,
        coat=0.0, emis=None, emis_str=0.0, ior=1.45, alpha=1.0):
    m = bpy.data.materials.new(name); m.use_nodes = True
    b = m.node_tree.nodes["Principled BSDF"]
    def S(k, v):
        if k in b.inputs: b.inputs[k].default_value = v
    S("Base Color", base); S("Roughness", rough); S("Metallic", metal)
    S("Transmission Weight", trans); S("Subsurface Weight", sss)
    S("Coat Weight", coat); S("IOR", ior); S("Alpha", alpha)
    if sss:
        S("Subsurface Radius", (1.4, 0.8, 0.6)); S("Subsurface Scale", 0.6)
    if emis:
        S("Emission Color", emis); S("Emission Strength", emis_str)
    if alpha < 1.0 or trans > 0:
        m.blend_method = 'BLEND'
    return m

def sphere_proto(r, segs=24, rings=16):
    bpy.ops.mesh.primitive_uv_sphere_add(radius=r, segments=segs, ring_count=rings)
    o = bpy.context.object
    bpy.ops.object.shade_smooth()
    return o

def atoms_as_spheres(name, atoms, scale, material, segs=24):
    """One mesh datablock, many linked instances - cheap for Cycles."""
    if not atoms: return []
    proto = sphere_proto(1.0, segs, segs*2//3)
    proto.name = f"{name}_proto"
    proto.data.materials.append(material)
    objs = []
    for i, a in enumerate(atoms):
        o = proto.copy()                    # linked duplicate, shares mesh
        o.name = f"{name}_{i}"
        o.location = Vector(a["p"] if isinstance(a, dict) else a[:3])
        r = (a["r"] if isinstance(a, dict) else a[3]) * scale
        o.scale = (r, r, r)
        bpy.context.collection.objects.link(o)
        objs.append(o)
    bpy.data.objects.remove(proto, do_unlink=True)
    return objs

def bonds_as_cylinders(name, atoms, bonds, radius, material):
    if not bonds: return []
    bpy.ops.mesh.primitive_cylinder_add(radius=1.0, depth=1.0, vertices=16)
    proto = bpy.context.object; proto.name = f"{name}_bproto"
    bpy.ops.object.shade_smooth()
    proto.data.materials.append(material)
    objs = []
    for k, (i, j) in enumerate(bonds):
        p = Vector(atoms[i]["p"]); q = Vector(atoms[j]["p"])
        d = q - p; L = d.length
        if L < 1e-6: continue
        o = proto.copy(); o.name = f"{name}_b{k}"
        o.location = (p + q) * 0.5
        o.rotation_mode = 'QUATERNION'
        o.rotation_quaternion = d.to_track_quat('Z', 'Y')
        o.scale = (radius, radius, L)
        bpy.context.collection.objects.link(o)
        objs.append(o)
    bpy.data.objects.remove(proto, do_unlink=True)
    return objs

def ribbon(name, trace, radius, material):
    cu = bpy.data.curves.new(name, 'CURVE'); cu.dimensions = '3D'
    sp = cu.splines.new('POLY'); sp.points.add(len(trace)-1)
    for i, t in enumerate(trace):
        sp.points[i].co = (t[0], t[1], t[2], 1.0)
    cu.bevel_depth = radius
    cu.bevel_resolution = 6
    cu.resolution_u = 6
    cu.use_fill_caps = True
    o = bpy.data.objects.new(name, cu)
    o.data.materials.append(material)
    bpy.context.collection.objects.link(o)
    mod = o.modifiers.new("smooth", 'SMOOTH'); mod.factor = 1.0; mod.iterations = 8
    bpy.ops.object.select_all(action='DESELECT')
    o.select_set(True); bpy.context.view_layer.objects.active = o
    bpy.ops.object.shade_smooth()
    return o

# =========================================================== build the scene
clear()
scene = bpy.context.scene
ENGINE = arg("--engine", "CYCLES")
scene.render.engine = 'BLENDER_EEVEE' if ENGINE.upper().startswith("EEVEE") else 'CYCLES'
if scene.render.engine == 'CYCLES':
    scene.cycles.device = 'CPU'
scene.cycles.samples = SAMPLES
if scene.render.engine == 'BLENDER_EEVEE':
    try:
        scene.eevee.taa_render_samples = SAMPLES
    except Exception as e:
        print("[hero] eevee sample set failed:", e)
scene.cycles.use_denoising = True
try:
    scene.cycles.denoiser = 'OPENIMAGEDENOISE'
except TypeError:
    # Distro builds of Blender ship without OIDN compiled in. Fall back to
    # raw path tracing; the caller must then supply more samples.
    scene.cycles.use_denoising = False
    print("[hero] WARNING: no denoiser in this Blender build")
scene.cycles.use_adaptive_sampling = True
scene.cycles.adaptive_threshold = 0.01
scene.cycles.max_bounces = 8
scene.cycles.transmission_bounces = 8
scene.cycles.caustics_reflective = False
scene.cycles.caustics_refractive = False
scene.render.resolution_x, scene.render.resolution_y = W, H
scene.render.resolution_percentage = 100
scene.render.film_transparent = False
scene.render.image_settings.file_format = 'PNG'
for _vt in ('Filmic', 'AgX', 'Standard'):
    try:
        scene.view_settings.view_transform = _vt; break
    except TypeError:
        continue
for _lk in ('Medium High Contrast', 'AgX - Medium High Contrast', 'None'):
    try:
        scene.view_settings.look = _lk; break
    except TypeError:
        continue

m_surf = mat("surf", C_SURF, rough=0.20,
             trans=0.0 if NOTRANS else 0.22,
             sss=0.0 if NOTRANS else 0.30,
             coat=0.40, ior=1.36, alpha=0.34)
m_rib  = mat("rib",  C_RIB,  rough=0.30, coat=0.25)
m_drug = mat("drug", C_DRUG, rough=0.16, coat=0.60, emis=C_DRUG, emis_str=0.55)
m_cys  = mat("cys",  C_CYS,  rough=0.18, metal=0.25, coat=0.5, emis=C_CYS, emis_str=0.35)
m_wall = mat("wall", C_WALL, rough=0.28, coat=0.3)

# --- surface (imported from marching cubes over the real atoms) ------------
bpy.ops.wm.ply_import(filepath=os.path.join(HERE, "surface.ply"))
surf = bpy.context.object; surf.name = "TEAD_surface"
surf.data.materials.append(m_surf)
bpy.ops.object.shade_smooth()
surf.visible_shadow = False          # let the pocket interior stay lit
surf.visible_diffuse = False         # and stop it washing colour onto the drug

# --- backbone, pocket wall, Cys368, compound -------------------------------
rib = ribbon("backbone", D["ca_trace"], 0.42, m_rib)
atoms_as_spheres("wall", D["wall"]["atoms"], 0.26, m_wall, segs=18)
bonds_as_cylinders("wall", D["wall"]["atoms"], D["wall"]["bonds"], 0.14, m_wall)
atoms_as_spheres("cys",  D["cys"]["atoms"],  0.34, m_cys, segs=20)
bonds_as_cylinders("cys", D["cys"]["atoms"], D["cys"]["bonds"], 0.17, m_cys)
atoms_as_spheres("drug", D["ligand"]["atoms"], 0.52, m_drug, segs=28)
bonds_as_cylinders("drug", D["ligand"]["atoms"], D["ligand"]["bonds"], 0.20, m_drug)

# ------------------------------------------------------------------- world
world = bpy.data.worlds.new("W"); scene.world = world
world.use_nodes = True
bg = world.node_tree.nodes["Background"]
bg.inputs[0].default_value = (0.012, 0.028, 0.045, 1.0)
bg.inputs[1].default_value = 1.0
# thin volumetric haze so the key light reads as a shaft
nt = world.node_tree
if not NOVOL:
    vol = nt.nodes.new("ShaderNodeVolumeScatter")
    vol.inputs["Color"].default_value = (0.35, 0.70, 0.85, 1.0)
    vol.inputs["Density"].default_value = 0.0016
    nt.links.new(vol.outputs[0], nt.nodes["World Output"].inputs["Volume"])

# ------------------------------------------------------------------ camera
center = Vector(D["pocket_center"])
allp = [Vector(p[:3]) for p in D["protein_spheres"]]
centroid = sum(allp, Vector()) / len(allp)
# radius of the protein as seen from the pocket - the camera must clear this,
# because the lipid pocket is INTERIOR: a short offset puts the lens inside
# the molecule, which is what happened on the first attempt.
radius = max((p - centroid).length for p in allp)

out_dir = center - centroid
out_dir = out_dir.normalized() if out_dir.length > 3.0 else Vector((1.0, 0.0, 0.0))
# lift the eye off the equator so the pocket mouth is not seen edge-on
out_dir = (out_dir + Vector((0.0, 0.0, 0.45))).normalized()

FRAMING = {"pocket": 1.55, "wide": 2.60}
_f = FRAME_SCALE or FRAMING.get(SHOT, 1.55)
cam_loc = centroid + out_dir * (radius * _f)

cam_data = bpy.data.cameras.new("cam")
cam_data.lens = 58
cam_data.dof.use_dof = True
cam_data.dof.focus_distance = (cam_loc - center).length
cam_data.dof.aperture_fstop = 4.0
cam = bpy.data.objects.new("cam", cam_data)
cam.location = cam_loc
bpy.context.collection.objects.link(cam)
scene.camera = cam
trk = cam.constraints.new('TRACK_TO'); trk.track_axis = 'TRACK_NEGATIVE_Z'; trk.up_axis = 'UP_Y'
empty = bpy.data.objects.new("aim", None); empty.location = center
bpy.context.collection.objects.link(empty)
trk.target = empty

# ------------------------------------------------------------------ lights
def area(name, loc, energy, size, color=(1,1,1), aim=center):
    d = bpy.data.lights.new(name, 'AREA'); d.energy = energy; d.size = size
    d.color = color
    o = bpy.data.objects.new(name, d); o.location = Vector(loc)
    bpy.context.collection.objects.link(o)
    t = o.constraints.new('TRACK_TO'); t.track_axis = 'TRACK_NEGATIVE_Z'; t.up_axis = 'UP_Y'
    t.target = empty
    return o

side = out_dir.cross(Vector((0, 0, 1))).normalized()
R = radius
# inverse-square: energy has to grow with the square of the rig distance
E = (R / 25.0) ** 2
area("key",  centroid + out_dir*R*1.3 + side*R*1.1 + Vector((0,0,R*0.9)),
     30000*E, R*0.8, (1.00,0.96,0.90))
area("fill", centroid + out_dir*R*1.0 - side*R*1.4 + Vector((0,0,-R*0.3)),
      9000*E, R*1.1, (0.45,0.72,1.00))
area("rim",  centroid - out_dir*R*1.5 + Vector((0,0,R*0.7)),
     20000*E, R*0.7, (0.35,1.00,0.80))

print(f"[hero] {W}x{H} samples={SAMPLES} shot={SHOT} "
      f"objects={len(bpy.data.objects)} engine={scene.render.engine}")

if not ANIM:
    scene.render.filepath = OUT
    bpy.ops.render.render(write_still=True)
    print(f"[hero] wrote {OUT}")
else:
    # ---------------------------------------------------------------- camera move
    # A slow orbit around the pocket axis with a gentle push-in. Every frame is a
    # pure function of its index, so the sequence is resumable: an interrupted run
    # picks up exactly where it stopped and the frames still match.
    import math, time
    os.makedirs(FDIR, exist_ok=True)
    base_dir = out_dir.copy()
    axis = Vector((0.0, 0.0, 1.0))
    SWEEP = 34.0        # degrees of orbit, total
    PUSH  = 0.26        # fraction of the start distance travelled inward
    start_f = FRAME_SCALE or FRAMING.get(SHOT, 2.60)

    done = 0
    t_start = time.time()
    for i in range(NFRAMES):
        path = os.path.join(FDIR, f"f{i:05d}.png")
        if os.path.exists(path) and os.path.getsize(path) > 2048:
            continue                                  # already rendered - skip
        u = i / max(NFRAMES - 1, 1)
        ease = u * u * (3.0 - 2.0 * u)                # smoothstep, no sudden starts
        ang = math.radians((ease - 0.5) * SWEEP)
        d = base_dir.copy()
        d.rotate(__import__("mathutils").Matrix.Rotation(ang, 4, axis))
        f = start_f * (1.0 - PUSH * ease)
        cam.location = centroid + d * (radius * f)
        cam.data.dof.focus_distance = (cam.location - center).length
        scene.render.filepath = path
        bpy.ops.render.render(write_still=True)
        done += 1
        el = time.time() - t_start
        print(f"[anim] {i+1}/{NFRAMES}  {el/done:.0f}s/frame  "
              f"eta {(NFRAMES-i-1)*el/done/3600:.1f}h", flush=True)
    print(f"[anim] complete: {NFRAMES} frames in {FDIR}")
