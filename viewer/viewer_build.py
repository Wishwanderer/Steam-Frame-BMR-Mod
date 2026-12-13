"""Rebuild the viewer's meshes and pack them into viewer/index.html.

Needs: CadQuery, trimesh, fast_simplification; the Valve Steam Frame strap STEP split into
/tmp/ref/*.stl and the core module at /tmp/core/core.stl; Valve's IndexHardware repo at
/tmp/valveidx; three.js 0.147.0 unpacked at /tmp/three/package.
"""
import sys, os, json, base64, numpy as np
HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(HERE, '..', 'cad'))
import cadquery as cq, trimesh, parts, params as P

def tm(shape, tol=0.1):
    cq.exporters.export(shape, '/tmp/_t.stl', tolerance=tol, angularTolerance=0.2); return trimesh.load('/tmp/_t.stl')

def dec(m, n):
    m.merge_vertices()
    return m.simplify_quadric_decimation(face_count=n) if len(m.faces) > n else m

man, low = [], {}
def add(id, m, group, label, color, src, target=60000, mode='assembly', note=''):
    hi = dec(m.copy(), target); lo = dec(m.copy(), int(min(6000, max(300, len(hi.faces) * 0.1))))
    p = np.asarray(hi.vertices, np.float32); i = np.asarray(hi.faces, np.uint32)
    mn = p.min(0); sc = p.max(0) - mn; sc[sc == 0] = 1
    q = np.round((p - mn) / sc * 65535).astype(np.uint16)
    big = len(p) >= 65536
    man.append(dict(id=id, group=group, label=label, color=color, src=src, mode=mode, note=note,
                    faces=int(len(hi.faces)), size=[round(float(x), 1) for x in hi.extents],
                    lo=mn.tolist(), sc=sc.tolist(), i32=big,
                    p=base64.b64encode(q.tobytes()).decode(),
                    i=base64.b64encode((i if big else i.astype(np.uint16)).tobytes()).decode()))
    low[id] = dict(lp=base64.b64encode(np.asarray(lo.vertices, np.float32).tobytes()).decode(),
                   li=base64.b64encode(np.asarray(lo.faces, np.uint16).tobytes()).decode())
    print(id, len(hi.faces), len(lo.faces))

V = 'Valve Steam Frame CAD (official)'
for n, l, t in [('front_ring', 'Front ring', 90000), ('rear_pod', 'Rear pod', 60000), ('bands', 'Fabric bands', 20000),
                ('cable', 'Strap cable', 20000), ('lobes', 'Face lobes', 30000), ('anchor_front_L', 'Band anchor, front L', 8000),
                ('anchor_front_R', 'Band anchor, front R', 8000), ('anchor_rear_L', 'Band anchor, rear L', 3000),
                ('anchor_rear_R', 'Band anchor, rear R', 3000)]:
    add('frame_' + n, trimesh.load(f'/tmp/ref/{n}.stl'), 'frame', l, '#9aa3ab', V, t)
add('frame_core', trimesh.load('/tmp/core/core.stl'), 'frame', 'Core module (visor)', '#5d656d', V, 90000)

M = 'This project (printed ASA)'
def place(shape, side):
    s = shape.rotate(cq.Vector(0, 0, 0), cq.Vector(0, 1, 0), 90 if side == 'R' else -90)
    return s.translate(cq.Vector(83.5 if side == 'R' else -83.5, 26.5, -45))
add('mod_rear_saddle', tm(parts.rear_saddle(False).val()), 'mod', 'Rear module (curved shell)', '#2f6fdf', M)
add('mod_epod_lid_R', tm(parts.epod_lid('R', False).val()), 'mod', 'Wing lid R', '#3d7ff0', M)
add('mod_epod_lid_L', tm(parts.epod_lid('L', False).val()), 'mod', 'Wing lid L', '#3d7ff0', M)
add('mod_cartridge', tm(parts.cartridge_shell(False).val().fuse(parts.cartridge_lid(False).val())), 'mod',
    'Battery cartridge (2S1P)', '#f08a24', M)
add('mod_adapter_R', tm(place(parts.side_adapter_outer('R').val(), 'R')), 'mod', 'Side adapter R', '#2f6fdf', M)
add('mod_adapter_L', tm(place(parts.side_adapter_outer('L').val(), 'L')), 'mod', 'Side adapter L', '#2f6fdf', M)

I = 'Approximate: Valve has not published Index strap CAD'
add('idx_strap', trimesh.load('/tmp/viewer/models/idx_strap.glb', force='mesh'), 'index', 'Index head strap (approximate)', '#c9a227', I, 20000,
    note='Arms, rear cradle and adjuster, placed from published dimensions. For position only')
add('idx_speakers', trimesh.load('/tmp/viewer/models/idx_speakers.glb', force='mesh'), 'index', 'Index BMR speakers (approximate)', '#c9a227', I, 20000,
    note='37.5 mm BMR drivers in about a 46 mm housing')
h = trimesh.load('/tmp/valveidx/IndexHardware/Headset/index_hmd_assembly.stl'); h.apply_translation(-h.bounds.mean(0))
add('index_hmd', h, 'indexref', 'Valve Index HMD front unit', '#7a7f86', 'Valve Index CAD (official, ValveSoftware/IndexHardware)', 80000, mode='index')
b = trimesh.load(os.path.join(HERE, '..', 'reference', 'beyondex', 'beyondex_connector.stl')); b.apply_translation(-b.bounds.mean(0) + [130, 0, 0])
add('beyondex_connector', b, 'indexref', 'Index strap-end connector (Project Beyondex)', '#c9a227', 'Project Beyondex (CC BY-NC-SA)', 20000, mode='index')

for n, l in [('side_adapter_outer_R', 'Side adapter, outer R'), ('side_adapter_outer_L', 'Side adapter, outer L'),
             ('side_adapter_inner', 'Side adapter, inner plate'), ('index_washer', 'Index washer'),
             ('rear_saddle', 'Rear module'), ('epod_lid_R', 'Wing lid R'), ('epod_lid_L', 'Wing lid L'),
             ('cartridge_shell', 'Cartridge shell'), ('cartridge_lid', 'Cartridge lid'), ('charging_dock', 'Desk charging dock'),
             ('coupon_socket', 'Coupon: socket'), ('coupon_band_clamp', 'Coupon: band clamp'), ('coupon_xt30', 'Coupon: XT30'),
             ('coupon_pod_profile', 'Coupon: pod profile'), ('coupon_cart_rail', 'Coupon: cartridge rail')]:
    add('part_' + n, trimesh.load(os.path.join(HERE, '..', 'exports', 'stl', n + '.stl')), 'part', l, '#2f6fdf', M, 40000, mode='part')

s = open(os.path.join(HERE, 'template.html')).read()
three = open('/tmp/three/package/build/three.min.js').read()
orb = open('/tmp/three/package/examples/js/controls/OrbitControls.js').read()
s = s.replace('@@THREE@@', f'<script>{three}</script>\n<script>{orb}</script>')
s = s.replace('@@MODELS@@', '<script type="application/json" id="models">' + json.dumps(man, separators=(',', ':')) + '</script>')
s = s.replace('@@LOW@@', '<script type="application/json" id="lowpoly">' + json.dumps(low, separators=(',', ':')) + '</script>')
open(os.path.join(HERE, 'index.html'), 'w').write(s)
print('MB', len(s) / 1e6)
