"""kit3d - building blocks for the blender-3d skill. Tested with Blender 5.1 and 5.3.

Use inside Blender (BlenderMCP execute code, or `blender -b -P file.py`):
    import sys; sys.path.insert(0, r"<skill folder>/scripts"); import kit3d as k
Every function is seeded and returns what it made, so a step can be re-run and tuned.
Units are metres. Licence: CC-BY-NC-SA-4.0, HCvCH, github.com/HCvCH/claude-auto-kit
"""
import math
import os
import random

import bpy
from mathutils import Quaternion, Vector, noise

# ---------- basics ----------------------------------------------------------


def col(name):
    """Get or create a collection linked to the scene."""
    c = bpy.data.collections.get(name) or bpy.data.collections.new(name)
    if c.name not in bpy.context.scene.collection.children:
        bpy.context.scene.collection.children.link(c)
    return c


def obj(name, data, collection="Scene"):
    """Create an object; an old one with the same name is replaced, so steps can be re-run."""
    old = bpy.data.objects.get(name)
    if old:
        bpy.data.objects.remove(old)
    o = bpy.data.objects.new(name, data)
    col(collection).objects.link(o)
    return o


def mesh(name, verts, faces, collection="Scene", uvs=None, smooth=False, mat=None):
    me = bpy.data.meshes.new(name)
    me.from_pydata(verts, [], faces)
    if uvs:
        layer = me.uv_layers.new(name="UVMap")
        for i, uv in enumerate(uvs):
            layer.data[i].uv = uv
    me.update()
    if smooth:
        me.shade_smooth()
    o = obj(name, me, collection)
    if mat:
        me.materials.append(mat)
    return o


def setup(engine="CYCLES", res=(1080, 1920), fps=30, seconds=6, samples=256, view="AgX"):
    """Step 1. Picks the GPU if there is one. view: 'AgX', 'ACES 2.0', 'ACES 1.3', 'Standard' ..."""
    s = bpy.context.scene
    s.render.engine = engine
    s.render.resolution_x, s.render.resolution_y = res
    s.render.fps, s.frame_start, s.frame_end = fps, 1, int(fps * seconds)
    s.view_settings.view_transform = view
    device = "CPU"
    if engine == "CYCLES":
        s.cycles.samples = samples
        s.cycles.use_adaptive_sampling = True
        s.cycles.use_denoising = True
        s.cycles.transparent_max_bounces = 64  # the default 8 turns layered alpha leaves into black or hazy specks
        s.render.use_persistent_data = True  # faster animation renders, needs more memory
        prefs = bpy.context.preferences.addons["cycles"].preferences
        for kind in ("OPTIX", "CUDA", "HIP", "METAL", "ONEAPI"):
            try:
                prefs.compute_device_type = kind
                prefs.get_devices()
            except (TypeError, ValueError):
                continue
            gpus = [d for d in prefs.devices if d.type == kind]
            if gpus:
                for d in prefs.devices:
                    d.use = d.type == kind
                s.cycles.device, device = "GPU", kind
                break
    else:
        device = "GPU (EEVEE always uses it)"
        s.eevee.use_raytracing = True  # reflections and bounce light in EEVEE
        s.eevee.taa_render_samples = min(samples, 128)
    return {"blender": bpy.app.version_string, "engine": engine, "device": device}


def preview(step, folder, scale=50, samples=48, save=True, frame=None):
    """The gate render: <folder>/<step>.png plus a .blend copy to go back to."""
    s = bpy.context.scene
    os.makedirs(folder, exist_ok=True)
    keep = (s.render.resolution_percentage, s.cycles.samples, s.render.filepath, s.frame_current)
    s.render.resolution_percentage = scale
    s.cycles.samples = samples
    s.render.image_settings.file_format = "PNG"
    s.render.filepath = os.path.join(folder, f"{step}.png")
    if frame:
        s.frame_set(frame)
    bpy.ops.render.render(write_still=True)
    path = s.render.filepath
    s.render.resolution_percentage, s.cycles.samples, s.render.filepath = keep[:3]
    s.frame_set(keep[3])
    if save:
        bpy.ops.wm.save_as_mainfile(filepath=os.path.join(folder, f"{step}.blend"), copy=True)
    return path


def camera(loc, target, lens=35, fstop=None, name="Camera"):
    cam = bpy.data.cameras.new(name)
    cam.lens, cam.clip_end = lens, 5000
    c = obj(name, cam, "Camera")
    c.location = loc
    c.rotation_euler = (Vector(target) - Vector(loc)).to_track_quat("-Z", "Y").to_euler()
    if fstop:
        cam.dof.use_dof = True
        cam.dof.aperture_fstop = fstop
        cam.dof.focus_distance = (Vector(target) - Vector(loc)).length
    bpy.context.scene.camera = c
    return c


def key(target, path, frames_values, interpolation="BEZIER"):
    """Keyframes on any property: key(cam, 'location', {1: (0,-9,2), 90: (0,-7,2)})."""
    prefs = bpy.context.preferences.edit
    old = prefs.keyframe_new_interpolation_type
    prefs.keyframe_new_interpolation_type = interpolation
    for f, v in frames_values.items():
        setattr(target, path, v)
        target.keyframe_insert(path, frame=f)
    prefs.keyframe_new_interpolation_type = old


# ---------- shader helper ---------------------------------------------------


class N:
    """Small wrapper so node trees read like formulas."""

    def __init__(self, tree):
        self.t = tree

    def new(self, kind, inputs=None, **props):
        n = self.t.nodes.new(kind)
        for k, v in props.items():
            setattr(n, k, v)
        for k, v in (inputs or {}).items():
            self.put(n.inputs[k], v)
        return n

    def put(self, socket, v):
        if isinstance(v, bpy.types.NodeSocket):
            self.t.links.new(v, socket)
        else:
            if socket.type == "RGBA" and len(v) == 3:
                v = (*v, 1)
            socket.default_value = v

    def m(self, op, a, b=0.0, c=0.0, clamp=False):
        n = self.new("ShaderNodeMath", {0: a, 1: b, 2: c}, operation=op)
        n.use_clamp = clamp
        return n.outputs[0]

    def ramp(self, v, lo, hi, to_lo=0.0, to_hi=1.0):
        """Smooth 0..1 mask between lo and hi."""
        n = self.new("ShaderNodeMapRange", {0: v, 1: lo, 2: hi, 3: to_lo, 4: to_hi},
                     interpolation_type="SMOOTHSTEP")
        return n.outputs[0]

    def mix(self, fac, a, b):
        n = self.new("ShaderNodeMix", {0: fac, 6: a, 7: b}, data_type="RGBA")
        return n.outputs[2]

    def noise(self, vec, scale, detail=6, rough=0.55, distortion=0.0, w=None):
        n = self.new("ShaderNodeTexNoise", {"Vector": vec, "Scale": scale, "Detail": detail,
                                            "Roughness": rough, "Distortion": distortion})
        if w is not None:
            n.noise_dimensions = "4D"
            n.inputs["W"].default_value = w
        self.last = n
        return n.outputs[0]

    def rand(self, lo, hi, seed=0):
        """Geometry Nodes random value per point; float or vector. Picks sockets by state, not by index."""
        vec = not isinstance(lo, (int, float))
        n = self.new("FunctionNodeRandomValue", {"Seed": seed}, data_type="FLOAT_VECTOR" if vec else "FLOAT")
        a, b = [i for i in n.inputs if i.enabled and i.name in ("Min", "Max")]
        a.default_value, b.default_value = lo, hi
        return next(o for o in n.outputs if o.enabled)

    def bump(self, height, strength=0.4, distance=0.05, normal=None):
        n = self.new("ShaderNodeBump", {"Height": height, "Strength": strength, "Distance": distance})
        if normal:
            self.put(n.inputs["Normal"], normal)
        return n.outputs[0]


def material(name):
    """New material; returns (material, N helper, Principled node)."""
    old = bpy.data.materials.get(name)
    if old:
        bpy.data.materials.remove(old)
    m = bpy.data.materials.new(name)
    if m.node_tree is None or not m.node_tree.nodes:
        m.use_nodes = True
    n = N(m.node_tree)
    b = next(x for x in m.node_tree.nodes if x.type == "BSDF_PRINCIPLED")
    return m, n, b


def drive(socket, speed, base=0.0, index=-1):
    """Animate a socket with time: value = base + seconds * speed. No keyframes to extend."""
    s = bpy.context.scene
    d = socket.driver_add("default_value", index) if index >= 0 else socket.driver_add("default_value")
    d.driver.expression = f"{base}+(frame-{s.frame_start})/{s.render.fps}*{speed}"


# ---------- materials -------------------------------------------------------


def mat_surface(name, color, color2=None, rough=(0.55, 0.85), scale=3.0, bump=0.35, distance=0.02,
                metallic=0.0, wear=None, wear_color=(0.55, 0.5, 0.45), wear_width=0.02, stretch=(1, 1, 1)):
    """Noise colour + noise roughness + matching bump. stretch=(1,1,12) gives grain (wood, brushed metal).
    wear=0..1 adds edge wear from the Bevel node (Cycles only)."""
    m, n, b = material(name)
    co = n.new("ShaderNodeTexCoord").outputs["Object"]
    co = n.new("ShaderNodeMapping", {"Vector": co, "Scale": stretch}).outputs[0]
    big, fine = n.noise(co, scale), n.noise(co, scale * 7, 8, 0.65)
    c2 = color2 or tuple(x * 0.55 for x in color)
    base = n.mix(n.ramp(big, 0.35, 0.65), c2, color)
    r = n.ramp(fine, 0.3, 0.7, rough[0], rough[1])
    h = n.m("ADD", n.m("MULTIPLY", big, 0.6), n.m("MULTIPLY", fine, 0.4))
    if wear:
        bev = n.new("ShaderNodeBevel", {"Radius": wear_width}, samples=4).outputs[0]
        nor = n.new("ShaderNodeNewGeometry").outputs["Normal"]
        dot = n.new("ShaderNodeVectorMath", {0: bev, 1: nor}, operation="DOT_PRODUCT").outputs["Value"]
        edge = n.ramp(n.m("SUBTRACT", 1.0, dot), 0.01, 0.12)
        edge = n.m("MULTIPLY", edge, n.ramp(fine, 0.62 - 0.35 * wear, 0.7 - 0.25 * wear))
        base = n.mix(edge, base, wear_color)
    n.put(b.inputs["Base Color"], base)
    n.put(b.inputs["Roughness"], r)
    n.put(b.inputs["Metallic"], metallic)
    n.put(b.inputs["Normal"], n.bump(h, bump, distance))
    return m


def mat_terrain(name="Terrain", rock=(0.17, 0.15, 0.14), top=(0.07, 0.11, 0.025), cap=(0.8, 0.84, 0.9),
                slope=(0.62, 0.82), cap_height=None, wet_below=None, scale=0.25):
    """Texture splatting by logic: `top` (moss, grass, sand) on flat ground, `cap` (snow) above a height,
    darker and shinier rock below `wet_below`."""
    m, n, b = material(name)
    geo = n.new("ShaderNodeNewGeometry")
    pos = geo.outputs["Position"]
    nz = n.new("ShaderNodeSeparateXYZ", {0: geo.outputs["Normal"]}).outputs[2]
    z = n.new("ShaderNodeSeparateXYZ", {0: pos}).outputs[2]
    big, mid, fine = n.noise(pos, scale), n.noise(pos, scale * 5, 8, 0.6), n.noise(pos, scale * 24, 8, 0.7)
    wob = n.m("MULTIPLY_ADD", mid, 0.5, -0.25)  # breaks up every mask edge
    rockc = n.mix(n.ramp(mid, 0.3, 0.7), tuple(c * 0.45 for c in rock), rock)
    rockc = n.mix(n.ramp(big, 0.45, 0.7, 0, 0.5), rockc, tuple(min(1, c * 1.6) for c in rock))
    flat = n.ramp(n.m("ADD", nz, wob), slope[0], slope[1])
    topc = n.mix(n.ramp(fine, 0.35, 0.65), tuple(c * 0.5 for c in top), top)
    base = n.mix(flat, rockc, topc)
    rough = n.ramp(fine, 0.3, 0.7, 0.7, 0.95)
    if cap_height is not None:
        zz = n.m("MULTIPLY_ADD", wob, 12.0, z)
        snow = n.m("MULTIPLY", n.ramp(zz, cap_height, cap_height + 6), n.ramp(nz, 0.35, 0.6))
        base = n.mix(snow, base, cap)
    if wet_below is not None:
        wet = n.ramp(n.m("ADD", z, n.m("MULTIPLY", wob, 0.8)), wet_below, wet_below + 0.7, 1, 0)
        base = n.mix(n.m("MULTIPLY", wet, 0.6), base, (0.02, 0.02, 0.02))
        rough = n.m("SUBTRACT", rough, n.m("MULTIPLY", wet, 0.6))
    n.put(b.inputs["Base Color"], base)
    n.put(b.inputs["Roughness"], rough)
    h = n.m("ADD", n.m("MULTIPLY", mid, 0.7), n.m("MULTIPLY", fine, 0.3))
    n.put(b.inputs["Normal"], n.bump(h, 0.6, 0.25))
    return m


def mat_leaf(name, color=(0.09, 0.2, 0.03), shape="leaf", translucency=0.45, rows=18):
    """Alpha-cut card, UV 0..1, stem at u=0. shape: 'leaf', 'needles', 'fern' or None (mesh leaves)."""
    m, n, b = material(name)
    uv = n.new("ShaderNodeSeparateXYZ", {0: n.new("ShaderNodeTexCoord").outputs["UV"]})
    u, v = uv.outputs[0], uv.outputs[1]
    side = n.m("ABSOLUTE", n.m("MULTIPLY_ADD", v, 2.0, -1.0))  # 0 = midrib, 1 = edge
    rnd = n.new("ShaderNodeObjectInfo").outputs["Random"]
    tone = n.mix(rnd, tuple(c * 0.6 for c in color), tuple(min(1, c * 1.35) for c in color))
    tone = n.mix(n.ramp(side, 0.0, 0.12, 0.35, 0.0), tone, tuple(min(1, c * 2.2) for c in color))
    alpha = None
    if shape == "leaf":
        width = n.m("MULTIPLY", n.m("SINE", n.m("MULTIPLY", n.m("POWER", u, 0.75), math.pi)), 0.9)
        alpha = n.m("LESS_THAN", side, width)
    elif shape in ("needles", "fern"):
        taper = n.m("MULTIPLY", n.m("SUBTRACT", 1.0, n.m("POWER", u, 2.0)), 0.95)
        saw = n.m("FRACT", n.m("MULTIPLY", n.m("SUBTRACT", u, n.m("MULTIPLY", side, 0.22)), float(rows)))
        gap = n.m("ABSOLUTE", n.m("SUBTRACT", saw, 0.5))
        thick = 0.34 if shape == "needles" else 0.4
        blade = n.m("LESS_THAN", gap, n.m("MULTIPLY", n.m("SUBTRACT", 1.05, side), thick))
        alpha = n.m("MULTIPLY", blade, n.m("LESS_THAN", side, taper))
        alpha = n.m("MAXIMUM", alpha, n.m("LESS_THAN", side, 0.05))
    n.put(b.inputs["Base Color"], tone)
    b.inputs["Roughness"].default_value = 0.55
    out = next(x for x in m.node_tree.nodes if x.type == "OUTPUT_MATERIAL")
    trans = n.new("ShaderNodeBsdfTranslucent", {"Color": n.mix(0.5, tone, (0.35, 0.5, 0.05))})
    shader = n.new("ShaderNodeMixShader", {0: translucency, 1: b.outputs[0], 2: trans.outputs[0]}).outputs[0]
    if alpha:
        clear = n.new("ShaderNodeBsdfTransparent")
        shader = n.new("ShaderNodeMixShader", {0: alpha, 1: clear.outputs[0], 2: shader}).outputs[0]
    n.put(out.inputs["Surface"], shader)
    return m


def mat_water(name="Water", color=(0.012, 0.045, 0.05), clear=0.0, wave=0.6, wave_strength=0.25, speed=0.35,
              foam=0.0):
    """Animated normals on a flat plane. clear=1 shows the ground below, clear=0 is deep water.
    foam = width in metres of the broken white line where the water meets rocks and shore (Cycles only)."""
    m, n, b = material(name)
    pos = n.new("ShaderNodeNewGeometry").outputs["Position"]
    pos = n.new("ShaderNodeMapping", {"Vector": pos, "Scale": (1, 2.2, 1)}).outputs[0]
    a = n.noise(pos, wave, 4, 0.5, w=0.0)
    drive(n.last.inputs["W"], speed)
    c = n.noise(pos, wave * 6, 3, 0.5, w=5.0)
    drive(n.last.inputs["W"], speed * 1.7, 5.0)
    h = n.m("ADD", n.m("MULTIPLY", a, 0.8), n.m("MULTIPLY", c, 0.2))
    base, rough, trans = color, 0.04, clear
    if foam:
        ao = n.new("ShaderNodeAmbientOcclusion", {"Distance": foam * 2}, samples=8).outputs["AO"]
        near = n.m("SUBTRACT", 1.0, ao)  # 0 = open water, up to 0.5 right at a wall
        lace = n.m("MULTIPLY_ADD", n.m("SUBTRACT", n.noise(pos, 5, 6, 0.7), 0.5), 0.9, near)
        mask = n.ramp(lace, 0.2, 0.32)
        mask = n.m("MULTIPLY", mask, n.ramp(near, 0.04, 0.12))
        base = n.mix(mask, color, (0.8, 0.86, 0.88))
        rough = n.ramp(mask, 0, 1, 0.04, 0.7)
        trans = n.m("MULTIPLY", n.m("SUBTRACT", 1.0, mask), clear)
    n.put(b.inputs["Base Color"], base)
    n.put(b.inputs["Roughness"], rough)
    n.put(b.inputs["IOR"], 1.33)
    n.put(b.inputs["Transmission Weight"], trans)
    n.put(b.inputs["Normal"], n.bump(h, wave_strength, 0.25))
    return m


def add_caustics(mat, level=0.0, strength=0.35, scale=1.4, speed=0.5, depth=2.5, color=(1.0, 0.95, 0.8)):
    """Moving net of light on everything below the water level. Painted, not traced: real caustics take thousands
    of samples. Add it to the material of the ground and rocks; needs clear water (mat_water clear > 0.6)."""
    n = N(mat.node_tree)
    b = next(x for x in mat.node_tree.nodes if x.type == "BSDF_PRINCIPLED")
    geo = n.new("ShaderNodeNewGeometry").outputs
    xyz = n.new("ShaderNodeSeparateXYZ", {0: geo["Position"]}).outputs
    flat = n.new("ShaderNodeCombineXYZ", {0: xyz[0], 1: xyz[1]}).outputs[0]
    warp = n.new("ShaderNodeTexNoise", {"Vector": flat, "Scale": scale * 0.8, "Detail": 2.0}).outputs[1]
    vec = n.new("ShaderNodeVectorMath", {0: warp, "Scale": 0.7}, operation="SCALE").outputs[0]
    vec = n.new("ShaderNodeVectorMath", {0: flat, 1: vec}, operation="ADD").outputs[0]
    net = None
    for i, k in enumerate((1.0, 1.45)):
        v = n.new("ShaderNodeTexVoronoi", {"Vector": vec, "Scale": scale * k}, voronoi_dimensions="4D",
                  feature="DISTANCE_TO_EDGE")
        drive(v.inputs["W"], speed * k, i * 3.0)
        line = n.m("POWER", n.ramp(v.outputs["Distance"], 0.0, 0.14, 1.0, 0.0), 3.0)
        net = line if net is None else n.m("MULTIPLY_ADD", line, 0.5, net)
    below = n.m("SUBTRACT", level, xyz[2])
    mask = n.m("MULTIPLY", n.ramp(below, 0.0, 0.12), n.ramp(below, 0.2, depth, 1.0, 0.0))
    up = n.ramp(n.new("ShaderNodeSeparateXYZ", {0: geo["Normal"]}).outputs[2], 0.0, 0.6)
    n.put(b.inputs["Emission Color"], color)
    n.put(b.inputs["Emission Strength"], n.m("MULTIPLY", n.m("MULTIPLY", net, mask), n.m("MULTIPLY", up, strength)))
    mat.cycles.emission_sampling = "NONE"  # otherwise every ground triangle counts as a lamp and renders crawl
    return mat


def mat_flow(name="Waterfall", speed=0.9, strands=14, density=0.5):
    """Falling water on a sheet: UV v runs from 0 (bottom) to 1 (top). Stretched, turbulent noise that scrolls."""
    m, n, b = material(name)
    uv = n.new("ShaderNodeTexCoord").outputs["UV"]
    mp = n.new("ShaderNodeMapping", {"Vector": uv, "Scale": (strands, 1.6, 1)})
    drive(mp.inputs["Location"], speed, 0.0, 1)
    streak = n.noise(mp.outputs[0], 1.6, 6, 0.6, 1.2)
    fine = n.noise(mp.outputs[0], 5.0, 4, 0.6, 0.6)
    s = n.m("ADD", n.m("MULTIPLY", streak, 0.7), n.m("MULTIPLY", fine, 0.3))
    u = n.new("ShaderNodeSeparateXYZ", {0: uv}).outputs[0]
    edge = n.ramp(n.m("ABSOLUTE", n.m("MULTIPLY_ADD", u, 2.0, -1.0)), 0.55, 1.0, 0.0, 0.3)
    a = n.ramp(n.m("SUBTRACT", s, edge), 0.62 - density * 0.4, 0.7 - density * 0.25)
    n.put(b.inputs["Base Color"], n.mix(n.ramp(s, 0.4, 0.6), (0.35, 0.5, 0.55), (0.9, 0.95, 1.0)))
    n.put(b.inputs["Roughness"], 0.25)
    n.put(b.inputs["Alpha"], a)
    n.put(b.inputs["Normal"], n.bump(s, 0.5, 0.1))
    return m


def mat_glow(name, color=(1.0, 0.55, 0.2), strength=8.0):
    m, n, b = material(name)
    n.put(b.inputs["Base Color"], (0, 0, 0))
    n.put(b.inputs["Emission Color"], color)
    n.put(b.inputs["Emission Strength"], strength)
    return m


# ---------- form ------------------------------------------------------------


def terrain(name, size, res, height, mat=None, collection="Terrain"):
    """Real displaced geometry. height(x, y) -> z in metres; combine fbm() and ridge() inside it."""
    sx, sy = size
    nx, ny = res
    verts = []
    for j in range(ny + 1):
        for i in range(nx + 1):
            x, y = (i / nx - 0.5) * sx, (j / ny - 0.5) * sy
            verts.append((x, y, height(x, y)))
    w = nx + 1
    faces = [(j * w + i, j * w + i + 1, (j + 1) * w + i + 1, (j + 1) * w + i)
             for j in range(ny) for i in range(nx)]
    return mesh(name, verts, faces, collection, smooth=True, mat=mat)


def fbm(x, y, scale, octaves=6, seed=0):
    """Soft noise around 0, about -1..1."""
    return noise.fractal(Vector((x / scale + seed * 7.3, y / scale - seed * 3.1, seed)), 1.0, 2.0, octaves)


def ridge(x, y, scale, octaves=7, seed=0):
    """Sharp mountain ridges, about 0..2."""
    return noise.ridged_multi_fractal(Vector((x / scale + seed * 5.7, y / scale + seed, seed)), 1.0, 2.1,
                                      octaves, 1.0, 2.0)


def rock(name, size=1.0, seed=0, mat=None, collection="Rocks", detail=5, cuts=16):
    """A sphere chiselled by random planes: flat faces and sharp ridges, like real broken stone."""
    import bmesh
    rng = random.Random(seed)
    planes = []
    for _ in range(cuts):
        d = Vector([rng.gauss(0, 1) for _ in range(3)]).normalized()
        planes.append((d, rng.uniform(0.52, 0.88)))
    squash = Vector((rng.uniform(0.85, 1.3), rng.uniform(0.75, 1.1), rng.uniform(0.55, 0.85)))
    bm = bmesh.new()
    bmesh.ops.create_icosphere(bm, subdivisions=detail, radius=1)
    for v in bm.verts:
        p = v.co.copy()
        for d, dist in planes:
            over = p.dot(d) - dist
            if over > 0:
                p -= d * over
        p *= 1 + 0.07 * noise.fractal(p * 2.5 + Vector((seed * 9.1, 0, 0)), 1, 2, 6)
        v.co = Vector((p.x * squash.x, p.y * squash.y, p.z * squash.z)) * size
    me = bpy.data.meshes.new(name)
    bm.to_mesh(me)
    bm.free()
    me.shade_smooth()
    o = obj(name, me, collection)
    if mat:
        me.materials.append(mat)
    return o


def _card(base, direction, length, width, droop, verts, faces, uvs, rng, roll=0.0):
    """One bent leaf card made of two quads. roll (radians) turns it around its own axis."""
    d = Vector(direction).normalized()
    side = d.cross(Vector((0, 0, 1)))
    side = (side if side.length > 0.01 else Vector((1, 0, 0))).normalized() * width / 2
    side += Vector((0, 0, rng.uniform(-0.25, 0.25) * width))
    if roll:
        side.rotate(Quaternion(d, roll))
    pts = [Vector(base), Vector(base) + d * length * 0.5 - Vector((0, 0, droop * length * 0.12)),
           Vector(base) + d * length - Vector((0, 0, droop * length * 0.45))]
    i = len(verts)
    for p in pts:
        verts.extend([tuple(p - side), tuple(p + side)])
    for q, (u0, u1) in enumerate(((0, 0.5), (0.5, 1))):
        a = i + q * 2
        faces.append((a, a + 1, a + 3, a + 2))
        uvs.extend([(u0, 0), (u0, 1), (u1, 1), (u1, 0)])


def _tubes(paths, name, mat, collection, resolution=2):
    """Branch paths [[(x,y,z,radius), ...], ...] -> one mesh object."""
    cu = bpy.data.curves.new(name, "CURVE")
    cu.dimensions, cu.bevel_depth, cu.bevel_resolution = "3D", 1.0, resolution
    for path in paths:
        sp = cu.splines.new("POLY")
        sp.points.add(len(path) - 1)
        for p, (x, y, z, r) in zip(sp.points, path):
            p.co, p.radius = (x, y, z, 1), r
    tmp = obj(name + "_curve", cu, collection)
    me = bpy.data.meshes.new_from_object(tmp.evaluated_get(bpy.context.evaluated_depsgraph_get()))
    bpy.data.objects.remove(tmp)
    me.name = name
    o = obj(name, me, collection)
    me.materials.clear()
    me.materials.append(mat)
    return o


def conifer(name, height=8.0, seed=0, bark=None, needles=None, collection="Trees", lod=0):
    """lod=0: trunk plus needle cards, for near trees. lod=1: a few rough cones, for the far forest."""
    rng = random.Random(seed)
    verts, faces, uvs = [], [], []
    if lod:
        rings, seg = 6, 9
        for r in range(rings):
            z0, z1 = height * (0.1 + 0.15 * r), height * min(1.0, 0.1 + 0.15 * r + 0.3)
            rad = height * 0.19 * (1 - r / rings) ** 0.85 + 0.05
            i = len(verts)
            for s in range(seg):
                a = 2 * math.pi * s / seg + r
                q = rad * rng.uniform(0.75, 1.15)
                verts.append((math.cos(a) * q, math.sin(a) * q, z0 + rng.uniform(-0.15, 0.1)))
            verts.append((0, 0, z1))
            faces += [(i + s, i + (s + 1) % seg, i + seg) for s in range(seg)]
        return mesh(name, verts, faces, collection, mat=needles)
    trunk = _tubes([[(0, 0, -0.3, height * 0.022), (0, 0, height * 0.6, height * 0.012), (0, 0, height, 0.01)]],
                   name, bark, collection)
    z = height * 0.12
    while z < height * 0.985:
        t = z / height
        reach = height * 0.24 * (1 - t) ** 0.8 + 0.12
        for s in range(rng.randint(6, 8)):
            a = rng.uniform(0, 2 * math.pi)
            up = 0.35 * t - 0.12
            ln, z0 = reach * rng.uniform(0.75, 1.1), z + rng.uniform(-0.1, 0.1)
            for roll in (0.55, -0.55):  # a flat card disappears when seen from the side; a V never does
                _card((0, 0, z0), (math.cos(a), math.sin(a), up), ln, ln * 0.6, 0.9 * (1 - 0.6 * t),
                      verts, faces, uvs, rng, roll)
        z += height * 0.028 * (1.15 - 0.5 * t)
    leaves = mesh(name + "_needles", verts, faces, collection, uvs, mat=needles)
    return join([trunk, leaves], name)


def tree(name, height=7.0, seed=0, bark=None, leaf=None, collection="Trees", depth=4, leaf_size=0.34):
    """Fractal broadleaf tree: every branch splits into 3-4 thinner, shorter ones; leaves on the last levels."""
    rng = random.Random(seed)
    paths, verts, faces, uvs = [], [], [], []

    def grow(p, d, length, radius, level):
        path = [(*p, radius)]
        for i in range(3):
            d = (d + Vector([rng.uniform(-0.18, 0.18) for _ in range(3)]) + Vector((0, 0, 0.06))).normalized()
            p = p + d * length / 3
            path.append((*p, radius * (1 - 0.12 * (i + 1))))
            if level <= 1:
                for _ in range(6):
                    ld = (d + Vector([rng.uniform(-1, 1) for _ in range(3)])).normalized()
                    s = leaf_size * rng.uniform(0.7, 1.3)
                    _card(p, ld, s, s * 0.55, 0.4, verts, faces, uvs, rng)
        paths.append(path)
        if level == 0:
            return
        # children spread evenly around the parent (random directions grow lopsided crowns)
        count, turn = rng.choice((3, 3, 4)), rng.uniform(0, 6.28)
        ortho = d.orthogonal().normalized()
        for i in range(count):
            out = Quaternion(d, turn + 6.283 * i / count + rng.uniform(-0.35, 0.35)) @ ortho
            tilt = rng.uniform(0.55, 1.0) if i else 0.2  # the first child carries on as the leader
            nd = (d * math.cos(tilt) + out * math.sin(tilt)).normalized()
            grow(p, nd, length * rng.uniform(0.62, 0.8), radius * (0.72 if i == 0 else 0.55), level - 1)

    grow(Vector((0, 0, -0.2)), Vector((0, 0, 1)), height * 0.3, height * 0.028, depth)
    wood = _tubes(paths, name, bark, collection, 1)
    return join([wood, mesh(name + "_leaves", verts, faces, collection, uvs, mat=leaf)], name)


def tuft(name, mat, blades=26, height=0.35, spread=0.14, seed=0, collection="Plants"):
    """Grass as real blades. Cheaper to render than alpha cards."""
    rng = random.Random(seed)
    verts, faces, uvs = [], [], []
    for _ in range(blades):
        a, r = rng.uniform(0, 6.28), spread * math.sqrt(rng.random())
        base = Vector((math.cos(a) * r, math.sin(a) * r, 0))
        lean = Vector((math.cos(a), math.sin(a), 0)) * rng.uniform(0.1, 0.8) * height
        side = Vector((-math.sin(a), math.cos(a), 0)) * height * 0.011
        h, i = height * rng.uniform(0.55, 1.1), len(verts)
        mid = base + lean * 0.35 + Vector((0, 0, h * 0.6))
        verts += [tuple(base - side), tuple(base + side), tuple(mid + side * 0.7), tuple(mid - side * 0.7),
                  tuple(base + lean + Vector((0, 0, h)))]
        faces += [(i, i + 1, i + 2, i + 3), (i + 3, i + 2, i + 4)]
        uvs += [(0, 0.3), (0, 0.7), (0.6, 0.65), (0.6, 0.35), (0.6, 0.35), (0.6, 0.65), (1, 0.5)]
    return mesh(name, verts, faces, collection, uvs, mat=mat)


def fern(name, mat, fronds=9, length=0.7, seed=0, collection="Plants"):
    rng = random.Random(seed)
    verts, faces, uvs = [], [], []
    for i in range(fronds):
        a = 6.28 * i / fronds + rng.uniform(-0.3, 0.3)
        _card((0, 0, 0), (math.cos(a), math.sin(a), rng.uniform(0.5, 1.0)), length * rng.uniform(0.7, 1.1),
              length * 0.34, 0.9, verts, faces, uvs, rng)
    return mesh(name, verts, faces, collection, uvs, mat=mat)


def join(objs, name):
    """Join meshes and keep each part's material."""
    import bmesh
    mats, bm = [], bmesh.new()
    for o in objs:
        base = len(mats)
        mats += list(o.data.materials) or [None]
        start = len(bm.faces)
        me = o.data.copy()
        me.transform(o.matrix_basis)
        bm.from_mesh(me)
        bm.faces.ensure_lookup_table()
        for f in bm.faces[start:]:
            f.material_index += base
        bpy.data.meshes.remove(me)
    out = bpy.data.meshes.new(name)
    bm.to_mesh(out)
    bm.free()
    for x in mats:
        out.materials.append(x)
    c = objs[0].users_collection[0].name
    for o in objs:
        bpy.data.objects.remove(o)
    return obj(name, out, c)


def bevel(o, width=0.02, segments=2):
    """No real edge is perfectly sharp; the bevel is what catches the highlight."""
    m = o.modifiers.new("Bevel", "BEVEL")
    m.width, m.segments, m.limit_method = width, segments, "ANGLE"
    return m


def source(collection):
    """Hide a collection of scatter sources: rendered only as instances."""
    c = col(collection)
    c.hide_render = c.hide_viewport = True
    return c


def scatter(surface, collection, name, distance=1.0, density=10.0, slope=0.8, zmin=-1e6, zmax=1e6,
            size=(0.7, 1.2), seed=0, patch=None, patch_cut=0.5, sink=0.03, area=None):
    """Poisson-disk scatter with Geometry Nodes. Objects never closer than `distance`; only where the ground is
    flat enough (normal z > slope) and between zmin and zmax. patch = noise size in metres for natural clumps.
    area = (xmin, xmax, ymin, ymax) limits it to what the camera sees."""
    t = bpy.data.node_groups.new(name, "GeometryNodeTree")
    t.interface.new_socket("Geometry", in_out="OUTPUT", socket_type="NodeSocketGeometry")
    n = N(t)
    src = n.new("GeometryNodeObjectInfo", {"Object": surface}, transform_space="RELATIVE").outputs["Geometry"]
    pos = n.new("GeometryNodeInputPosition").outputs[0]
    xyz = n.new("ShaderNodeSeparateXYZ", {0: pos}).outputs
    nz = n.new("ShaderNodeSeparateXYZ", {0: n.new("GeometryNodeInputNormal").outputs[0]}).outputs[2]
    keep = n.m("GREATER_THAN", nz, slope)
    tests = [("GREATER_THAN", 2, zmin), ("LESS_THAN", 2, zmax)]
    if area:
        tests += [("GREATER_THAN", 0, area[0]), ("LESS_THAN", 0, area[1]),
                  ("GREATER_THAN", 1, area[2]), ("LESS_THAN", 1, area[3])]
    for op, axis, v in tests:
        keep = n.m("MULTIPLY", keep, n.m(op, xyz[axis], v))
    if patch:
        keep = n.m("MULTIPLY", keep, n.m("GREATER_THAN", n.noise(pos, 1 / patch, 3), patch_cut))
    pts = n.new("GeometryNodeDistributePointsOnFaces", {"Mesh": src, "Selection": keep, "Seed": seed},
                distribute_method="POISSON")
    pts.inputs["Distance Min"].default_value = distance
    pts.inputs["Density Max"].default_value = density
    info = n.new("GeometryNodeCollectionInfo", {"Collection": col(collection), "Separate Children": True,
                                               "Reset Children": True})
    turn = n.rand((-0.06, -0.06, 0), (0.06, 0.06, 6.283), seed + 1)
    grow = n.rand(size[0], size[1], seed + 2)
    inst = n.new("GeometryNodeInstanceOnPoints", {"Points": pts.outputs[0], "Instance": info.outputs[0],
                                                  "Pick Instance": True, "Rotation": turn,
                                                  "Scale": grow})
    low = n.new("GeometryNodeTranslateInstances", {0: inst.outputs[0], "Translation": (0, 0, -sink)})
    out = n.new("NodeGroupOutput")
    n.put(out.inputs[0], low.outputs[0])
    o = obj(name, bpy.data.meshes.new(name), "Scatter")
    o.modifiers.new("Scatter", "NODES").node_group = t
    return o


# ---------- light, air, particles -------------------------------------------


def sky(elevation=12, rotation=140, strength=0.35, sun=3.5, softness=1.5, color=None, dust=1.0):
    """Physical sky plus one matching sun lamp (degrees). rotation: 0 = sun over +Y (behind the scene when the
    camera looks along +Y), 90 = +X, 180 = behind the camera. color tints the lamp for a chosen mood."""
    s = bpy.context.scene
    w = s.world or bpy.data.worlds.new("World")
    s.world = w
    if w.node_tree is None:
        w.use_nodes = True
    w.node_tree.nodes.clear()
    n = N(w.node_tree)
    tex = n.new("ShaderNodeTexSky")
    tex.sky_type = "MULTIPLE_SCATTERING"
    tex.sun_disc = False
    tex.sun_elevation, tex.sun_rotation = math.radians(elevation), math.radians(rotation)
    tex.aerosol_density = dust
    bg = n.new("ShaderNodeBackground", {0: tex.outputs[0], 1: strength})
    n.put(n.new("ShaderNodeOutputWorld").inputs[0], bg.outputs[0])
    data = bpy.data.lights.new("Sun", "SUN")
    data.energy, data.angle = sun, math.radians(softness)
    warm = max(0.0, min(1.0, 1 - elevation / 35))
    data.color = color or (1, 1 - 0.42 * warm, 1 - 0.72 * warm)
    o = obj("Sun", data, "Light")
    e, r = math.radians(max(elevation, 1)), math.radians(rotation)
    to_sun = Vector((math.sin(r) * math.cos(e), math.cos(r) * math.cos(e), math.sin(e)))
    o.rotation_euler = to_sun.to_track_quat("Z", "Y").to_euler()
    return o


def lamp(name, loc, power=60, color=(1.0, 0.55, 0.22), radius=0.12, kind="POINT"):
    """The real light that belongs to every glowing object. Bloom alone lights nothing."""
    d = bpy.data.lights.new(name, kind)
    d.energy, d.color = power, color
    if kind in ("POINT", "SPOT"):
        d.shadow_soft_size = radius
    o = obj(name, d, "Light")
    o.location = loc
    return o


def fog_box(name, loc, size, density=0.01, color=(0.8, 0.88, 1.0), top_fade=0.6, patchy=0.0, anisotropy=0.4):
    """Real volume for light shafts and ground mist. Slow and noisy: keep the box small. Use haze() for distance."""
    x, y, z = (s / 2 for s in size)
    v = [(a, b, c) for a in (-x, x) for b in (-y, y) for c in (-z, z)]
    f = [(0, 1, 3, 2), (4, 6, 7, 5), (0, 4, 5, 1), (2, 3, 7, 6), (0, 2, 6, 4), (1, 5, 7, 3)]
    m, n, b = material(name)
    n.t.nodes.remove(b)
    g = n.new("ShaderNodeTexCoord").outputs["Generated"]
    h = n.new("ShaderNodeSeparateXYZ", {0: g}).outputs[2]
    d = n.m("MULTIPLY", n.ramp(h, 1 - top_fade, 1.0, 1.0, 0.0), density)
    if patchy:
        p = n.new("ShaderNodeNewGeometry").outputs["Position"]
        d = n.m("MULTIPLY", d, n.ramp(n.noise(p, 0.35, 3), 0.5 - 0.3 * (1 - patchy), 0.65))
    vol = n.new("ShaderNodeVolumePrincipled", {"Color": color, "Density": d, "Anisotropy": anisotropy})
    out = next(q for q in n.t.nodes if q.type == "OUTPUT_MATERIAL")
    n.put(out.inputs["Volume"], vol.outputs[0])
    o = mesh(name, v, f, "Atmosphere", mat=m)
    o.location = loc
    o.display_type = "WIRE"
    return o


def particles(name, loc, size, count, mat, radius=0.01, stretch=1.0, velocity=(0, 0, -6), wobble=0.0, seed=0):
    """Endless particles in a box: they wrap around, so rain, snow, spray, dust, embers and fireflies all work
    and every frame is repeatable. Rain: stretch 25, velocity (0.4,0,-9). Fireflies: velocity 0, wobble 0.5."""
    t = bpy.data.node_groups.new(name, "GeometryNodeTree")
    t.interface.new_socket("Geometry", in_out="OUTPUT", socket_type="NodeSocketGeometry")
    n = N(t)
    pts = n.new("GeometryNodePoints", {"Count": count})
    start = n.rand((0, 0, 0), size, seed)
    time = n.new("GeometryNodeInputSceneTime").outputs["Seconds"]

    def vm(op, a, b, scale=None):
        k = n.new("ShaderNodeVectorMath", {0: a}, operation=op)
        n.put(k.inputs["Scale"] if op == "SCALE" else k.inputs[1], b)
        return k.outputs[0]

    move = vm("SCALE", velocity, n.m("MULTIPLY", time, n.rand(0.75, 1.25, seed + 5)))
    p = vm("ADD", start, move)
    # wrap into the box: p - size * floor(p / size)
    q = n.new("ShaderNodeVectorMath", {0: vm("DIVIDE", p, size)}, operation="FLOOR").outputs[0]
    p = vm("SUBTRACT", p, vm("MULTIPLY", q, size))
    if wobble:
        tex = n.new("ShaderNodeTexNoise", {"Vector": start, "Scale": 3.0,
                                              "W": n.m("MULTIPLY", time, 0.35)}, noise_dimensions="4D")
        p = vm("ADD", p, vm("SCALE", vm("SUBTRACT", tex.outputs[1], (0.5, 0.5, 0.5)), wobble * 4))
    p = vm("SUBTRACT", p, tuple(s / 2 for s in size))
    setp = n.new("GeometryNodeSetPosition", {0: pts.outputs[0], "Position": p})
    ball = n.new("GeometryNodeMeshIcoSphere", {"Radius": radius, "Subdivisions": 1})
    setm = n.new("GeometryNodeSetMaterial", {0: ball.outputs[0], "Material": mat})
    d = Vector(velocity)
    rot = d.to_track_quat("Z", "Y").to_euler() if d.length else (0, 0, 0)
    inst = n.new("GeometryNodeInstanceOnPoints", {"Points": setp.outputs[0], "Instance": setm.outputs[0],
                                                  "Rotation": tuple(rot),
                                                  "Scale": vm("SCALE", (1, 1, stretch), n.rand(0.5, 1.3, seed + 9))})
    n.put(n.new("NodeGroupOutput").inputs[0], inst.outputs[0])
    o = obj(name, bpy.data.meshes.new(name), "Atmosphere")
    o.location = loc
    o.modifiers.new("Particles", "NODES").node_group = t
    return o


# ---------- finish ----------------------------------------------------------


def finish(bloom=0.35, threshold=1.0, haze=None, haze_color=(0.55, 0.65, 0.8), vignette=0.25, grain=0.03,
           look=None, exposure=0.0):
    """Compositor: distance haze -> bloom -> vignette -> grain. The view transform (tone mapping) comes after it.
    haze = (start, depth) in metres: noise-free distance fog. It reads the Mist pass of a second, cheap view layer
    without the "Atmosphere" collection, because volumes and particles make that pass useless. The sky stays clear."""
    s = bpy.context.scene
    t = bpy.data.node_groups.new("Finish", "CompositorNodeTree")
    t.interface.new_socket("Image", in_out="OUTPUT", socket_type="NodeSocketColor")
    n = N(t)
    if haze:
        hz = s.view_layers.get("Haze") or s.view_layers.new("Haze")
        hz.use_pass_combined, hz.use_pass_mist, hz.use_pass_environment, hz.samples = False, True, True, 16
        white = bpy.data.worlds.get("HazeWorld") or bpy.data.worlds.new("HazeWorld")
        if white.node_tree is None or not white.node_tree.nodes:
            white.use_nodes = True
        wb = next(x for x in white.node_tree.nodes if x.type == "BACKGROUND")
        wb.inputs[0].default_value, wb.inputs[1].default_value = (1, 1, 1, 1), 1.0
        hz.world_override = white  # white world: the Environment pass is now exactly the sky share of a pixel
        air = hz.layer_collection.children.get("Atmosphere")
        if air:
            air.exclude = True
        for w in (s.world, white):
            w.mist_settings.start, w.mist_settings.depth = haze
            w.mist_settings.falloff = "LINEAR"
    rl = n.new("CompositorNodeRLayers", layer=s.view_layers[0].name)
    img = rl.outputs["Image"]
    if haze:
        hl = n.new("CompositorNodeRLayers", layer="Haze")
        solid = n.m("SUBTRACT", 1.0, hl.outputs["Environment"], clamp=True)
        # take the sky share out of the mist value, or leaves and needles against the sky get pale outlines
        far = n.m("SUBTRACT", hl.outputs["Mist"], n.m("SUBTRACT", 1.0, solid))
        far = n.m("DIVIDE", far, n.m("MAXIMUM", solid, 0.001), clamp=True)
        mist = n.m("SUBTRACT", 1.0, n.m("EXPONENT", n.m("MULTIPLY", far, -2.2)))
        mist = n.m("MULTIPLY", mist, solid)
        img = n.mix(mist, img, haze_color)
    if bloom:
        g = n.new("CompositorNodeGlare", {"Image": img, "Type": "Bloom", "Quality": "High", "Threshold": threshold,
                                          "Strength": bloom, "Size": 0.6})
        img = g.outputs[0]
    if vignette:
        e = n.new("CompositorNodeEllipseMask", {"Size": (0.95, 0.95)})
        r = s.render.resolution_y * s.render.resolution_percentage / 100 * 0.22
        soft = n.new("CompositorNodeBlur", {"Image": e.outputs[0], "Size": (r, r)}).outputs[0]
        dark = n.ramp(soft, 0.0, 1.0, 1 - vignette, 1.0)
        img = _mul(n, img, dark)
    if grain:
        uv = n.new("CompositorNodeImageCoordinates", {"Image": rl.outputs["Image"]}).outputs["Pixel"]
        w = n.new("ShaderNodeTexWhiteNoise", {"Vector": uv}, noise_dimensions="4D")
        drive(w.inputs["W"], s.render.fps)
        img = _mul(n, img, n.ramp(w.outputs[0], 0, 1, 1 - grain, 1 + grain))
    n.put(n.new("NodeGroupOutput").inputs[0], img)
    s.compositing_node_group = t
    s.render.use_compositing = True
    s.view_settings.exposure = exposure
    if look:
        s.view_settings.look = look
    return t


def _mul(n, img, value):
    k = n.new("ShaderNodeMix", {0: 1.0, 6: img}, data_type="RGBA", blend_type="MULTIPLY")
    k.clamp_result = False
    n.put(k.inputs[7], value)
    return k.outputs[2]


def export_glb(path, collections=None):
    """For Three.js. Instances are realised; procedural shaders do not survive, so bake them first."""
    bpy.ops.object.select_all(action="DESELECT")
    for o in bpy.context.scene.objects:
        if not collections or any(c.name in collections for c in o.users_collection):
            o.select_set(True)
    bpy.ops.export_scene.gltf(filepath=path, export_format="GLB", use_selection=True, export_apply=True,
                              export_yup=True)
    return os.path.getsize(path)
