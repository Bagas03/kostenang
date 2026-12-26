"""Small textures for the 3D room: batik kawung prints (Solo), an abstract print, laptop wallpaper."""
import math, os
from PIL import Image, ImageDraw

os.makedirs('tex', exist_ok=True)


def kawung(w, h, cell, bg, fg, dot, path, margin=0, paper='#FFFFFF'):
    s = 3
    im = Image.new('RGB', (w * s, h * s), bg)
    c = cell * s
    petal = Image.new('L', (int(c * .62), int(c * .30)), 0)
    ImageDraw.Draw(petal).ellipse((0, 0, petal.width - 1, petal.height - 1), fill=255)
    seed = Image.new('L', petal.size, 0)
    ImageDraw.Draw(seed).ellipse((petal.width * .3, petal.height * .36, petal.width * .7, petal.height * .64), fill=255)
    for iy in range(-1, int(h * s / c) + 2):
        for ix in range(-1, int(w * s / c) + 2):
            cx, cy = ix * c, iy * c
            for k in range(4):
                a = 45 + 90 * k
                r = c * .355
                px, py = cx + r * math.cos(math.radians(a)), cy + r * math.sin(math.radians(a))
                for m, col in ((petal, fg), (seed, bg)):
                    mm = m.rotate(-a, expand=True, resample=Image.BICUBIC)
                    im.paste(Image.new('RGB', mm.size, col), (int(px - mm.width / 2), int(py - mm.height / 2)), mm)
            d = ImageDraw.Draw(im)
            for ox, oy in ((0, 0), (c / 2, c / 2)):
                q = c * .035
                d.ellipse((cx + ox - q, cy + oy - q, cx + ox + q, cy + oy + q), fill=dot)
    im = im.resize((w, h), Image.LANCZOS)
    if margin:
        out = Image.new('RGB', (w, h), paper)
        out.paste(im.crop((margin, margin, w - margin, h - margin)), (margin, margin))
        im = out
    im.save(path)


def printart(path, bg, a, b, c):
    s = 3
    w, h = 520 * s, 680 * s
    im = Image.new('RGB', (w, h), bg)
    d = ImageDraw.Draw(im)
    d.ellipse((w * .3, h * .2, w * .7, h * .2 + w * .4), fill=a)
    d.polygon([(w * .12, h * .82), (w * .42, h * .45), (w * .66, h * .82)], fill=b)
    d.polygon([(w * .42, h * .82), (w * .66, h * .55), (w * .9, h * .82)], fill=c)
    im.resize((520, 680), Image.LANCZOS).save(path)


kawung(560, 760, 118, '#F6EEDC', '#0E6E65', '#B7770E', 'tex/kawung_m.png', 54)
kawung(560, 760, 118, '#F4EEDD', '#5F7A4D', '#A8794E', 'tex/kawung_h.png', 54)
kawung(560, 760, 118, '#FBF1EA', '#C2694C', '#8E4A33', 'tex/kawung_s.png', 54)
kawung(560, 760, 118, '#F6EEDC', '#0E6E65', '#B7770E', 'tex/kawung_a.png', 54)
printart('tex/print_m.png', '#FBF7EE', '#F5A623', '#0E8A7E', '#1D2B3A')
printart('tex/print_h.png', '#FBF7EE', '#C98F4B', '#6B7F57', '#3F4F34')
printart('tex/print_s.png', '#FBF7EE', '#D9785A', '#C9D8E4', '#8E6A5C')

# laptop wallpaper
w, h = 960, 620
im = Image.new('RGB', (w, h), '#0E6E65')
d = ImageDraw.Draw(im)
d.ellipse((w * .55, h * .1, w * .55 + 260, h * .1 + 260), fill='#F5A623')
d.polygon([(0, h), (0, h * .7), (w * .3, h * .42), (w * .62, h * .8), (w * .8, h * .6), (w, h * .82), (w, h)], fill='#0A4F49')
im.save('tex/laptop.png')
print(os.listdir('tex'))
