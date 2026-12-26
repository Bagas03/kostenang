"""3D kos room (Blender / Cycles). Builds one furnished room that is reused for the
diorama on the phone and for the room photos inside the app screens."""
import bpy, bmesh, math, random, os
from mathutils import Vector, noise

D = bpy.data
HERE = os.path.dirname(os.path.abspath(__file__))
TEX = os.path.join(HERE, 'tex')
_m = {}


def srgb(h):
    h = h.lstrip('#')
    c = [int(h[i:i + 2], 16) / 255 for i in (0, 2, 4)]
    return tuple((x / 12.92 if x <= .04045 else ((x + .055) / 1.055) ** 2.4) for x in c) + (1.0,)


def reset():
    bpy.ops.wm.read_factory_settings(use_empty=True)
    _m.clear()
    sc = bpy.context.scene
    sc.render.engine = 'CYCLES'
    sc.cycles.device = 'CPU'
    sc.cycles.use_denoising = True
    sc.cycles.denoiser = 'OPENIMAGEDENOISE'
    sc.cycles.max_bounces = 7
    sc.cycles.diffuse_bounces = 4
    sc.cycles.glossy_bounces = 3
    sc.cycles.transmission_bounces = 6
    sc.cycles.transparent_max_bounces = 8
    sc.cycles.caustics_reflective = False
    sc.cycles.caustics_refractive = False
    sc.cycles.sample_clamp_indirect = 6
    sc.view_settings.view_transform = 'Khronos PBR Neutral'
    sc.render.resolution_percentage = 100
    sc.render.threads_mode = 'AUTO'
    w = D.worlds.new('W')
    sc.world = w
    w.use_nodes = True
    return sc


# ---------------------------------------------------------------- materials
def _bsdf(m):
    nt = m.node_tree
    for n in nt.nodes:
        if n.type == 'BSDF_PRINCIPLED':
            return nt, n
    out = next((n for n in nt.nodes if n.type == 'OUTPUT_MATERIAL'), None) or nt.nodes.new('ShaderNodeOutputMaterial')
    b = nt.nodes.new('ShaderNodeBsdfPrincipled')
    nt.links.new(b.outputs[0], out.inputs[0])
    return nt, b


def M(name, color='#ffffff', rough=.55, metal=0, sheen=0, coat=0, trans=0, emis=None, power=1, alpha=1, bump=None, sss=0):
    if name in _m:
        return _m[name]
    m = D.materials.new(name)
    m.use_nodes = True
    nt, b = _bsdf(m)
    I = b.inputs
    I['Base Color'].default_value = srgb(color)
    I['Roughness'].default_value = rough
    I['Metallic'].default_value = metal
    I['Sheen Weight'].default_value = sheen
    I['Coat Weight'].default_value = coat
    I['Transmission Weight'].default_value = trans
    I['Subsurface Weight'].default_value = sss
    I['Alpha'].default_value = alpha
    if emis:
        I['Emission Color'].default_value = srgb(emis)
        I['Emission Strength'].default_value = power
    if bump:
        scale, strength = bump
        t = nt.nodes.new('ShaderNodeTexNoise')
        t.inputs['Scale'].default_value = scale
        t.inputs['Detail'].default_value = 4
        bp = nt.nodes.new('ShaderNodeBump')
        bp.inputs['Strength'].default_value = strength
        bp.inputs['Distance'].default_value = .01
        nt.links.new(t.outputs[0], bp.inputs['Height'])
        nt.links.new(bp.outputs[0], I['Normal'])
    _m[name] = m
    return m


def wood(name, dark, light, rough=.45, scale=1.0, island=0.0, axis='x'):
    """Procedural wood: stretched noise between two browns, optional per-plank variation."""
    if name in _m:
        return _m[name]
    m = D.materials.new(name)
    m.use_nodes = True
    nt, b = _bsdf(m)
    N, Lk = nt.nodes, nt.links
    tc = N.new('ShaderNodeTexCoord')
    mp = N.new('ShaderNodeMapping')
    mp.inputs['Scale'].default_value = {'x': (1.2 * scale, 14 * scale, 14 * scale), 'y': (14 * scale, 1.2 * scale, 14 * scale),
                                        'z': (14 * scale, 14 * scale, 1.2 * scale)}[axis]
    nz = N.new('ShaderNodeTexNoise')
    nz.inputs['Scale'].default_value = 2.2
    nz.inputs['Detail'].default_value = 7
    nz.inputs['Roughness'].default_value = .62
    nz.inputs['Distortion'].default_value = .6
    rp = N.new('ShaderNodeValToRGB')
    rp.color_ramp.elements[0].position = .3
    rp.color_ramp.elements[1].position = .72
    rp.color_ramp.elements[0].color = srgb(dark)
    rp.color_ramp.elements[1].color = srgb(light)
    Lk.new(tc.outputs['Object'], mp.inputs['Vector'])
    Lk.new(mp.outputs[0], nz.inputs['Vector'])
    Lk.new(nz.outputs[0], rp.inputs[0])
    if island:
        g = N.new('ShaderNodeNewGeometry')
        hv = N.new('ShaderNodeHueSaturation')
        mr = N.new('ShaderNodeMapRange')
        mr.inputs['To Min'].default_value = 1 - island
        mr.inputs['To Max'].default_value = 1 + island
        Lk.new(g.outputs['Random Per Island'], mr.inputs['Value'])
        Lk.new(mr.outputs[0], hv.inputs['Value'])
        Lk.new(rp.outputs[0], hv.inputs['Color'])
        Lk.new(hv.outputs[0], b.inputs['Base Color'])
    else:
        Lk.new(rp.outputs[0], b.inputs['Base Color'])
    b.inputs['Roughness'].default_value = rough
    _m[name] = m
    return m


def image_mat(name, path, rough=.6, emis=0.0, coat=0, uvscale=None):
    if name in _m:
        return _m[name]
    m = D.materials.new(name)
    m.use_nodes = True
    nt, b = _bsdf(m)
    im = nt.nodes.new('ShaderNodeTexImage')
    im.image = D.images.load(path)
    im.interpolation = 'Cubic'
    if uvscale:
        tc = nt.nodes.new('ShaderNodeTexCoord')
        mp = nt.nodes.new('ShaderNodeMapping')
        mp.inputs['Scale'].default_value = (*uvscale, 1)
        nt.links.new(tc.outputs['UV'], mp.inputs['Vector'])
        nt.links.new(mp.outputs[0], im.inputs['Vector'])
    if emis:
        b.inputs['Base Color'].default_value = (0, 0, 0, 1)
        nt.links.new(im.outputs[0], b.inputs['Emission Color'])
        b.inputs['Emission Strength'].default_value = emis
    else:
        nt.links.new(im.outputs[0], b.inputs['Base Color'])
    b.inputs['Roughness'].default_value = rough
    b.inputs['Coat Weight'].default_value = coat
    _m[name] = m
    return m


# ---------------------------------------------------------------- geometry
def link(o):
    bpy.context.scene.collection.objects.link(o)
    return o


def from_bm(bm, name, mat, smooth=True, wn=False):
    me = D.meshes.new(name)
    bm.normal_update()
    bm.to_mesh(me)
    bm.free()
    for p in me.polygons:
        p.use_smooth = smooth
    me.materials.append(mat)
    o = link(D.objects.new(name, me))
    if wn:
        w = o.modifiers.new('wn', 'WEIGHTED_NORMAL')
        w.weight = 100
        w.keep_sharp = True
    return o


def bx(name, a, b, mat, bevel=.008, seg=3, rot=(0, 0, 0), pivot=None):
    """Box from corner a to corner b with rounded edges."""
    a, b = Vector(a), Vector(b)
    size, c = b - a, (a + b) / 2
    bm = bmesh.new()
    bmesh.ops.create_cube(bm, size=1)
    bmesh.ops.scale(bm, vec=size, verts=bm.verts)
    if bevel:
        bmesh.ops.bevel(bm, geom=bm.edges[:] + bm.verts[:], offset=min(bevel, min(size) * .49), segments=seg, profile=.5, affect='EDGES', clamp_overlap=True)
    o = from_bm(bm, name, mat, True, True)
    if pivot is not None:
        pv = Vector(pivot)
        for v in o.data.vertices:
            v.co += c - pv
        o.location = pv
    else:
        o.location = c
    o.rotation_euler = rot
    return o


def cyl(name, r1, r2, h, loc, mat, seg=48, bevel=.004, rot=(0, 0, 0)):
    """Cylinder / cone standing on loc (bottom centre)."""
    bm = bmesh.new()
    bmesh.ops.create_cone(bm, cap_ends=True, segments=seg, radius1=r1, radius2=r2, depth=h)
    bmesh.ops.translate(bm, vec=(0, 0, h / 2), verts=bm.verts)
    if bevel:
        es = [e for e in bm.edges if abs(e.verts[0].co.z - e.verts[1].co.z) < 1e-6]
        bmesh.ops.bevel(bm, geom=es, offset=min(bevel, h * .4, max(r1, r2) * .4), segments=2, profile=.5, affect='EDGES', clamp_overlap=True)
    o = from_bm(bm, name, mat, True, True)
    o.location = loc
    o.rotation_euler = rot
    return o


def lathe(name, prof, mat, loc=(0, 0, 0), seg=72, rot=(0, 0, 0)):
    bm = bmesh.new()
    rings = []
    for r, z in prof:
        if r < 1e-5:
            rings.append([bm.verts.new((0, 0, z))])
        else:
            rings.append([bm.verts.new((r * math.cos(2 * math.pi * i / seg), r * math.sin(2 * math.pi * i / seg), z)) for i in range(seg)])
    for A, B in zip(rings, rings[1:]):
        for i in range(seg):
            j = (i + 1) % seg
            if len(A) == 1 and len(B) == 1:
                continue
            if len(A) == 1:
                bm.faces.new((A[0], B[j], B[i]))
            elif len(B) == 1:
                bm.faces.new((A[i], A[j], B[0]))
            else:
                bm.faces.new((A[i], A[j], B[j], B[i]))
    bmesh.ops.recalc_face_normals(bm, faces=bm.faces)
    o = from_bm(bm, name, mat)
    o.location = loc
    o.rotation_euler = rot
    return o


def tube(name, pts, r, mat, cyclic=False, smooth=True, loc=(0, 0, 0), rot=(0, 0, 0), res=6):
    cu = D.curves.new(name, 'CURVE')
    cu.dimensions = '3D'
    cu.bevel_depth = r
    cu.bevel_resolution = 4
    cu.use_fill_caps = True
    if smooth:
        sp = cu.splines.new('NURBS')
        sp.points.add(len(pts) - 1)
        sp.order_u = 4
        sp.use_endpoint_u = not cyclic
        sp.resolution_u = res
    else:
        sp = cu.splines.new('POLY')
        sp.points.add(len(pts) - 1)
    for p, q in zip(sp.points, pts):
        p.co = (*q, 1)
    sp.use_cyclic_u = cyclic
    cu.materials.append(mat)
    o = link(D.objects.new(name, cu))
    o.location = loc
    o.rotation_euler = rot
    return o


def grid_fn(name, nu, nv, fn, mat, uv=True, solid=0, sub=0):
    """Surface from fn(u, v) -> (x, y, z), u and v in 0..1."""
    bm = bmesh.new()
    V = [[bm.verts.new(fn(i / nu, j / nv)) for j in range(nv + 1)] for i in range(nu + 1)]
    lay = bm.loops.layers.uv.new('UVMap')
    for i in range(nu):
        for j in range(nv):
            fa = bm.faces.new((V[i][j], V[i + 1][j], V[i + 1][j + 1], V[i][j + 1]))
            for lp, (a, b) in zip(fa.loops, ((i, j), (i + 1, j), (i + 1, j + 1), (i, j + 1))):
                lp[lay].uv = (a / nu, b / nv)
    o = from_bm(bm, name, mat)
    if solid:
        s = o.modifiers.new('s', 'SOLIDIFY')
        s.thickness = solid
        s.offset = 0
    if sub:
        s = o.modifiers.new('sub', 'SUBSURF')
        s.levels = s.render_levels = sub
    return o


def quad(name, corners, mat):
    """Flat quad with a full 0..1 UV map (corners: bl, br, tr, tl)."""
    bm = bmesh.new()
    vs = [bm.verts.new(c) for c in corners]
    fa = bm.faces.new(vs)
    lay = bm.loops.layers.uv.new('UVMap')
    for lp, uv in zip(fa.loops, ((0, 0), (1, 0), (1, 1), (0, 1))):
        lp[lay].uv = uv
    return from_bm(bm, name, mat, False)


# ---------------------------------------------------------------- soft things
def drape(name, x0, x1, y0, y1, z, n, mat, colliders, frames=70, thick=.016, stiff=12, seed=3, pin=None, grow=.03, lift=None):
    """Cloth that falls on the colliders, then gets thickness."""
    sc = bpy.context.scene
    rnd = random.Random(seed)
    nx, ny = n
    o = grid_fn(name, nx, ny, lambda u, v: (x0 + (x1 - x0) * u, y0 + (y1 - y0) * v, z + (lift(u, v) if lift else 0) + rnd.uniform(-.003, .003)), mat)
    if pin:
        vg = o.vertex_groups.new(name='pin')
        vg.add([i * (ny + 1) + j for i in range(nx + 1) for j in range(ny + 1) if pin(i / nx, j / ny)], 1.0, 'REPLACE')
    cols = []
    for c in colliders:
        md = c.modifiers.new('col', 'COLLISION')
        c.collision.thickness_outer = .006
        c.collision.cloth_friction = 18
        cols.append((c, md))
    cm = o.modifiers.new('cloth', 'CLOTH')
    s = cm.settings
    s.quality = 7
    s.mass = .35
    s.tension_stiffness = s.compression_stiffness = stiff
    s.shear_stiffness = 5
    s.bending_stiffness = .9
    s.air_damping = 2.5
    s.shrink_min = -grow
    if pin:
        s.vertex_group_mass = 'pin'
    cm.collision_settings.collision_quality = 3
    cm.collision_settings.distance_min = .006
    cm.point_cache.frame_start = 1
    cm.point_cache.frame_end = frames
    sc.frame_start, sc.frame_end = 1, frames
    for fr in range(1, frames + 1):
        sc.frame_set(fr)
    dg = bpy.context.evaluated_depsgraph_get()
    me = D.meshes.new_from_object(o.evaluated_get(dg))
    o.modifiers.clear()
    o.data = me
    for p in me.polygons:
        p.use_smooth = True
    for c, md in cols:
        c.modifiers.remove(md)
    s = o.modifiers.new('s', 'SOLIDIFY')
    s.thickness = thick
    s.offset = 1
    sb = o.modifiers.new('sub', 'SUBSURF')
    sb.levels = sb.render_levels = 2
    sc.frame_set(1)
    return o


def pillow(name, w, d, t, loc, mat, rot=(0, 0, 0), seed=1):
    def side(sg):
        def fn(u, v):
            a, b = 2 * u - 1, 2 * v - 1
            prof = max(0, (1 - abs(a) ** 3.2) * (1 - abs(b) ** 3.2)) ** .55
            pinch = 1 - .06 * (1 - abs(a) ** 2) * abs(b) ** 6 - .0
            pinch2 = 1 - .06 * (1 - abs(b) ** 2) * abs(a) ** 6
            wr = noise.noise(Vector((a * 2.2 + seed, b * 2.2, sg * 3))) * .10 + noise.noise(Vector((a * 6 + seed, b * 6, sg))) * .03
            return (a * w / 2 * pinch2, b * d / 2 * pinch, sg * t / 2 * prof * (1 + wr))
        return fn
    A = grid_fn(name + 'a', 44, 32, side(1), mat)
    B = grid_fn(name + 'b', 44, 32, side(-1), mat)
    for o in (A, B):
        o.location = loc
        o.rotation_euler = rot
        s = o.modifiers.new('sub', 'SUBSURF')
        s.levels = s.render_levels = 1
    return A, B


def curtain(name, x0, x1, z0, z1, y, mat, waves=7, amp=.03, seed=0):
    def fn(u, v):
        x = x0 + (x1 - x0) * u
        flare = .55 + .45 * (1 - v)
        ph = noise.noise(Vector((u * 3 + seed, v * .8, 0))) * 1.2
        return (x + .012 * math.sin(u * 40 + seed) * (1 - v), y + amp * flare * math.sin(u * waves * 2 * math.pi + ph), z0 + (z1 - z0) * v)
    return grid_fn(name, 120, 22, fn, mat, solid=.004)


# ---------------------------------------------------------------- furniture
def snake_plant(loc, s=1.0, pot='#F3EFE7', n=11, seed=4):
    rnd = random.Random(seed)
    pm = M('pot' + pot, pot, .5, coat=.2)
    lathe('pot', [(0, 0), (.085 * s, 0), (.092 * s, .01 * s), (.118 * s, .19 * s), (.122 * s, .2 * s), (.112 * s, .2 * s), (.108 * s, .17 * s), (0, .17 * s)], pm, loc)
    leaf = _m.get('leaf')
    if not leaf:
        leaf = D.materials.new('leaf')
        leaf.use_nodes = True
        nt, b = _bsdf(leaf)
        tc = nt.nodes.new('ShaderNodeTexCoord')
        wv = nt.nodes.new('ShaderNodeTexWave')
        wv.bands_direction = 'Y'
        wv.inputs['Scale'].default_value = 5.5
        wv.inputs['Distortion'].default_value = 7
        wv.inputs['Detail'].default_value = 3
        rp = nt.nodes.new('ShaderNodeValToRGB')
        rp.color_ramp.elements[0].color = srgb('#1F5B3F')
        rp.color_ramp.elements[1].color = srgb('#6FA36B')
        nt.links.new(tc.outputs['UV'], wv.inputs['Vector'])
        nt.links.new(wv.outputs[0], rp.inputs[0])
        nt.links.new(rp.outputs[0], b.inputs['Base Color'])
        b.inputs['Roughness'].default_value = .42
        _m['leaf'] = leaf
    for i in range(n):
        a = i * 2.4 + rnd.uniform(-.3, .3)
        r = (.02 + .055 * (i / n)) * s
        h = rnd.uniform(.34, .62) * s * (1.1 - .3 * i / n)
        lean = rnd.uniform(.08, .28) * (.4 + i / n)
        tw = rnd.uniform(-.8, .8)
        wd = rnd.uniform(.026, .036) * s

        def fn(u, v, a=a, r=r, h=h, lean=lean, tw=tw, wd=wd):
            k = v
            half = wd * (0.75 + .45 * math.sin(min(1, k * 1.25) * math.pi / 2)) * (1 - max(0, (k - .62) / .38) ** 2.1)
            c = (2 * u - 1) * max(half, .0004)
            th = a + math.pi / 2 + tw * k
            out = r + lean * h * k * k
            cup = -.25 * abs(2 * u - 1) ** 2 * half
            return (math.cos(a) * (out + cup) + math.cos(th) * c, math.sin(a) * (out + cup) + math.sin(th) * c, .16 * s + h * k)
        o = grid_fn('leaf', 6, 26, fn, leaf, solid=.004 * s, sub=1)
        o.location = loc
    cyl('soil', .106 * s, .106 * s, .004, (loc[0], loc[1], loc[2] + .168 * s), M('soil', '#4A3527', .95), bevel=0)


def fan(loc, rz=0, col='#F7F8F7', accent='#0E8A7E'):
    """Standing fan, a very typical kos item."""
    W, A, G = M('fanw' + col, col, .35, coat=.2), M('fana' + accent, accent, .35, coat=.2), M('chrome', '#D5DADD', .25, metal=1)
    x, y, z = loc
    root = link(D.objects.new('fan', None))
    parts = [
        lathe('fb', [(0, 0), (.17, 0), (.175, .012), (.16, .028), (.05, .045), (.03, .07), (0, .07)], W),
        cyl('fp', .013, .013, .75, (0, 0, .05), G, 24),
        cyl('fp2', .02, .02, .34, (0, 0, .05), W, 24),
        bx('fbox', (-.035, -.03, .6), (.035, .03, .7), W, .012),
        cyl('fk', .012, .012, .012, (0, -.036, .665), A, 24, rot=(math.pi / 2, 0, 0)),
    ]
    head = link(D.objects.new('fanhead', None))
    head.location = (0, 0, .92)
    head.rotation_euler = (math.radians(-6), 0, 0)
    motor = lathe('fm', [(0, 0), (.045, 0), (.06, .02), (.062, .09), (.045, .12), (0, .13)], W, rot=(-math.pi / 2, 0, 0))
    hub = lathe('fh', [(0, 0), (.03, 0), (.034, .01), (.03, .03), (0, .036)], A, (0, -.03, 0), rot=(math.pi / 2, 0, 0))
    hp = [motor, hub]
    R = .2
    for yy, rr in ((0.0, R), (-.045, R + .004), (-.09, R * .82), (-.045, R + .004)):
        hp.append(tube('fr', [(rr * math.cos(t * math.pi / 12), yy, rr * math.sin(t * math.pi / 12)) for t in range(24)], .0035, G, True))
    for i in range(30):
        t = i * 2 * math.pi / 30
        c, s = math.cos(t), math.sin(t)
        hp.append(tube('fw', [(.035 * c, -.1, .035 * s), (.12 * c, -.1, .12 * s), (.18 * c, -.085, .18 * s), (R * c, -.045, R * s), (.19 * c, -.01, .19 * s), (.1 * c, .01, .1 * s), (.05 * c, .012, .05 * s)], .0014, G, res=4))
    hp.append(lathe('fc', [(0, 0), (.036, 0), (.038, .006), (0, .012)], A, (0, -.096, 0), rot=(math.pi / 2, 0, 0)))
    for k in range(5):
        t0 = k * 2 * math.pi / 5

        def fn(u, v, t0=t0):
            r = .03 + .145 * v
            sw = (.32 + .5 * v) * (u - .5)
            t = t0 + sw + .35 * v
            return (r * math.cos(t), -.04 + .03 * (u - .5), r * math.sin(t))
        hp.append(grid_fn('fv', 8, 10, fn, M('blade' + accent, accent, .3, alpha=.92), solid=.002, sub=1))
    for o in hp:
        o.parent = head
    for o in parts + [head]:
        o.parent = root
    root.location = loc
    root.rotation_euler = (0, 0, rz)
    return root


def suitcase(loc, rz=0, col='#F5A623', s=1.0):
    B, K, G = M('suit' + col, col, .38, coat=.35), M('black', '#23282E', .5), M('chrome', '#D5DADD', .25, metal=1)
    root = link(D.objects.new('suit', None))
    ps = [bx('sb', (-.2, -.12, .05), (.2, .12, .63), B, .045, 5)]
    for i in range(7):
        xx = -.145 + i * .0483
        ps.append(bx('sr', (xx - .009, -.128, .1), (xx + .009, .128, .585), B, .006, 2))
    ps.append(bx('sz', (-.203, -.006, .055), (.203, .006, .625), K, .004, 2))
    for xx in (-.15, .15):
        for yy in (-.075, .075):
            ps.append(cyl('sw', .024, .024, .022, (xx - .011, yy, .024), K, 24, rot=(0, math.pi / 2, 0)))
            ps.append(bx('swh', (xx - .02, yy - .016, .03), (xx + .02, yy + .016, .056), K, .005, 2))
    for xx in (-.085, .085):
        ps.append(cyl('sh', .007, .007, .3, (xx, .07, .62), G, 16))
    ps.append(bx('sg', (-.105, .052, .91), (.105, .088, .945), K, .012, 3))
    ps.append(tube('sgg', [(-.06, 0, .632), (-.055, 0, .665), (.055, 0, .665), (.06, 0, .632)], .008, K))
    ps.append(bx('tag', (.06, -.135, .4), (.115, -.13, .49), M('white', '#FFFFFF', .5), .002, 2, rot=(0, math.radians(8), 0)))
    for o in ps:
        o.parent = root
    root.location = loc
    root.rotation_euler = (0, 0, rz)
    root.scale = (s, s, s)
    return root


def chair(loc, rz=0, wd=None, seat='#F2EEE6'):
    wd = wd or wood('wchair', '#9A6B42', '#C99A68', .4, 2, axis='z')
    st = M('seat' + seat, seat, .9, sheen=.4, bump=(180, .25))
    root = link(D.objects.new('chair', None))
    ps = [bx('cs', (-.21, -.2, .43), (.21, .2, .455), wd, .012, 3), bx('cc', (-.195, -.185, .452), (.195, .185, .49), st, .02, 4)]
    for xx, yy, h in ((-.185, -.175, .435), (.185, -.175, .435), (-.185, .185, .86), (.185, .185, .86)):
        ps.append(cyl('cl', .013, .018, h, (xx, yy, 0), wd, 24))
    for zz in (.62, .72, .82):
        ps.append(grid_fn('cb', 16, 2, lambda u, v, zz=zz: (-.185 + .37 * u, .185 + .03 * math.sin(u * math.pi), zz - .022 + .044 * v), wd, solid=.014))
    for yy in (-.175, .185):
        ps.append(cyl('cr', .009, .009, .37, (-.185, yy, .22), wd, 16, rot=(0, math.pi / 2, 0)))
    for o in ps:
        o.parent = root
    root.location = loc
    root.rotation_euler = (0, 0, rz)
    return root


def laptop(loc, rz=0, tex=None):
    G, K = M('alu', '#C9CED3', .32, metal=.9), M('key', '#2A2F36', .6)
    root = link(D.objects.new('lap', None))
    ps = [bx('lb', (-.165, -.115, 0), (.165, .115, .014), G, .006, 3), bx('lk', (-.145, -.02, .0135), (.145, .09, .0148), K, .002, 1),
          bx('lt', (-.05, -.1, .0135), (.05, -.032, .0146), M('pad', '#B4BAC0', .3, metal=.8), .002, 1)]
    lid = link(D.objects.new('lid', None))
    lid.location = (0, .112, .012)
    lid.rotation_euler = (math.radians(-18), 0, 0)
    a = bx('ls', (-.165, -.004, 0), (.165, .004, .222), G, .004, 3)
    b = quad('lsc', ((-.156, -.0046, .012), (.156, -.0046, .012), (.156, -.0046, .214), (-.156, -.0046, .214)),
             image_mat('lapscreen', tex, .2, 1.1) if tex else M('lapscreen', '#0E8A7E', .2, emis='#0E8A7E', power=.8))
    a.parent = b.parent = lid
    for o in ps + [lid]:
        o.parent = root
    root.location = loc
    root.rotation_euler = (0, 0, rz)
    return root


def desk_lamp(loc, rz=0, col='#F5A623', glow=6):
    A, W = M('lamp' + col, col, .35, coat=.3), M('bulb', '#FFF2D8', .5, emis='#FFD9A0', power=glow)
    root = link(D.objects.new('lamp', None))
    ps = [cyl('lb', .065, .06, .016, (0, 0, 0), A), tube('la', [(0, 0, .01), (0, 0, .16), (.015, 0, .3), (.09, 0, .39), (.17, 0, .37)], .006, A)]
    sh = lathe('lsh', [(.018, .075), (.03, .07), (.075, 0), (.072, 0), (.027, .064), (.016, .068)], A, (.18, 0, .3), rot=(0, math.radians(-14), 0))
    bl = lathe('lbl', [(0, 0), (.02, .008), (.026, .028), (.016, .05), (0, .055)], W, (.182, 0, .305), rot=(0, math.radians(-14), 0))
    for o in ps + [sh, bl]:
        o.parent = root
    root.location = loc
    root.rotation_euler = (0, 0, rz)
    return root


def books(loc, cols, rz=0, lying=False, seed=1):
    rnd = random.Random(seed)
    pg = M('page', '#F6F1E6', .9)
    root = link(D.objects.new('books', None))
    t = 0
    for i, c in enumerate(cols):
        th, h, dp = rnd.uniform(.018, .034), rnd.uniform(.19, .235), rnd.uniform(.13, .155)
        cv = M('book' + c, c, .6)
        if lying:
            a = rnd.uniform(-.12, .12)
            ps = [bx('bk', (-h / 2, -dp / 2, t), (h / 2, dp / 2, t + th), cv, .002, 2, (0, 0, a)), bx('bp', (-h / 2 + .004, -dp / 2 - .001, t + .003), (h / 2 + .001, dp / 2 - .004, t + th - .003), pg, 0, 1, (0, 0, a))]
        else:
            ps = [bx('bk', (t, -dp / 2, 0), (t + th, dp / 2, h), cv, .002, 2), bx('bp', (t + .003, -dp / 2 + .004, .003), (t + th - .003, dp / 2 - .002, h + .001), pg, 0, 1)]
        for o in ps:
            o.parent = root
        t += th + .001
    root.location = loc
    root.rotation_euler = (0, 0, rz)
    return root


def mug(loc, col='#0E8A7E', s=1):
    m = M('mug' + col, col, .3, coat=.4)
    lathe('mug', [(0, .004), (.034 * s, .004), (.038 * s, .01), (.04 * s, .085 * s), (.037 * s, .085 * s), (.034 * s, .012), (0, .012)], m, loc)
    tube('mugh', [(.038 * s, 0, .068 * s), (.066 * s, 0, .066 * s), (.066 * s, 0, .026 * s), (.036 * s, 0, .022 * s)], .005 * s, m, loc=loc, rot=(0, 0, -.6))


def galon(loc):
    """Refill water jug on a small white dispenser."""
    W, B = M('disp', '#F8FAFA', .35, coat=.25), M('jug', '#5FB3DC', .12, trans=.75, coat=.2)
    x, y, z = loc
    bx('dsp', (x - .13, y - .13, 0), (x + .13, y + .13, .42), W, .025, 4)
    bx('dspf', (x - .09, y - .137, .16), (x + .09, y - .125, .36), M('dspf', '#DCE3E5', .4), .012, 3)
    for k, c in ((-.035, '#E5484D'), (.035, '#2F80C9')):
        bx('tap', (x + k - .013, y - .165, .29), (x + k + .013, y - .13, .315), M('tap' + c, c, .35, coat=.3), .005, 2)
    lathe('jug', [(0, .43), (.03, .43), (.034, .47), (.1, .52), (.118, .55), (.118, .6), (.112, .612), (.118, .625), (.118, .68), (.112, .692), (.118, .705), (.118, .77), (.105, .79), (0, .79)], B, (x, y, 0))


def frame(name, w, h, tex, loc, wall='x', col='#F7F4EE', tilt=0):
    """Picture frame on the left wall (wall='x') or the back wall (wall='y')."""
    fm = M('frame' + col, col, .5) if col.startswith('#') else wood('framew', '#7A5233', '#A8794E', .45, 3)
    x, y, z = loc
    t = .018
    if wall == 'x':
        bx(name, (x, y - w / 2, z - h / 2), (x + t, y + w / 2, z + h / 2), fm, .004, 2)
        q = quad(name + 'q', ((x + t + .001, y + w / 2 - .018, z - h / 2 + .018), (x + t + .001, y - w / 2 + .018, z - h / 2 + .018), (x + t + .001, y - w / 2 + .018, z + h / 2 - .018), (x + t + .001, y + w / 2 - .018, z + h / 2 - .018)), image_mat(name + 'm', tex, .6))
    else:
        bx(name, (x - w / 2, y - t, z - h / 2), (x + w / 2, y, z + h / 2), fm, .004, 2)
        q = quad(name + 'q', ((x - w / 2 + .018, y - t - .001, z - h / 2 + .018), (x + w / 2 - .018, y - t - .001, z - h / 2 + .018), (x + w / 2 - .018, y - t - .001, z + h / 2 - .018), (x - w / 2 + .018, y - t - .001, z + h / 2 - .018)), image_mat(name + 'm', tex, .6))
    return q


# ---------------------------------------------------------------- the room
STYLES = {
    'melati': dict(back='#2F8C80', left='#F1EEE8', skirt='#FFFFFF', floor=('#B98A5A', '#DDB585'), furn=('#A97747', '#D2A271'), duvet='#F4F1EA', throw='#F5A623',
                   pillow='#FFFFFF', pillow2='#0E8A7E', curtain='#FBF8F1', rug='#F3E7CF', rug2='#0E8A7E', ward='#FBFAF7', lamp='#F5A623', suit=True, fan=True, galon=True, plant=True),
    'hijau': dict(back='#8FA37A', left='#F3F0E6', skirt='#FFFFFF', floor=('#8E6440', '#B98A5F'), furn=('#6E4A2E', '#94683F'), duvet='#E9E4D4', throw='#5E7A4C',
                  pillow='#FFFFFF', pillow2='#C98F4B', curtain='#F4EFE0', rug='#DCCBA6', rug2='#6B7F57', ward='#E7DFCD', lamp='#F3EFE4', suit=False, fan=False, galon=False, plant=True),
    'sri': dict(back='#E9C9B8', left='#F6EFE9', skirt='#FFFFFF', floor=('#C6B7A3', '#E2D6C4'), furn=('#C7A070', '#E3C295'), duvet='#C9D8E4', throw='#D9785A',
                pillow='#FFFFFF', pillow2='#D9785A', curtain='#FFFFFF', rug='#F0DCD0', rug2='#D9785A', ward='#FFFFFF', lamp='#D9785A', suit=False, fan=True, galon=False, plant=False),
}


def planks(x0, x1, y0, y1, z, mat, w=.14, seed=2, t=.02):
    rnd = random.Random(seed)
    bm = bmesh.new()
    x = x0
    while x < x1 - 1e-4:
        xe = min(x + w, x1)
        y = y0 - rnd.uniform(0, .9)
        while y < y1:
            ln = rnd.uniform(.8, 1.35)
            a, b = max(y, y0), min(y + ln, y1)
            if b - a > .01:
                g = bmesh.ops.create_cube(bm, size=1)['verts']
                bmesh.ops.scale(bm, vec=(xe - x - .0025, b - a - .0025, t), verts=g)
                bmesh.ops.translate(bm, vec=((x + xe) / 2, (a + b) / 2, z - t / 2), verts=g)
            y += ln
        x = xe
    return from_bm(bm, 'planks', mat, False)


def build_room(style='melati', photo=False, laptop_tex=None):
    S = STYLES[style]
    yf = -3.2 if photo else -1.5         # front edge of floor and side walls
    H = 2.55 if photo else 2.35
    T = .09
    wl, wb = M('wleft' + style, S['left'], .9, bump=(60, .05)), M('wback' + style, S['back'], .85, bump=(60, .05))
    edge = M('edge', '#FFFFFF', .8)
    fur = wood('fur' + style, *S['furn'], .42, 1.6, axis='x')
    furz = wood('furz' + style, *S['furn'], .42, 1.6, axis='z')
    planks(-1.5, 1.5, yf, 1.5, 0, wood('floor' + style, *S['floor'], .38, 1.2, .16, 'y'))
    if not photo:
        bx('slab', (-1.5 - T, -1.5, -.13), (1.5, 1.5 + T, -.02), edge, .012, 3)
    # left wall
    bx('wl', (-1.5 - T, yf, -.02), (-1.5, 1.5 + T, H), wl, .006, 2)
    if photo:
        bx('wr', (1.5, yf, -.02), (1.5 + T, 1.5 + T, H), wl, .006, 2)
        bx('ceil', (-1.6, yf, H), (1.6, 1.6, H + .05), M('ceil', '#FFFFFF', .9), 0)
        bx('skr', (1.486, yf, 0), (1.5, 1.5, .085), M('skirt', S['skirt'], .5), .004, 2)
    bx('skl', (-1.5, yf, 0), (-1.486, 1.5, .085), M('skirt', S['skirt'], .5), .004, 2)
    # back wall with a window opening
    wx0, wx1, wz0, wz1 = -.22, .62, 1.02, 2.0
    for a, b in (((-1.5, wz0 * 0 - .02), (wx0, H)), ((wx1, -.02), (1.5, H)), ((wx0, -.02), (wx1, wz0)), ((wx0, wz1), (wx1, H))):
        bx('wb', (a[0], 1.5, a[1]), (b[0], 1.5 + T, b[1]), wb, 0)
    if not photo:
        bx('capb', (-1.5 - T, 1.5, H), (1.5, 1.5 + T, H + .012), edge, .003, 2)
        bx('capl', (-1.5 - T, -1.5, H), (-1.5, 1.5, H + .012), edge, .003, 2)
        bx('cape', (1.5, 1.5, -.13), (1.512, 1.5 + T, H + .012), edge, .003, 2)
        bx('capf', (-1.5 - T, -1.512, -.13), (-1.5, -1.5, H + .012), edge, .003, 2)
    bx('skb', (-1.5, 1.486, 0), (1.5, 1.5, .085), M('skirt', S['skirt'], .5), .004, 2)
    wf = M('winf', '#FFFFFF', .4, coat=.2)
    fw = .045
    for k, (a, b) in enumerate((((wx0 - .01, wz0 - .01), (wx0 + fw, wz1 + .01)), ((wx1 - fw, wz0 - .01), (wx1 + .01, wz1 + .01)), ((wx0, wz0 - .012), (wx1, wz0 + fw)), ((wx0, wz1 - fw), (wx1, wz1 + .012)),
                 (((wx0 + wx1) / 2 - .02, wz0), ((wx0 + wx1) / 2 + .02, wz1)), ((wx0, wz1 - .32), (wx1, wz1 - .29)))):
        bx('wf', (a[0], 1.485 - .0016 * k, a[1]), (b[0], 1.5 + T - .012 - .0016 * k, b[1]), wf, .004, 2)
    bx('sill', (wx0 - .05, 1.44, wz0 - .035), (wx1 + .05, 1.52, wz0 - .005), wf, .006, 3)
    if photo:
        sky = quad('sky', ((wx0 - 1.2, 1.5 + T + .35, wz0 - .8), (wx1 + 1.2, 1.5 + T + .35, wz0 - .8), (wx1 + 1.2, 1.5 + T + .35, wz1 + .6), (wx0 - 1.2, 1.5 + T + .35, wz1 + .6)), M('sky', '#D9EEF7', 1, emis='#E8F5FB', power=2.6))
    else:
        sky = quad('sky', ((wx0, 1.5 + T - .004, wz0), (wx1, 1.5 + T - .004, wz0), (wx1, 1.5 + T - .004, wz1), (wx0, 1.5 + T - .004, wz1)), M('sky', '#CFEAF5', 1, emis='#DDF1FA', power=1.25))
    sky.visible_shadow = False
    # curtains
    cm = M('curt' + style, S['curtain'], .9, sheen=.3, sss=.0)
    rod = M('rod', '#3B4048', .4, metal=.4)
    tube('rod', [(wx0 - .22, 1.43, wz1 + .1), (wx1 + .22, 1.43, wz1 + .1)], .01, rod, smooth=False)
    curtain('c1', wx0 - .2, wx0 + .1, wz0 - .16, wz1 + .09, 1.43, cm, 5, .026, 1)
    curtain('c2', wx1 - .1, wx1 + .2, wz0 - .16, wz1 + .09, 1.43, cm, 5, .026, 7)

    # bed along the left wall, head at the back wall
    bx0, bx1, by0, by1 = -1.46, -.5, -.52, 1.46
    bx('bedL', (bx0, by0, .12), (bx0 + .03, by1, .32), fur, .008, 3)
    bx('bedR', (bx1 - .03, by0, .12), (bx1, by1, .32), wood('fury' + style, *S['furn'], .42, 1.6, axis='y'), .008, 3)
    bx('bedF', (bx0, by0, .12), (bx1, by0 + .03, .34), fur, .008, 3)
    bx('bedH', (bx0, by1 - .04, .1), (bx1, by1, .92), fur, .014, 4)
    for xx in (bx0 + .03, bx1 - .03):
        for yy in (by0 + .03, by1 - .05):
            cyl('bl', .02, .026, .14, (xx, yy, 0), furz, 24)
    mat = bx('mattress', (bx0 + .035, by0 + .035, .2), (bx1 - .035, by1 - .05, .48), M('mattress', '#FBFAF6', .85, sheen=.3), .05, 6)
    dv = M('duvet' + style, S['duvet'], .9, sheen=.5, bump=(220, .08))
    side = bx('sideguard', (bx1 - .03, by0, .12), (bx1, by1, .32), dv, 0)
    guard = bx('footguard', (bx0, by0, .1), (bx1, by0 + .03, .34), dv, 0)
    drape('duvet', bx0 + .02, bx1 + .24, by0 - .2, by1 - .56, .497, (66, 84), dv, [mat, side, guard], 55, .03, 9, 5,
          pin=lambda u, v: u < .02 or v > .985, grow=.045)
    tw = M('throw' + style, S['throw'], .95, sheen=.6, bump=(150, .3))
    duv = D.objects['duvet']
    drape('throw', bx0 + .03, bx1 + .3, by0 + .1, by0 + .62, .57, (72, 34), tw, [duv, side, guard], 55, .012, 9, 9,
          pin=lambda u, v: u < .02, grow=.05)
    for g in (side, guard):
        D.objects.remove(g)
    pw, pc = M('pil' + style, S['pillow'], .9, sheen=.4), M('pil2' + style, S['pillow2'], .9, sheen=.5, bump=(200, .15))
    pillow('p1', .72, .42, .17, (-.99, 1.13, .6), pw, (math.radians(24), 0, 0), 2)
    pillow('p2', .42, .3, .15, (-.9, .86, .66), pc, (math.radians(42), 0, math.radians(-7)), 5)

    # wall above the bed: shelf, kawung prints
    bx('shelf', (-1.5, .32, 1.62), (-1.31, 1.2, 1.645), fur, .005, 2)
    books((-1.41, .98, 1.645), ['#0E8A7E', '#F5A623', '#1D2B3A', '#E9E2D3'], math.pi / 2, seed=3)
    snake_plant((-1.405, .52, 1.645), .42, '#F5A623' if style == 'melati' else '#FFFFFF', 9, 8)
    if os.path.exists(TEX + '/kawung_a.png'):
        frame('fr1', .44, .6, f'{TEX}/kawung_{style[0]}.png', (-1.5, -.12, 1.42), 'x', 'wood')
        frame('fr2', .34, .45, f'{TEX}/print_{style[0]}.png', (-1.5, -.66, 1.42), 'x', 'wood')

    if S['suit'] or style == 'sri':
        cord, bulb = M('cord', '#F2EFE8', .6), M('tumblr', '#FFE9C2', .5, emis='#FFC46B', power=9)
        for (xa, xb, za, zb, sag, nb) in ((-1.46, -.88, 1.98, 1.86, .2, 9), (-.88, -.34, 1.86, 1.98, .2, 9)):
            pts = [(xa + (xb - xa) * k / 24, 1.488, za + (zb - za) * k / 24 - sag * 4 * (k / 24) * (1 - k / 24)) for k in range(25)]
            tube('cord', pts, .0032, cord, smooth=False)
            for k in range(1, nb):
                p = pts[round(k * 24 / nb)]
                lathe('blb', [(0, -.03), (.0095, -.022), (.011, -.012), (.006, 0), (0, .002)], bulb, p, 16)
    # desk under the window
    dx0, dx1, dy0, dy1, dz = -.36, .7, .97, 1.47, .74
    bx('dt', (dx0, dy0, dz - .03), (dx1, dy1, dz), fur, .007, 3)
    dl = M('dleg', '#FFFFFF', .45) if style != 'hijau' else furz
    for xx in (dx0 + .05, dx1 - .05):
        for yy in (dy0 + .05, dy1 - .05):
            cyl('dl', .012, .019, dz - .03, (xx, yy, 0), dl, 24)
    bx('dr', (dx1 - .42, dy0 + .02, dz - .14), (dx1 - .02, dy1 - .02, dz - .03), M('drawer', '#FFFFFF', .5), .005, 2)
    cyl('dk', .012, .012, .018, (dx1 - .22, dy0 + .022, dz - .085), M('brass', '#C99A3E', .3, metal=.9), 24, rot=(math.pi / 2, 0, 0))
    laptop((.12, 1.16, dz), math.radians(6), laptop_tex)
    desk_lamp((-.26, 1.33, dz), math.radians(-28), S['lamp'])
    books((.52, 1.32, dz), ['#1D2B3A', '#0E8A7E', '#F2C879'], .2, True, 6)
    mug((.4, 1.08, dz), '#F5A623' if style == 'melati' else '#FFFFFF')
    chair((.12, .72, 0), math.radians(188), None if style != 'hijau' else furz)

    # wardrobe in the back right corner
    wm = M('ward' + style, S['ward'], .5)
    bx('wd', (.82, .98, .06), (1.47, 1.48, 1.92), wm, .008, 3)
    bx('wdt', (.81, .965, 1.92), (1.48, 1.485, 1.945), fur, .006, 2)
    for a, b in ((.835, 1.14), (1.15, 1.455)):
        bx('wdd', (a, .966, .09), (b, .985, 1.895), wm, .006, 3)
        bx('wdi', (a + .035, .962, .13), (b - .035, .968, 1.855), M('wardi' + style, S['ward'], .55), .004, 2)
    for xx in (1.118, 1.172):
        cyl('wk', .009, .009, .02, (xx, .966, 1.02), M('brass', '#C99A3E', .3, metal=.9), 24, rot=(math.pi / 2, 0, 0))
    for xx in (.86, 1.43):
        for yy in (1.02, 1.44):
            cyl('wl2', .016, .02, .06, (xx, yy, 0), furz, 24)
    bx('box1', (.9, 1.08, 1.945), (1.2, 1.4, 2.1), M('kbox', '#D9C4A0', .85), .008, 2)

    # rug
    rg, rg2 = M('rug' + style, S['rug'], 1, sheen=.5, bump=(140, .5)), M('rugb' + style, S['rug2'], 1, sheen=.5, bump=(140, .5))
    lathe('rug', [(0, .012), (.66, .012), (.67, .009), (.675, 0)], rg, (.36, -.42, 0))
    for r in (.58, .5):
        lathe('rugr', [(r, .0135), (r + .028, .0135)], rg2, (.36, -.42, 0))

    if S['suit']:
        suitcase((1.08, -.55, 0), math.radians(-28))
    if S['fan']:
        fan((-1.2, -.86, 0), math.radians(42))
    if S['galon']:
        galon((-1.3, -1.28, 0))
    if S['plant']:
        snake_plant((1.24, .62, 0) if S['suit'] else (1.2, .6, 0), 1.15, '#F3EFE7', 12, 4)
    return S


# ---------------------------------------------------------------- lights and camera
def area(loc, target, size, power, color='#FFFFFF', shape='SQUARE', cam=False):
    li = D.lights.new('a', 'AREA')
    li.shape = 'RECTANGLE' if isinstance(size, tuple) else shape
    if isinstance(size, tuple):
        li.size, li.size_y = size
    else:
        li.size = size
    li.energy = power
    li.color = srgb(color)[:3]
    o = link(D.objects.new('a', li))
    o.location = loc
    o.rotation_euler = (Vector(target) - Vector(loc)).to_track_quat('-Z', 'Y').to_euler()
    o.visible_camera = cam
    return o


def spot(loc, target, angle, power, color='#FFE2B8', blend=.1, r=.03):
    li = D.lights.new('s', 'SPOT')
    li.energy = power
    li.spot_size = math.radians(angle)
    li.spot_blend = blend
    li.shadow_soft_size = r
    li.color = srgb(color)[:3]
    o = link(D.objects.new('s', li))
    o.location = loc
    o.rotation_euler = (Vector(target) - Vector(loc)).to_track_quat('-Z', 'Y').to_euler()
    return o


def world(color, strength):
    w = bpy.context.scene.world
    bg = next((n for n in w.node_tree.nodes if n.type == 'BACKGROUND'), None)
    if not bg:
        bg = w.node_tree.nodes.new('ShaderNodeBackground')
        out = next((n for n in w.node_tree.nodes if n.type == 'OUTPUT_WORLD'), None) or w.node_tree.nodes.new('ShaderNodeOutputWorld')
        w.node_tree.links.new(bg.outputs[0], out.inputs[0])
    bg.inputs[0].default_value = srgb(color)
    bg.inputs[1].default_value = strength


def camera(loc, target, lens=35, ortho=None, shift=(0, 0), dof=None):
    c = D.cameras.new('cam')
    if ortho:
        c.type = 'ORTHO'
        c.ortho_scale = ortho
    else:
        c.lens = lens
    c.shift_x, c.shift_y = shift
    c.clip_start = .02
    c.clip_end = 200
    if dof:
        c.dof.use_dof = True
        c.dof.focus_distance, c.dof.aperture_fstop = dof
    o = link(D.objects.new('cam', c))
    o.location = loc
    o.rotation_euler = (Vector(target) - Vector(loc)).to_track_quat('-Z', 'Y').to_euler()
    bpy.context.scene.camera = o
    return o


def render(path, w, h, spp=64, transparent=False, exposure=0.0):
    sc = bpy.context.scene
    sc.render.resolution_x, sc.render.resolution_y = w, h
    sc.cycles.samples = spp
    sc.cycles.use_adaptive_sampling = True
    sc.cycles.adaptive_threshold = .02
    sc.render.film_transparent = transparent
    sc.view_settings.exposure = exposure
    sc.render.image_settings.file_format = 'PNG'
    sc.render.image_settings.color_mode = 'RGBA' if transparent else 'RGB'
    sc.render.filepath = path
    bpy.ops.render.render(write_still=True)
