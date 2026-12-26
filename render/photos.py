"""Room photos for the app screens. usage: photos.py <name>[,<name>] <scale> <spp>"""
import sys, time, math, bpy, room3d as r
P = {
  # name: (blend, camera, target, lens, (w, h), window light power, exposure, flip, hide)
  'melati_main': ('melati', (1.33, -2.55, 1.42), (-.42, .62, .86), 23, (1200, 930), 0),
  'melati_desk': ('melati', (-.95, -.62, 1.38), (.34, 1.3, .92), 27, (1000, 750), 0),
  'melati_call': ('melati', (1.05, -2.45, 1.52), (-.42, .85, .84), 22, (780, 1688), 0),
  'hijau_main': ('hijau', (.95, -2.75, 1.3), (-.35, .8, .95), 24, (1000, 775), 1),
  'sri_main': ('sri', (1.2, -1.95, 1.62), (-.55, .75, .72), 22, (1000, 775), 0),
}
names, scale, spp = sys.argv[1].split(','), float(sys.argv[2]), int(sys.argv[3])
for n in names:
    t = time.time()
    st, cam, tgt, lens, (w, h), flip = P[n]
    bpy.ops.wm.open_mainfile(filepath=f'{r.HERE}/room_{st}_photo.blend')
    r._m.clear()
    r.world('#F3F6F6', .32)
    r.area((.2, 1.95, 1.75), (-.2, -1.2, .4), (1.1, 1.2), 95, '#F1F7FB')            # daylight through the window
    r.area((.1, -2.9, 2.2), (-.2, .9, .7), (2.4, 1.2), 46, '#FFF6EA')                # soft fill behind the camera
    r.area((0, -.4, 2.5), (0, -.4, 0), 1.6, 20, '#FFF3E2')                            # ceiling lamp
    r.spot((1.1, 5.4, 5.0), (-.3, -.3, 0), 15, 5200, '#FFEBCB', .1, .03)                # sun patch
    r.bx('fill', (1.466, .99, .06), (1.5, 1.49, 1.92), r.M('wfill', r.STYLES[st]['ward'], .5), 0)
    if st == 'melati':
        for o in list(bpy.data.objects):
            if o.name.startswith('suit') and o.type == 'EMPTY':
                for c in [o] + list(o.children_recursive): c.hide_render = True
    c = r.camera(cam, tgt, lens)
    if h > w: c.data.sensor_fit = 'VERTICAL'; c.data.sensor_height = 36; c.data.lens = lens
    r.render(f'{r.HERE}/hasil/photo_{n}.png', int(w * scale), int(h * scale), spp, False, .12)
    if flip:
        from PIL import Image, ImageOps
        p = f'{r.HERE}/hasil/photo_{n}.png'; ImageOps.mirror(Image.open(p)).save(p)
    print('done', n, round(time.time() - t, 1))
