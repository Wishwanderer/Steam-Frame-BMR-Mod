import numpy as np, trimesh, json
from scipy.interpolate import CubicSpline
pts=np.array([(-88,26,-50),(-94,2,-95),(-82,-30,-140),(-50,-52,-172),(0,-60,-184),(50,-52,-172),(82,-30,-140),(94,2,-95),(88,26,-50)],float)
t=np.linspace(0,1,len(pts)); cs=CubicSpline(t,pts); u=np.linspace(0,1,160)
P=cs(u); T=cs(u,1); T/=np.linalg.norm(T,axis=1)[:,None]
C=np.array([0,-15,-100.]); N=P-C; N-=(N*T).sum(1)[:,None]*T; N/=np.linalg.norm(N,axis=1)[:,None]
W=np.cross(T,N); W/=np.linalg.norm(W,axis=1)[:,None]
w=np.where(np.abs(u-0.5)<0.18,30,22)/2; th=2.5
corn=[(+1,+1),(-1,+1),(-1,-1),(+1,-1)]
V=[]
for i in range(len(u)):
    for a,b in corn: V.append(P[i]+a*w[i]*W[i]+b*th*N[i])
V=np.array(V); F=[]
n=len(u)
for i in range(n-1):
    for k in range(4):
        a=i*4+k;b=i*4+(k+1)%4;c=(i+1)*4+(k+1)%4;d=(i+1)*4+k
        F+= [[a,b,c],[a,c,d]]
F+=[[0,2,1],[0,3,2],[(n-1)*4,(n-1)*4+1,(n-1)*4+2],[(n-1)*4,(n-1)*4+2,(n-1)*4+3]]
m=trimesh.Trimesh(V,np.array(F)); m.fix_normals()
# rear cradle pad + adjust knob
pad=trimesh.creation.box((110,50,14)); pad.apply_translation((0,-56,-177))
knob=trimesh.creation.cylinder(radius=14,height=12,sections=48); knob.apply_transform(trimesh.transformations.rotation_matrix(np.pi/2,[1,0,0])); knob.apply_translation((0,-56,-190))
strap=trimesh.util.concatenate([m,pad,knob]); strap.export('/tmp/viewer/models/idx_strap.glb')
spk=[]
for sx in (-1,1):
    c=trimesh.creation.cylinder(radius=23,height=14,sections=64); c.apply_transform(trimesh.transformations.rotation_matrix(np.pi/2,[0,1,0])); c.apply_translation((sx*99,-12,-75))
    l=trimesh.creation.box((6,8,34)); l.apply_translation((sx*97,6,-62))
    spk+= [c,l]
s=trimesh.util.concatenate(spk); s.export('/tmp/viewer/models/idx_speakers.glb')
b=trimesh.load('/home/user/Steam-Frame-BMR-Mod/reference/beyondex/beyondex_connector.stl'); print(b.bounds)
man=json.load(open('/tmp/viewer/models/manifest.json'))
for e in man:
    if e['id']=='idx_strap': e['size']=[round(float(x),1) for x in strap.extents]; e['note']='Arms, rear cradle and adjuster, placed from published dimensions. For position only'
    if e['id']=='idx_speakers': e['size']=[round(float(x),1) for x in s.extents]
json.dump(man,open('/tmp/viewer/models/manifest.json','w'),indent=0)
print(strap.extents,s.extents)
