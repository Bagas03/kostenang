"""Render sekelompok gambar kamar.
   jalan.py foto melati_main | gaya hijau:c sri:c | galeri g2 g3 | sisi f r"""
import os, subprocess, sys, time
H = os.path.dirname(os.path.abspath(__file__)); os.chdir(H); sys.path.insert(0, H)
os.makedirs('hasil', exist_ok=True)
SPP = os.environ.get('SPP')
jenis, isi = sys.argv[1], sys.argv[2:]


def py(*a):
    t = time.time(); subprocess.run([sys.executable, *a], check=True); print('selesai', *a, round(time.time() - t, 1), flush=True)


def dasar(st):
    """Bangun kamar bergaya st lalu simpan sebagai berkas Blender."""
    if os.path.exists(f'room_{st}_photo.blend'): return
    import bpy, room3d as r
    r.reset(); r.build_room(st, photo=True, laptop_tex=r.TEX + '/laptop.png'); bpy.ops.wm.save_as_mainfile(filepath=f'{H}/room_{st}_photo.blend')


py('make_tex.py')
if jenis == 'foto':
    for n in isi:
        dasar(n.split('_')[0]); py('photos.py', n, '.65', SPP or '64')
elif jenis == 'gaya':
    import styles as g
    g.textures(); balik = {(a, b): c for a, b, c in g.JOB}
    for x in isi:
        st, ang = x.split(':'); t = time.time(); dasar(st); g.shot(st, ang, balik[(st, ang)], **({'spp': int(SPP)} if SPP else {})); print('selesai', x, round(time.time() - t, 1), flush=True)
else:
    dasar('melati'); py('full_room.py', 'build')
    py('full_room.py', 'shot' if jenis == 'galeri' else 'face', ','.join(isi), '640' if jenis == 'galeri' else '768', SPP or '64', f'{H}/hasil')
print('hasil', sorted(os.listdir('hasil')))
