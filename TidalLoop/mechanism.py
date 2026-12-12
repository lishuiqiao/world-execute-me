"""Run with Blender -b --factory-startup -P mechanism.py. Closed parametric meshes.
The .blend and the packed triangle stream are generated from the very same mesh data."""
import bpy, numpy as np
from mathutils import Vector, Matrix
from math import sin,cos,pi,tau,radians
from pathlib import Path
import random
R=random.Random(42)
ROOT=Path(__file__).resolve().parent
bpy.ops.wm.read_factory_settings(use_empty=True)
scene=bpy.context.scene
scene.world=bpy.data.worlds.new("Ultramarine")
scene.world.color=(.008,.014,.04)
colors=['0a235a','2050b4','327edd','80dfff','e4f8ff','3268eb','67d9ff','14e6ef','2547bc','0c2049','beffff','31ffff','0daec9','e3f8ff','4c56b5','276389']
mats=[]
for i,h in enumerate(colors):
    m=bpy.data.materials.new(f'{i:02} ∙ {h}')
    rgb=tuple((a/255)**2.2 for a in bytes.fromhex(h))
    m.diffuse_color=(*rgb,1)
    m.metallic=.7 if i in (5,6) else .17;m.roughness=.33
    m.use_nodes=True
    node=m.node_tree.nodes.get("Principled BSDF")
    node.inputs['Base Color'].default_value=m.diffuse_color
    node.inputs['Metallic'].default_value=m.metallic
    if i in (10,11):
        node.inputs["Emission Color"].default_value=m.diffuse_color
        node.inputs["Emission Strength"].default_value=3
    mats.append(m)
groups={};verts=[];faces=[];materials=[]
def begin(n,label):
    global verts,faces,materials
    groups[n]=(label,[],[],[])
    _,verts,faces,materials=groups[n]
def mesh(v,f,m):
    start=len(verts);verts.extend(v)
    faces.extend([tuple(start+i for i in a) for a in f])
    materials.extend([m]*len(f))
def cyl(x,y,z,r,h,m,n=48,r2=None,a=0):
    r2=r if r2==None else r2
    v=[(x+q*cos(a+i*tau/n),y+q*sin(a+i*tau/n),z+j*h) for j,q in enumerate([r,r2]) for i in range(n)]
    mesh(v,[tuple(reversed(range(n))),tuple(range(n,2*n))]+[(i,(i+1)%n,(i+1)%n+n,i+n) for i in range(n)],m)
def box(x,y,z,w,d,h,m,a=0):
    v=[(x+cos(a)*i*w*.5-sin(a)*j*d*.5,y+sin(a)*i*w*.5+cos(a)*j*d*.5,z+k*h*.5) for k in (-1,1) for i,j in [(-1,-1),(1,-1),(1,1),(-1,1)]]
    mesh(v,[(0,3,2,1),(4,5,6,7),(0,1,5,4),(1,2,6,5),(2,3,7,6),(3,0,4,7)],m)
def polar(r,a,z,w,d,h,m):
    box(r*cos(a),r*sin(a),z,w,d,h,m,a)
def hoop(r,z,width,h,m,n=128,x=0,y=0):
    v=[];f=[]
    for i in range(n):
        a=i*tau/n
        for q,h0 in ((r-width/2,z-h/2),(r+width/2,z-h/2),(r+width/2,z+h/2),(r-width/2,z+h/2)):
            v.append((x+q*cos(a),y+q*sin(a),h0))
        for k in range(4):
            f.append((i*4+k,(i+1)%n*4+k,(i+1)%n*4+(k+1)%4,i*4+(k+1)%4))
    mesh(v,f,m)
def orb(x,y,z,r,m,n=20):
    v=[];f=[]
    for j in range(11):
        b=(j/10-.5)*pi
        for i in range(n):
            a=i/n*tau
            v.append((x+cos(a)*cos(b)*r,y+sin(a)*cos(b)*r,z+r*sin(b)))
            k=j*n+i;l=j*n+(i+1)%n
            if j<10:f.append((k,l,l+n,k+n))
    mesh(v,f,m)
def gear(x,y,r,z,m,n):
    hoop(r,z,.1*r,.15*r,m,72,x,y)
    hoop(r*.85,z,.03*r,.1*r,6,72,x,y)
    cyl(x,y,z-r*.11,r*.25,r*.22,1,24)
    cyl(x,y,z+r*.11,r*.15,r*.08,6,24)
    for i in range(n):
        a=i*tau/n
        box(x+r*1.06*cos(a),y+r*1.06*sin(a),z,.14*r,2.86*r/n,r*.126,m,a)
    for i in range(6):
        a=i*pi/3
        box(x+.55*r*cos(a),y+.55*r*sin(a),z,.82*r,r*.093,r*.08,m,a)

def strut(a,b,r,m,n=6):
    # Predetermined tangent frame for rigid struts. Only closed triangles are packed.
    a=Vector(a);b=Vector(b)
    T=(b-a).normalized();N=T.orthogonal().normalized();B=T.cross(N)
    v=[]
    for p in (a,b):
        for j in range(n):
            th=tau*j/n
            v.append(tuple(p+r*(cos(th)*N+sin(th)*B)))
    mesh(v,[tuple(reversed(range(n))),tuple(range(n,2*n))]+[(i,(i+1)%n,(i+1)%n+n,i+n) for i in range(n)],m)
def rad(r,a,z):return (r*cos(a),r*sin(a),z)
def cable(keys,r,m,n=6):
    for a,b in zip(keys,keys[1:]):strut(a,b,r,m,n)
def jewel(x,y,z,r,h,m):
    cyl(x,y,z-h*.68,.001,.68*h,m,7,r)
    cyl(x,y,z,r,h*.32,6,7,r*.32)
def colonnade(r,z,n,h,w,m):
    for j in range(n):
        a=tau*j/n
        cyl(r*cos(a),r*sin(a),z,w,h,m,7)
        cyl(r*cos(a),r*sin(a),z-.017,w*1.61,.053,6,7,w)
        polar(r,a,z+h,w*3,w*2.9,w*1.67,10)
    hoop(r,z+h,w*1.45,w*1.14,5,n*4)

begin(0,'01  ·  Littoral  /  floating island')
# Nested hull and glass sounding rods
for z,r,h,m,rt in [(-1.68,.22,1.35,1,2.8),(-.37,2.82,.25,5,2.95),(-.17,3.14,.23,0,3.18),(.06,3.22,.06,6,3.22),(.12,3.18,.18,2,3),(.3,3,.07,4,3),(.37,2.96,.07,1,2.95)]:
    cyl(0,0,z,r,h,m,72,rt)
for i in range(96):
    a=i*tau/96;h=R.uniform(.1,1.6)
    polar(2.65,a,-h*.5-.2,.135,.086,h,3 if i%5 else 5)
    polar(2.65,a,-h-.19,.14,.09,.076,11)
    polar(3.16,a,-.02,.1,.13,.09,10 if i%4==0 else 2)
    if i%4==0:cyl(2.93*cos(a),2.93*sin(a),.39,.034,.35,5,7)
for r in [1.4,1.75,2.85,2.93]:
    hoop(r,.451,.027,.024,6)
hoop(2.93,.74,.047,.044,6)
for i in range(24):polar(1.45,tau*i/24,.493,.26,.28,.08,2)
# cottages, retaining wall and windows on the miniature archipelago
for i in range(15):
    a=tau*i/15+.04
    if i in [3,7,10,11,12]:continue
    h=R.uniform(.32,.71);r=2.17+R.uniform(-.22,.15)
    polar(r,a,.44+h/2,.5,.54,h,R.choice((4,13,3)))
    cyl(r*cos(a),r*sin(a),.44+h,.48,.28,R.choice((7,1,12)),4,.05,a+pi/4)
    for dr in [.245,-.245]:
        polar(r+dr,a,.48+h*.55,.045,.19,.23,0)
        polar(r+dr*1.06,a,.48+h*.55,.045,.126,.17,10)
    cyl((r+.14)*cos(a),(r+.14)*sin(a),.44+h,.045,.28,0,8)
for i in range(64):
    a=R.random()*tau;r=2.64+.23*R.random()
    if abs(sin(a+1.47))<.22:continue
    height=R.uniform(.13,.51)
    cyl(r*cos(a),r*sin(a),.44,.085,height,R.choice([1,12,2]),6,.002)

# Suspension cables are catenary approximations over short spans.
from math import cosh
for j in range(24):
    a=tau*j/24
    keys=[rad(2.94,a+tau*x/24,.749+.34*(cosh(.92*(x-.5))-1.11)) for x in np.linspace(0.,1.,7)]
    cable(keys,.011,6,5)
    if j%2==0:
        polar(3.062,a,.597,.164,.117,.053,1)
        cyl(3.12*cos(a),3.12*sin(a),.535,.021,.499,5,6)
        jewel(*rad(3.12,a,1.016),.059,.115,10)
        strut(rad(3.16,a,.12),rad(3.54,a,-.427),.034,6)
        jewel(*rad(3.54,a,-.483),.099,.27,3)
for j in range(32):
    a=tau*j/32;d=-.63-.19*sin(3*a)
    strut(rad(2.75,a,-.317),rad(1.56,a-.4,-1.03),.016,6)
    h=.6+.59*sin(6*a+.836)**2
    cyl(1.65*cos(a),1.65*sin(a),d-h,.028,h,1,6)
    jewel(*rad(1.65,a,d-h),.057,.188,11)
for z,r in ((-.47,2.49),(-.84,1.878),(-1.2,1.14),(-1.52,.52)):
    hoop(r,z,.088,.028,6,78)
for j in range(12):
    a=tau*j/12
    for k in range(6):
        polar(1.44+.124*k,a,.473,.08,.064,.027,6 if k<5 else 11)

begin(1,'02  ·  Lighthouse  /  ceramic and brass')
for z,r,h,rr,m in [(.43,1.18,.18,1.1,0),(.6,1.07,.16,1.03,6),(.76,1,.56,.94,13),(1.32,.94,.45,.88,2),(1.77,.88,.77,.79,13),(2.54,.79,.45,.74,2),(2.99,.74,.73,.65,13),(3.72,.65,.47,.6,2),(4.19,.61,.19,.79,9),(4.38,.87,.12,.87,5),(4.5,.87,.07,.87,6),(4.57,.56,.13,.56,0),(5.43,.59,.09,.59,5),(5.52,.78,.37,.09,1),(5.89,.14,.09,.14,6),(5.98,.031,.61,.016,5)]:
    cyl(0,0,z,r,h,m,48,rr)
for i in range(16):
    a=tau*i/16
    polar(.83,a,4.74,.031,.031,.4,5)
    if i%2==0:polar(.53,a,5.06,.065,.065,.83,0)
for r,z in ((.83,4.94),(.83,4.76),(.57,4.72),(.7,5.56)):hoop(r,z,.037,.04,6)
for j in range(3):
    for i in range(4):
        a=i*pi/2
        r=.94-j*.14;z=1+j*1.175
        polar(r,a,z,.072,.28,.42,0)
        polar(r+.04,a,z,.08,.18,.32,10)
        polar(r+.09,a,z,.026,.2,.034,1)
        polar(r+.09,a,z,.023,.02,.31,1)
orb(0,0,5.05,.375,10,32);orb(0,0,6.56,.09,10)

# Three depths of recessed machine turning, a spiral stair and rotating
# rings around a stepped Fresnel lens. Small dimensions remain below the roof.
for a0,z0,h,r in ((.72,1.315,.028,.963),(1.01,1.762,.03,.912),(.77,2.535,.03,.809),(1.,2.998,.03,.775),(1.,3.717,.031,.683),(1.,4.178,.041,.643)):
    hoop(r,z0,.051,h,5,72)
    hoop(r+.009,z0+.061,.012,.014,6,72)
for j in range(28):
    az=tau*j/28
    if not j%2:
        strut(rad(.67,az,3.93),rad(.84,az,4.375),.018,6)
        strut(rad(.71,az,4.20),rad(.849,az,4.375),.012,5)
    strut(rad(.766,az,5.525),rad(.104,az,5.883),.015,6)
for j in range(13):
    a=(j-6)/6
    z=5.051+.052*j-.312
    r=.366+.085*(1-a*a)
    hoop(r,z,.061,.018,3 if j%3 else 10,48)
for z,w,m in ((5.482,.59,11),(5.511,.747,6),(5.591,.687,5),(5.64,.589,6),(5.79,.293,6)):
    hoop(w,z,.038,.033,m,54)
rail=[]
lower=[]
for j in range(73):
    t0=j/72
    a=-pi*.28+tau*1.46*t0
    z=.58+3.75*t0;r=1.085-.30*t0
    polar(r+.017,a,z,.384,.162,.023,5 if j%4 else 6)
    if j%3==0:
        cyl((r+.195)*cos(a),(r+.195)*sin(a),z,.014,.228,6,6)
        rail.append(rad(r+.195,a,z+.228))
    if j%2==0:lower.append(rad(r+.14,a,z-.014))
cable(rail,.012,6);cable(lower,.016,5)
for z,r in ((5.988,.163),(6.122,.093),(6.243,.072)):
    hoop(r,z,.036,.052,6,24)
for j in range(8):
    a=tau*j/8
    x,y,z=rad(.825,a,4.958)
    cyl(x,y,z,.032,.07,3,7,.014)
    jewel(x,y,z+.086,.038,.084,10)

begin(2,'03  ·  Wind vane')
box(.24,0,6.32,.54,.05,.19,7)
box(.58,0,6.38,.17,.04,.09,7)
for n,r in enumerate((3.91,4.47,4.96)):
    begin(3+n,f'0{4+n}  ·  Orrery   {n+1}')
    hoop(r,0,.111,.085,5)
    hoop(r+.072,0,.026,.046,10 if n==1 else 6)
    hoop(r-.19,0,.019,.023,6 if n!=2 else 11)
    for i in range(120):
        a=tau*i/120
        polar(r-.1,a,.005,.21 if i%5==0 else .092,.052 if i%5==0 else .023,.051,6)
        if i%30==0:
            orb(r*cos(a),r*sin(a),0,.155+.055*n,[7,3,10][n])
            hoop(.327,0,.032,.04,6,32,r*cos(a),r*sin(a))
    orb(r,0,0,.33+.08*n,[3,7,11][n],28)

    # Slender lattice work and a secondary epicycle enclosed by each meridian.
    for j in range(36):
        a=tau*j/36
        strut(rad(r+.072,a,0),rad(r+.28,a+.051,0.),.011,6)
        if j%3==0:
            polar(r+.3,a,.0,.073,.054,.089,10)
            polar(r+.387,a,.0,.114,.032,.041,3)
    hoop(r+.276,0,.019,.026,6,132)
    hoop(.515+.074*n,0,.024,.036,6,52,r,0)
    for j in range(3):
        a=tau*j/3
        orb(r+(.515+.074*n)*cos(a),(.515+.074*n)*sin(a),0,.051,11,8)

begin(6,'07  ·  Astronomical dial')
for i in range(72):
    a=tau*i/72
    polar(3.25,a,0,.4,.105,.1,5)
    if i%6==0:polar(3.56,a,0,.36,.14,.075,6)
hoop(3.25,0,.15,.155,1)
hoop(3.01,0,.083,.056,11)
begin(7,'08  ·  Parallel gears')
gear(0,0,3.69,0,5,72)
for j in range(36):
    a=tau*j/36
    polar(3.04,a,.27,.076,.048,.069,10 if j%3==0 else 6)
    strut(rad(3.511,a,-.217),rad(1.31,a+.57,-.236),.039,6,6)
for z in (-.19,.178):
    hoop(1.42,z,.166,.066,6)
    hoop(2.318,z,.044,.049,5)
    hoop(2.54,z,.036,.047,6)
for j in range(24):polar(1.19,j*tau/24,.236,.17,.116,.64,5)
begin(8,'09  ·  Escapement')
gear(0,0,1.23,0,2,24)
begin(9,'10  ·  Satellites')
for i in range(14):
    a=i*tau/14;r=R.uniform(4,7)
    x,y=r*cos(a),r*sin(a);z=R.uniform(-.4,2)
    q=R.uniform(.24,.62)
    cyl(x,y,z-q*1.7,.01,q*1.65,1,7,q)
    cyl(x,y,z-.05,q,.09,6,7)
    cyl(x,y,z+.04,q,.17,2,7,.8*q)
    cyl(x,y,z+.15,.05,.63,4,8)
    orb(x,y,z+.79,.082,10,10)
    hoop(q*.78,z+.12,.021,.031,6,25,x,y)
    hoop(q*.64,z-.19,.031,.045,3,24,x,y)
    for k in range(3):
        b=tau*k/3
        jewel(x+.733*q*cos(b),y+.733*q*sin(b),z-.068,q*.065,q*.64,11)
    for j in range(9):
        angle=j*2.4; rr=q*.65
        cyl(x+rr*cos(angle),y+rr*sin(angle),z+.2,.055,R.uniform(.07,.49),R.choice([3,12,6]),6,0)

# one span per call to EXECUTION, filled with luminous traces
for j in range(12):
    begin(10+j,f'Memory   {j+1:02}')
    for i in range(7):
        y=i*.384;w=1.45+.08*R.random()
        box(0,y,0,w,.36,.055,[1,2,12][(i+j)%3])
        for sign in [-1,1]:
            box(sign*(w*.5+.08),y,.01,.051,.34,.09,10 if i%3==0 else 6)
            box(sign*(w*.5-.075),y,.04,.015,.21,.018,11)
            box(sign*(w*.5+.18),y,-.18,.05,.13,R.uniform(.04,.55),[1,2,3][i%3])
        for k in range(4):
            left=-.56+.02*k
            while left<.36:
                r=R.uniform(.04,.25)
                box(left+r/2,y-.113+k*.068,.036,r,.025,.012,R.choice([3,10,11,4]))
                left+=r+.05
    for sign in (-1,1):
        cyl(sign*.92,0,-.15,.034,.64,5,8)
        orb(sign*.92,0,.49,.059,10,8)

    # The route visible inside the mechanism uses the same double ribs as
    # the large-scale graphic bridge. A separate arch is born on each command.
    for layer in (0,1):
        nodes=[]
        for k in range(23):
            a=k*pi/22
            nodes.append((cos(a)*(1.012+.132*layer),1.648+.11*layer+.211*sin(j*1.977+.47*layer)*sin(a),
                          -.016+(.15*layer)+(1.56+.37*cos(2.12*j)+.19*layer)*sin(a)**.72))
        cable(nodes,.024 if layer==0 else .012,6 if layer==0 else 11,5)
        if layer==0:jewel(*nodes[11],.069,.224,10)
    for side in (-1,1):
        cable([(side*.886,2.68*i/8,.39-.284*sin(pi*i/8)) for i in range(9)],.014,6)
        strut((side*.89,0,-.39),(side*.89,1.28,-.19),.018,3)

# Assemble, keyframe, export the exact triangulation Blender computed.
def rest(i):
    if i in [3,4,5]:return (0,0,2.6)
    if i==6:return (0,0,.24)
    if i==7:return (0,0,-.58)
    if i==8:return (5.18,0,-.58)
    if i>=10:return (1.3*sin((i-10)*.64),-34.6+2.69*(i-10),.5)
    return (0,0,0)
objects=[];pack={}
for idx,(label,v,f,m) in groups.items():
    meshdata=bpy.data.meshes.new(label)
    meshdata.from_pydata(v,[],f);meshdata.update()
    for mat in mats:meshdata.materials.append(mat)
    meshdata.polygons.foreach_set('material_index',np.array(m,dtype=np.int32))
    meshdata.calc_loop_triangles()
    obj=bpy.data.objects.new(label,meshdata)
    scene.collection.objects.link(obj);objects.append(obj)
    obj.location=rest(idx)
    obj['tidal_index']=idx
    if idx in [3,4,5]:obj.rotation_euler.x=[1.19,.72,1.64][idx-3]
    if idx in [2,3,4,5,6,7,8,9]:
        i=idx-2
        obj.rotation_euler.z=i*.78;obj.keyframe_insert('rotation_euler',frame=1)
        obj.rotation_euler.z+=tau*[3,1,-1,2,-1,1,-3,1][i]
        obj.keyframe_insert('rotation_euler',frame=601)
        for fc in obj.animation_data.action.fcurves:
            for key in fc.keyframe_points:key.interpolation='LINEAR'
    ts=meshdata.loop_triangles
    inds=np.empty(len(ts)*3,np.int32);ts.foreach_get('vertices',inds)
    ns=np.empty(len(ts)*3,np.float32);ts.foreach_get('normal',ns)
    pos=np.asarray(v,dtype='f')[inds]
    col=np.array([tri.material_index for tri in ts],dtype='f')
    pack[str(idx)]=np.concatenate([pos,np.repeat(ns.reshape((-1,3)),3,0),np.repeat(col,3).reshape((-1,1))],axis=1)
pack['palette']=np.array([list(bytes.fromhex(c)) for c in colors],dtype='f')/255
np.savez_compressed(str(ROOT/'orrery.npz'),**pack)
bpy.ops.object.camera_add(location=(9,-15,8))
cam=bpy.context.object
cam.rotation_euler=(Vector((0,0,2.1))-cam.location).to_track_quat('-Z','Y').to_euler()
cam.data.lens=42;scene.camera=cam
bpy.ops.object.light_add(type='SUN',location=(6,-6,10));sun=bpy.context.object
sun.rotation_euler=(.55,.36,-.3);sun.data.energy=3
bpy.ops.object.light_add(type='AREA',location=(-4,-5,9))
key=bpy.context.object;key.data.energy=850;key.data.shape='DISK';key.data.size=6
scene.render.fps=60;scene.frame_end=600
scene.render.resolution_x=1920;scene.render.resolution_y=1080;scene.frame_set(1)
for ar in bpy.context.screen.areas:
    if ar.type=='VIEW_3D':
        ar.spaces.active.region_3d.view_perspective='CAMERA'
        ar.spaces.active.overlay.show_overlays=False
        ar.spaces.active.shading.color_type='MATERIAL'
bpy.context.preferences.filepaths.save_version=0
bpy.ops.wm.save_as_mainfile(filepath=str(ROOT/'Tide.blend'))
print('Baked triangles',sum(len(v)//3 for k,v in pack.items() if k!='palette'))
