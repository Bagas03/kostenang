"""Ubah hasil render menjadi gambar web: susun.py <folder hasil> <folder img>"""
import pathlib, sys
from PIL import Image
A, B = pathlib.Path(sys.argv[1]), pathlib.Path(sys.argv[2]); B.mkdir(parents=True, exist_ok=True)
IMG = {'melati': ('photo_melati_main', 780), 'hijau': ('photo_hijau_main', 640), 'sri': ('photo_sri_main', 640), **{f'g{i}': (f'g{i}', 640) for i in range(2, 9)}}
for s in ('hijau_c', 'sri_c', 'kunyit_a', 'kunyit_c', 'langit_a', 'langit_b', 'polos_a', 'polos_c', 'bata_a', 'bata_c', 'ungu_a', 'ungu_b'): IMG[s.replace('_', '-')] = (f'k_{s}', 640)
kurang = []
for nama, (f, w) in IMG.items():
    p = A / f'{f}.png'
    if not p.exists(): kurang.append(f); continue
    im = Image.open(p).convert('RGB')
    if im.width > w: im = im.resize((w, round(im.height * w / im.width)), Image.LANCZOS)
    im.save(B / f'{nama}.webp', 'WEBP', quality=78, method=6)
# enam sisi kamar untuk tampilan 360 derajat, 3 kolom x 2 baris
at = Image.new('RGB', (768 * 3, 768 * 2))
for i, k in enumerate('frblud'):
    p = A / f'pano_{k}.png'
    if not p.exists(): kurang.append(f'pano_{k}'); continue
    at.paste(Image.open(p).convert('RGB').resize((768, 768), Image.LANCZOS), ((i % 3) * 768, (i // 3) * 768))
at.save(B / 'kamar360.webp', 'WEBP', quality=84, method=6)
print('gambar', len(list(B.glob('*.webp'))), 'kurang', kurang); sys.exit(1 if kurang else 0)
