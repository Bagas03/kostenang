"""Kamar Melati lengkap (empat dinding, pintu, kamar mandi) untuk foto galeri dan tampilan 360 derajat."""
import sys, math, time, bpy, room3d as r
from mathutils import Vector, Matrix
from PIL import Image, ImageDraw
H = r.HERE
D = bpy.data


def tile_tex(path, base, grout, n=4, s=1024, accent=None):
    im = Image.new('RGB', (s, s), grout); d = ImageDraw.Draw(im); t = s / n; g = 5
    for i in range(n):
        for j in range(n):
            c = accent if accent and j == n - 1 else base
            d.rounded_rectangle((i * t + g, j * t + g, (i + 1) * t - g, (j + 1) * t - g), 8, fill=c)
    im.save(path)


def build():
    bpy.ops.wm.open_mainfile(filepath=f'{H}/room_melati_photo.blend')
    r._m.clear()
    kill = [c.name for o in D.objects if o.name.startswith('suit') and o.type == 'EMPTY' for c in [o] + list(o.children_recursive)]
    for n in kill: D.objects.remove(D.objects[n], do_unlink=True)
    S = r.STYLES['melati']
    wl = r.M('wleftF', S['left'], .9, bump=(60, .05)); wh = r.M('trim', '#FFFFFF', .45, coat=.15)
    door = r.wood('door', '#A97747', '#D2A271', .42, 1.5, axis='z'); dk = r.M('dark', '#23282E', .5)
    steel = r.M('steel', '#C9CED3', .25, metal=1); amb = r.M('amb', '#F5A623', .4, coat=.3); teal = r.M('tealp', '#0E8A7E', .35, coat=.3)
    y0 = -3.2
    r.bx('fill', (1.466, .99, .06), (1.5, 1.49, 1.92), r.M('wfill', S['ward'], .5), 0)
    # dinding depan
    for a, b in (((-1.6, y0 - .09, -.02), (.3, y0, 2.6)), ((.3, y0 - .09, 2.02), (1.08, y0, 2.6)), ((1.08, y0 - .09, -.02), (1.6, y0, 2.6))):
        r.bx('wf0', a, b, wl, 0)
    r.bx('skf', (-1.5, y0, 0), (-1.25, y0 + .014, .085), wh, .004, 2); r.bx('skf2', (-.29, y0, 0), (.24, y0 + .014, .085), wh, .004, 2)
    # pintu masuk
    r.bx('dfr1', (-1.25, y0 - .01, 0), (-1.19, y0 + .03, 2.058), wh, .004, 2); r.bx('dfr2', (-.35, y0 - .01, 0), (-.29, y0 + .03, 2.058), wh, .004, 2)
    r.bx('dfr3', (-1.25, y0 - .01, 2.06), (-.29, y0 + .03, 2.12), wh, .004, 2)
    r.bx('door', (-1.185, y0, .012), (-.355, y0 + .02, 2.055), door, .003, 2)
    for z0, z1 in ((.18, .92), (1.12, 1.9)):
        r.bx('dpn', (-1.07, y0 + .018, z0), (-.47, y0 + .028, z1), door, .006, 3)
    hx = -.42
    r.bx('hpl', (hx - .024, y0 + .02, .9), (hx + .024, y0 + .028, 1.12), steel, .004, 2)
    r.cyl('hst', .011, .011, .045, (hx, y0 + .028, 1.06), steel, 24, rot=(-math.pi / 2, 0, 0))
    r.bx('hlv', (hx - .125, y0 + .062, 1.05), (hx + .012, y0 + .078, 1.071), steel, .007, 3)
    r.cyl('key', .008, .008, .03, (hx, y0 + .028, .955), steel, 20, rot=(-math.pi / 2, 0, 0))
    r.bx('keyb', (hx - .013, y0 + .055, .935), (hx + .013, y0 + .06, .975), steel, .004, 2)
    r.tube('ring', [(hx + .013 * math.cos(t * math.pi / 8), y0 + .058, .925 + .013 * math.sin(t * math.pi / 8)) for t in range(16)], .0016, steel, True)
    r.bx('tag2A', (hx - .02, y0 + .053, .84), (hx + .02, y0 + .061, .913), amb, .004, 2)
    r.bx('gre', (hx - .06, y0 + .02, 1.36), (hx + .07, y0 + .036, 1.395), steel, .004, 2); r.cyl('grk', .008, .008, .03, (hx - .02, y0 + .034, 1.378), steel, 18, rot=(-math.pi / 2, 0, 0))
    # router WiFi di antara dua pintu
    r.bx('rsh', (-.17, y0, 1.72), (.17, y0 + .16, 1.742), door, .004, 2)
    r.bx('rou', (-.11, y0 + .03, 1.744), (.11, y0 + .13, 1.776), r.M('rout', '#2B3438', .4, coat=.25), .01, 3)
    for xx in (-.085, .085): r.cyl('ant', .006, .005, .19, (xx, y0 + .045, 1.77), r.M('rout', '#2B3438', .4, coat=.25), 16, rot=(.08, .12 if xx > 0 else -.12, 0))
    for k in range(4): r.bx('led', (-.05 + k * .03, y0 + .1295, 1.757), (-.04 + k * .03, y0 + .1315, 1.763), r.M('led', '#6CF0B0', .4, emis='#3BE08F', power=6), 0)
    # kamar mandi dalam
    tile_tex(f'{r.TEX}/tile_w.png', '#F7F9F8', '#D5DEDD'); tile_tex(f'{r.TEX}/tile_t.png', '#5FAFA5', '#D7E5E2'); tile_tex(f'{r.TEX}/tile_f.png', '#B9C6C6', '#DCE4E4')
    bx0, bx1, by, bh = 0.0, 1.5, -4.75, 2.4
    tw = lambda n, tex, u, v: r.image_mat(n, f'{r.TEX}/{tex}.png', .22, uvscale=(u, v), coat=.3)
    yb = y0 - .09
    def wall(n, p, q, z0, z1, tex):
        w = math.hypot(q[0] - p[0], q[1] - p[1]); r.quad(n, ((*p, z0), (*q, z0), (*q, z1), (*p, z1)), tw(n, tex, w / .6, (z1 - z0) / .6))
    for z0, z1, tex in ((0, 1.2, 'tile_t'), (1.2, bh, 'tile_w')):
        wall(f'bb{z0}', (bx0, by), (bx1, by), z0, z1, tex); wall(f'br{z0}', (bx1, by), (bx1, yb), z0, z1, tex)
        wall(f'bl{z0}', (bx0, yb), (bx0, by), z0, z1, tex); wall(f'bf{z0}', (1.08, yb - .001), (bx0, yb - .001), z0, z1, tex) if z0 > 1.9 else None
    r.quad('bfl', ((bx0, by, .001), (bx1, by, .001), (bx1, yb + .09, .001), (bx0, yb + .09, .001)), tw('bfl', 'tile_f', 2.5, 2.6))
    r.quad('bce', ((bx0, by, bh), (bx0, yb, bh), (bx1, yb, bh), (bx1, by, bh)), r.M('bceil', '#FFFFFF', .9))
    for a, b in (((.255, y0 - .1, 0), (.306, y0 + .02, 2.012)), ((1.074, y0 - .1, 0), (1.125, y0 + .02, 2.012)), ((.255, y0 - .1, 2.014), (1.125, y0 + .02, 2.066))): r.bx('bfr', a, b, wh, .004, 2)
    r.bx('bdoor', (1.13, y0 + .03, .015), (1.165, y0 + .8, 2.0), wh, .005, 2); r.cyl('bkn', .02, .02, .04, (1.13, y0 + .72, 1.0), steel, 24, rot=(0, -math.pi / 2, 0))
    por = r.M('porc', '#FFFFFF', .12, coat=.6)
    b = r.lathe('bowl', [(0, 0), (.115, 0), (.12, .04), (.105, .16), (.15, .28), (.185, .37), (.19, .39), (.15, .39), (.12, .33), (0, .24)], por, (.62, by + .4, 0)); b.scale = (.95, 1.28, 1)
    s = r.lathe('seat', [(.115, .392), (.195, .392), (.2, .402), (.195, .413), (.12, .413), (.115, .402)], por, (.62, by + .4, 0)); s.scale = (.95, 1.28, 1)
    r.bx('tank', (.43, by + .02, .39), (.81, by + .19, .8), por, .03, 4); r.cyl('flu', .022, .022, .012, (.62, by + .105, .8), steel, 24)
    r.bx('lid', (.46, by + .19, .42), (.78, by + .225, .83), por, .03, 4)
    r.tube('shp', [(1.2, by + .012, 1.0), (1.2, by + .05, 1.0), (1.2, by + .05, 2.02), (1.2, by + .2, 2.08)], .011, steel, smooth=False)
    r.cyl('shh', .085, .03, .035, (1.2, by + .22, 2.03), steel, 40); r.cyl('sht', .03, .03, .05, (1.2, by + .03, 1.0), steel, 24, rot=(-math.pi / 2, 0, 0))
    r.lathe('buck', [(0, 0), (.125, 0), (.16, .27), (.168, .275), (.168, .29), (.152, .285), (.118, .02), (0, .02)], teal, (1.2, by + .38, 0))
    r.lathe('water', [(0, .22), (.148, .22)], r.M('water', '#BFE3EC', .05, trans=.6), (1.2, by + .38, 0))
    g = r.lathe('gay', [(0, 0), (.055, 0), (.068, .09), (.064, .09), (.052, .006), (0, .006)], amb, (1.16, by + .4, .235), rot=(.2, 0, 0)); r.bx('gayh', (1.22, by + .39, .295), (1.4, by + .41, .312), amb, .005, 2)
    r.cyl('rail', .008, .008, .5, (1.47, by + 1.15, 1.45), steel, 16, rot=(math.pi / 2, 0, 0)); r.grid_fn('tow', 10, 14, lambda u, v: (1.452 + .006 * math.sin(u * 9), by + .72 + .36 * u, 1.45 - .55 * v), r.M('tow', '#F5A623', .95, sheen=.6, bump=(180, .3)), solid=.012)
    # dinding kanan: cermin, colokan, sakelar, jam
    r.bx('mfr', (1.47, -1.82, .3), (1.5, -1.24, 1.82), door, .008, 3); r.bx('mir', (1.4665, -1.785, .335), (1.472, -1.275, 1.785), r.M('mirror', '#F4F8F8', .02, metal=1), 0)
    def plate(y, z, w, h): r.bx('pl', (1.488, y - w / 2, z - h / 2), (1.5, y + w / 2, z + h / 2), r.M('plate', '#DCE5E5', .35, coat=.2), .005, 3)
    plate(-.42, 1.12, .165, .088)
    for yy in (-.46, -.38):
        r.cyl('so', .027, .027, .004, (1.489, yy, 1.12), r.M('sock', '#EDF1F1', .4), 32, rot=(0, -math.pi / 2, 0)); r.cyl('so2', .021, .021, .0045, (1.4885, yy, 1.12), r.M('sock2', '#D3DBDC', .5), 32, rot=(0, -math.pi / 2, 0))
        for dy in (-.0085, .0085): r.cyl('soh', .0032, .0032, .0052, (1.4882, yy + dy, 1.12), dk, 12, rot=(0, -math.pi / 2, 0))
    plate(-.65, 1.12, .088, .088); r.bx('sw', (1.483, -.67, 1.09), (1.49, -.63, 1.15), r.M('sock', '#EDF1F1'), .004, 2)
    r.cyl('clk', .15, .15, .025, (1.5, -.1, 1.88), door, 64, rot=(0, -math.pi / 2, 0)); r.cyl('clf', .133, .133, .003, (1.4755, -.1, 1.88), wh, 64, rot=(0, -math.pi / 2, 0), bevel=0)
    r.bx('ch', (1.468, -.104, 1.88), (1.471, -.096, 1.955), dk, 0, rot=(math.radians(-60), 0, 0), pivot=(1.4695, -.1, 1.88)); r.bx('cm', (1.4665, -.103, 1.88), (1.469, -.097, 1.985), amb, 0, rot=(math.radians(35), 0, 0), pivot=(1.468, -.1, 1.88))
    # lampu plafon
    r.lathe('cl', [(0, 2.475), (.13, 2.48), (.165, 2.5), (.17, 2.55)], r.M('clamp', '#FFFFFF', .5, emis='#FFF6E6', power=1.7), (0, -.75, 0))
    bpy.ops.wm.save_as_mainfile(filepath=f'{H}/room_melati_full.blend')


def lights():
    r.world('#F3F6F6', .32)
    L = [r.area((.2, 1.95, 1.75), (-.2, -1.2, .4), (1.1, 1.2), 88, '#F1F7FB'), r.area((0, -1.2, 2.42), (0, -1.2, 0), (1.5, 2.2), 21, '#F7F8F8'),
         r.area((0, -2.75, 1.75), (-.2, 1.4, .95), (1.7, 1.1), 15, '#F7F8F8'), r.area((.1, .5, 1.9), (-.1, -3.2, 1.0), (1.4, .7), 7, '#F7F8F8'), r.area((.75, -4.05, 2.36), (.75, -4.05, 0), (.9, .8), 15, '#FFFDF6')]
    r.spot((1.1, 5.4, 5.0), (-.3, -.3, 0), 15, 5200, '#FFEBCB', .1, .03)
    for l in L: l.visible_glossy = False


C = (.08, -1.12, 1.42)
EXP = -.05
FACES = {'f': ((0, 1, 0), (0, 0, 1)), 'r': ((1, 0, 0), (0, 0, 1)), 'b': ((0, -1, 0), (0, 0, 1)), 'l': ((-1, 0, 0), (0, 0, 1)), 'u': ((0, 0, 1), (0, -1, 0)), 'd': ((0, 0, -1), (0, 1, 0))}


def face_cam(k, loc=C, over=0.0):
    d, u = Vector(FACES[k][0]), Vector(FACES[k][1]); z = -d; x = u.cross(z)
    c = D.cameras.new('p'); c.type = 'PERSP'; c.sensor_width = 32; c.lens = 16 / (1 + over); c.clip_start = .02
    o = r.link(D.objects.new('p', c)); o.matrix_world = Matrix.Translation(loc) @ Matrix((x, u, z)).transposed().to_4x4(); bpy.context.scene.camera = o


SHOTS = {  # galeri: kamera, sasaran, lensa
    'g2': ((-.55, -2.6, 1.45), (.15, 1.2, .95), 22), 'g3': ((.95, -1.3, 1.5), (-1.3, .55, .8), 24), 'g4': ((-.75, -.95, 1.4), (1.1, 1.2, .95), 25),
    'g5': ((.45, .55, 1.5), (-.45, -3.2, 1.05), 22), 'g6': ((.55, -2.45, 1.45), (.95, -4.7, .85), 24), 'g7': ((.1, -.2, 2.1), (-.85, .3, .3), 20), 'g8': ((-1.1, .55, 1.5), (1.45, -1.3, 1.05), 23)}

if __name__ == '__main__':
    a = sys.argv[1]
    if a == 'build': t = time.time(); build(); print('built', round(time.time() - t, 1))
    else:
        names, size, spp = sys.argv[2].split(','), int(sys.argv[3]), int(sys.argv[4]); out = sys.argv[5]
        bpy.ops.wm.open_mainfile(filepath=f'{H}/room_melati_full.blend'); r._m.clear(); lights()
        for n in names:
            t = time.time()
            if a == 'face': face_cam(n); r.render(f'{out}/pano_{n}.png', size, size, spp, False, EXP)
            else:
                cam, tgt, lens = SHOTS[n]; r.camera(cam, tgt, lens); r.render(f'{out}/{n}.png', size, int(size * 330 / 390), spp, False, EXP)
            print('done', a, n, round(time.time() - t, 1), flush=True)
