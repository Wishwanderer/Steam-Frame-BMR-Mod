import sys, json, numpy as np; sys.path.insert(0,'/home/user/Steam-Frame-BMR-Mod/cad')
import cadquery as cq, trimesh, parts, params as P
OUT='/tmp/viewer/models/'
def tm(shape,tol=0.15):
    cq.exporters.export(shape,'/tmp/_t.stl',tolerance=tol,angularTolerance=0.3); return trimesh.load('/tmp/_t.stl')
def dec(m,target):
    m.merge_vertices()
    if len(m.faces)>target:
        m=m.simplify_quadric_decimation(face_count=target)
    return m
manifest=[]
def save(name,m,group,label,color,src,target=60000,mode='assembly',note=''):
    m=dec(m,target); m.export(OUT+name+'.glb')
    manifest.append(dict(id=name,group=group,label=label,color=color,src=src,mode=mode,note=note,faces=int(len(m.faces)),
        size=[round(float(x),1) for x in m.extents]))
    print(name,len(m.faces))
V='Valve Steam Frame CAD (official)'
for n,l,t in [('front_ring','Front ring',90000),('rear_pod','Rear pod',60000),('bands','Fabric bands',20000),('cable','Strap cable',20000),
              ('lobes','Face lobes',30000),('anchor_front_L','Band anchor, front L',8000),('anchor_front_R','Band anchor, front R',8000),
              ('anchor_rear_L','Band anchor, rear L',3000),('anchor_rear_R','Band anchor, rear R',3000)]:
    save('frame_'+n,trimesh.load(f'/tmp/ref/{n}.stl'),'frame',l,'#9aa3ab',V,t)
save('frame_core',trimesh.load('/tmp/core/core.stl'),'frame','Core module (visor)','#5d656d',V,90000)
# project parts in assembly position
sad=parts.rear_saddle(print_orient=False).val()
z0=P.POD_BACK_Z-P.SADDLE_T-P.SADDLE_GAP-2.4
ox,oy,oz=parts.cartridge_dims(); dock_h=oy+2*P.CART_FLANGE+2*P.CLEARANCE+6
cart=parts.cartridge_shell().val().mirror("XY").translate(cq.Vector(0,P.SADDLE_Y0+dock_h/2,z0))
def place(shape,side):
    s=shape.rotate(cq.Vector(0,0,0),cq.Vector(0,1,0),90 if side=='R' else -90)
    return s.translate(cq.Vector(83.5 if side=='R' else -83.5,26.5,-45))
M='This project (printed ASA)'
save('mod_rear_saddle',tm(sad),'mod','Rear saddle + electronics pod','#2f6fdf',M)
save('mod_cartridge',tm(cart),'mod','Battery cartridge (2S1P)','#f08a24',M)
save('mod_adapter_R',tm(place(parts.side_adapter_outer('R').val(),'R')),'mod','Side adapter R','#2f6fdf',M)
save('mod_adapter_L',tm(place(parts.side_adapter_outer('L').val(),'L')),'mod','Side adapter L','#2f6fdf',M)
# Index strap: no official CAD exists -> approximate proxy
pts=[(-88,26,-50),(-90,5,-100),(-70,-30,-150),(-30,-48,-172),(0,-50,-176),(30,-48,-172),(70,-30,-150),(90,5,-100),(88,26,-50)]
path=cq.Workplane('XY').spline([cq.Vector(*p) for p in pts])
prof=cq.Workplane(cq.Plane(origin=pts[0],xDir=(0,0,1),normal=(0.04,-0.42,-1))).rect(4,22)
arm=prof.sweep(path,transition='round')
spk=[]
for sx in (-1,1):
    d=cq.Workplane('YZ').workplane(offset=sx*92 if sx>0 else -106).center(-12,-75).circle(23).extrude(14)
    link=cq.Workplane('XY').box(6,30,8).translate((sx*97,8,-72))
    spk.append(d.union(link))
I='Approximate: Valve has not published Index strap CAD'
save('idx_strap',tm(arm,0.3),'index','Index head strap (approximate)','#c9a227',I,20000,note='Proxy from published dimensions, for position only')
save('idx_speakers',tm(spk[0].union(spk[1]),0.3),'index','Index BMR speakers (approximate)','#c9a227',I,20000,note='37.5 mm BMR drivers in about a 46 mm housing')
# official Index HMD front (separate view)
h=trimesh.load('/tmp/valveidx/IndexHardware/Headset/index_hmd_assembly.stl'); h.apply_translation(-h.bounds.mean(0))
save('index_hmd',h,'indexref','Valve Index HMD front unit','#7a7f86','Valve Index CAD (official, ValveSoftware/IndexHardware)',80000,mode='index')
save('beyondex_connector',trimesh.load('/home/user/Steam-Frame-BMR-Mod/reference/beyondex/beyondex_connector.stl'),'indexref','Index strap-end connector (Project Beyondex)','#c9a227','Project Beyondex (CC BY-NC-SA)',20000,mode='index')
# individual printed parts, print orientation
for n,l in [('side_adapter_outer_R','Side adapter, outer R'),('side_adapter_outer_L','Side adapter, outer L'),('side_adapter_inner','Side adapter, inner plate'),
            ('index_washer','Index washer'),('rear_saddle','Rear saddle'),('epod_lid','Electronics pod lid'),('cartridge_shell','Cartridge shell'),
            ('cartridge_lid','Cartridge lid'),('charging_dock','Desk charging dock'),('coupon_socket','Coupon: socket'),('coupon_band_clamp','Coupon: band clamp'),
            ('coupon_xt30','Coupon: XT30'),('coupon_pod_profile','Coupon: pod profile')]:
    m=trimesh.load(f'/home/user/Steam-Frame-BMR-Mod/exports/stl/{n}.stl')
    save('part_'+n,m,'part',l,'#2f6fdf',M,40000,mode='part')
json.dump(manifest,open(OUT+'manifest.json','w'),indent=0)
