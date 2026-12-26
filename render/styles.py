"""Kamar kos lain untuk daftar hasil pencarian: gaya warna berbeda, dua sudut foto per gaya."""
import sys, time, bpy, room3d as r
import importlib.util, os
STY = {
  'kunyit': dict(back='#DDA63A', left='#F7F1E3', floor=('#A9774A', '#D0A173'), furn=('#8A5C38', '#B98A5F'), duvet='#F6F2E8', throw='#1F6E66', pillow2='#1F6E66', curtain='#FFFDF6', rug='#F1E6CE', rug2='#1F6E66', ward='#FBFAF5', lamp='#1F6E66', suit=False, fan=True, galon=True, plant=True),
  'langit': dict(back='#6F9DBD', left='#F1F5F7', floor=('#C2A27E', '#E3CBA9'), furn=('#C09566', '#DFBC8F'), duvet='#FFFFFF', throw='#23425E', pillow2='#23425E', curtain='#FFFFFF', rug='#E6EDF1', rug2='#23425E', ward='#FFFFFF', lamp='#F5A623', suit=False, fan=False, galon=False, plant=True),
  'polos': dict(back='#DAD8D1', left='#F4F3F0', floor=('#8E7F70', '#B9AB9B'), furn=('#5B4636', '#836853'), duvet='#E8E9E8', throw='#4A5560', pillow2='#2D363D', curtain='#EDECE8', rug='#D7D5CF', rug2='#4A5560', ward='#EFEEEA', lamp='#2D363D', suit=False, fan=True, galon=True, plant=False),
  'bata': dict(back='#B5654A', left='#F6ECE4', floor=('#9C6B45', '#C6966A'), furn=('#7A4E30', '#A8774E'), duvet='#F5EFE6', throw='#3C5F52', pillow2='#3C5F52', curtain='#FBF5EC', rug='#EEDFCB', rug2='#B5654A', ward='#F8F2E9', lamp='#3C5F52', suit=False, fan=False, galon=False, plant=True),
  'ungu': dict(back='#A592C4', left='#F6F3F9', floor=('#C9B49A', '#E7D7C0'), furn=('#C7A070', '#E3C295'), duvet='#FBF9FD', throw='#6F55A0', pillow2='#6F55A0', curtain='#FFFFFF', rug='#ECE5F4', rug2='#6F55A0', ward='#FFFFFF', lamp='#F5A623', suit=False, fan=True, galon=False, plant=True),
}
ART = {'kunyit': ('#1F6E66', '#B7770E', '#DDA63A', '#1F6E66', '#6B4A2C'), 'langit': ('#2F5D80', '#A8794E', '#F5A623', '#6F9DBD', '#23425E'), 'polos': ('#4A5560', '#8A8F94', '#C9A15F', '#8A9196', '#3A444C'),
       'bata': ('#B5654A', '#7A4E30', '#E0A25C', '#3C5F52', '#7E3F2C'), 'ungu': ('#6F55A0', '#A8794E', '#F2B84B', '#A592C4', '#4C3A75')}
ANG = {'a': ((1.33, -2.55, 1.42), (-.42, .62, .86), 23), 'b': ((-.78, -2.35, 1.5), (.3, .85, .86), 23), 'c': ((-1.0, -.75, 1.42), (.36, 1.25, .92), 25)}
JOB = [('hijau', 'c', 0), ('sri', 'c', 1), ('kunyit', 'a', 1), ('kunyit', 'c', 0), ('langit', 'a', 0), ('langit', 'b', 1), ('polos', 'a', 0), ('polos', 'c', 1), ('bata', 'a', 0), ('bata', 'c', 1), ('ungu', 'a', 1), ('ungu', 'b', 0)]


def textures():
    src = open(f'{r.HERE}/make_tex.py').read().split("kawung(560, 760")[0]
    ns = {}; os.chdir(r.HERE); exec(src, ns)
    for k, (a, b, c, d, e) in ART.items():
        ns['kawung'](560, 760, 118, '#F8F2E6', a, b, f'tex/kawung_{k[0]}.png', 54); ns['printart'](f'tex/print_{k[0]}.png', '#FBF7EE', c, d, e)


def shot(st, ang, flip, w=600, h=465, spp=48):
    from PIL import Image, ImageOps
    bpy.ops.wm.open_mainfile(filepath=f'{r.HERE}/room_{st}_photo.blend'); r._m.clear(); r.world('#F3F6F6', .32)
    r.area((.2, 1.95, 1.75), (-.2, -1.2, .4), (1.1, 1.2), 95, '#F1F7FB'); r.area((.1, -2.9, 2.2), (-.2, .9, .7), (2.4, 1.2), 40, '#FFF6EA'); r.area((0, -.4, 2.5), (0, -.4, 0), 1.6, 18, '#FFF3E2')
    r.spot((1.1, 5.4, 5.0), (-.3, -.3, 0), 15, 5200, '#FFEBCB', .1, .03); r.bx('fill', (1.466, .99, .06), (1.5, 1.49, 1.92), r.M('wfill', r.STYLES[st]['ward'], .5), 0)
    cam, tgt, lens = ANG[ang]; r.camera(cam, tgt, lens); p = f'{r.HERE}/hasil/k_{st}_{ang}.png'; r.render(p, w, h, spp, False, .06)
    if flip: ImageOps.mirror(Image.open(p)).save(p)


r.STYLES.update({k: {'skirt': '#FFFFFF', 'pillow': '#FFFFFF', **v} for k, v in STY.items()})
if __name__ == '__main__':
    textures()
    for st, ang, fl in JOB:
        t = time.time()
        if not os.path.exists(f'{r.HERE}/room_{st}_photo.blend'):
            r.reset(); r.build_room(st, photo=True, laptop_tex=r.TEX + '/laptop.png'); bpy.ops.wm.save_as_mainfile(filepath=f'{r.HERE}/room_{st}_photo.blend')
        shot(st, ang, fl); print('done', st, ang, round(time.time() - t, 1), flush=True)
    print('allstyles', flush=True)
