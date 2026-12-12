"""TIDAL LOOP / VIII. Light sheets of the last reply. Blender 4.5, Cycles.
Run in background with --python umbra.py -- proof | film | model.
Units G=M=c=1. The observed surface is an anamorphosis for one viewing direction.
A physical source disk and several null orbits are in the Study collection.
"""
import bpy, os, sys, math, time
from pathlib import Path
import numpy as np
from math import pi,cos,sin
root=Path(__file__).resolve().parent
output=Path(os.environ.get('TIDE_CACHE',root/'cache'))/'bending'
output.mkdir(parents=True,exist_ok=True)
job=sys.argv[-1]
bpy.ops.wm.read_factory_settings(use_empty=True)
sc=bpy.context.scene
sc.name='VIII   /   No reply'
sc.render.engine='CYCLES'
pref=bpy.context.preferences.addons['cycles'].preferences
for mode in ['OPTIX','CUDA','HIP']:
    try:
        pref.compute_device_type=mode
        pref.refresh_devices()
        for it in pref.devices:it.use=it.type==mode
        if any(it.use for it in pref.devices):
            sc.cycles.device='GPU'
            break
    except TypeError:pass
sc.render.use_persistent_data=True
sc.cycles.samples=4
sc.cycles.use_denoising=False
sc.cycles.use_adaptive_sampling=False
sc.cycles.max_bounces=0
sc.cycles.filter_width=1.25
sc.view_settings.view_transform='Standard'
sc.render.resolution_percentage=100
sc.render.resolution_x=1920
sc.render.resolution_y=1080
sc.render.image_settings.file_format='PNG'
sc.render.image_settings.color_mode='RGB'
sc.render.image_settings.compression=9
sc.render.fps=60
sc.frame_start=1;sc.frame_end=301 # 113.40 ... 118.40
sc.render.filepath=str(output/'ray-')
sc.world=bpy.data.worlds.new('No scattered light')
sc.world.color=(0,0,0)
sc.render.film_transparent=False
sc['Metric']='Schwarzschild | G = M = c = 1 | thin emitting disk | no time delay'
sc['Disk']='6 M to 34 M | 6 deg above orbital plane'
sc['Plate']='Orthographic observer at infinity. Ray sheets encoded as apparent 3D surfaces.'
def collection(name):
    o=bpy.data.collections.new(name);sc.collection.children.link(o);return o
light=collection('01    /    Lensed surfaces · camera view')
lab=collection('02    /    Source geometry + null orbits · solo to study')
lab.hide_render=True
def mesh(name,V,F,group=light):
    m=bpy.data.meshes.new(name)
    m.from_pydata(V.tolist(),[],F.tolist());m.update()
    ob=bpy.data.objects.new(name,m);group.objects.link(ob);return ob
def attr(ob,name,data):
    a=ob.data.attributes.new(name,'FLOAT','POINT')
    a.data.foreach_set('value',np.ascontiguousarray(data,dtype='f').ravel())
def grid(n,m):
    ids=np.arange(n*m).reshape(n,m)
    a=ids[:-1,:-1].flatten()
    return np.column_stack([a,a+1,a+1+m,a+m])
# Solve u=1/r, u'' + u = 3u² along rays launched at infinity.
# Store a dense impact-parameter atlas around b_crit to resolve higher-order images.
bc=3*math.sqrt(3)
b=np.unique(np.r_[np.linspace(.1,40,6461),bc+np.geomspace(1e-7,2,2020),bc-np.geomspace(1e-7,2,2020)])
step=pi/960
u=np.zeros_like(b);v=1/b
table=[u.copy()]
def acc(q):return q*(3*q-1)
for _ in range(3*960):
    k1=acc(u);k2=acc(u+step*v*.5);k3=acc(u+step*.5*(v+step*k1*.5));k4=acc(u+step*(v+step*k2*.5))
    y=u+step*(v+step*(k1+k2+k3)/6)
    v=v+(step/6)*(k1+2*k2+2*k3+k4)
    v=np.where((y>=.5)|(y<=0),0,v)
    u=np.clip(y,0,.5)
    table.append(u.astype('f'))
table=np.array(table,dtype='f')
print('Impact atlas',table.shape,flush=True)
# A flowing plasma in intrinsic orbital coordinates. Innermost gas moves fastest.
mat=bpy.data.materials.new('Signal   /   azimuthal shear + relativistic shift')
mat.use_nodes=True
nodes=mat.node_tree.nodes;nodes.clear()
def node(kind,label):
    n=nodes.new('ShaderNode'+kind);n.label=label;return n
def plug(n,key,a):
    if isinstance(a,bpy.types.NodeSocket):mat.node_tree.links.new(a,n.inputs[key])
    else:n.inputs[key].default_value=a
def op(kind,x,y=0):
    n=node('Math',kind.lower());n.operation=kind
    plug(n,0,x);plug(n,1,y);return n.outputs[0]
def add(x,y):return op('ADD',x,y)
def mul(x,y):return op('MULTIPLY',x,y)
def powr(x,y):return op('POWER',x,y)
def vec(x,y,z):
    n=node('CombineXYZ','orbital coordinates');plug(n,0,x);plug(n,1,y);plug(n,2,z);return n.outputs[0]
def field(key):
    n=node('Attribute',key);n.attribute_name=key;return n.outputs['Fac']
def noise(q,scale,detail,rough=.58):
    n=node('TexNoise','radial structure')
    for k,p in [('Vector',q),('Scale',scale),('Detail',detail),('Roughness',rough)]:plug(n,k,p)
    return n.outputs[0]
radius=field('radius');phase=field('azimuth');shift=field('transfer')
clock=node('Value','proper pattern phase · scaled for dramatic time')
for fr,val in [(1,0),(301,74)]:
    clock.outputs[0].default_value=val
    clock.outputs[0].keyframe_insert(data_path='default_value',frame=fr)
az=add(phase,mul(clock.outputs[0],mul(powr(radius,-1.5),-1)))
co=op('COSINE',az);si=op('SINE',az)
base=noise(vec(mul(co,2.4),mul(si,2.4),mul(radius,.57)),1.,5.)
ripple=add(radius,mul(base,.79))
fil=noise(vec(mul(co,2.3),mul(si,2.3),mul(ripple,4.5)),1.,5,.65)
wisps=noise(vec(mul(co,6.2),mul(si,6.2),mul(ripple,12.7)),1,4)
gas=add(mul(wisps,.27),add(mul(fil,.51),mul(base,.22)))
depth=mul(shift,add(.025,mul(powr(gas,5.4),42)))
# Cold blackbody-inspired transfer, graded exclusively with cobalt and cyan.
rgb=vec(mul(powr(depth,2.16),.117),mul(powr(depth,1.27),.68),mul(powr(depth,.84),1.34))
emit=node('Emission','optically thick luminous disk')
plug(emit,0,rgb)
out=node('OutputMaterial','to observer')
plug(out,0,emit.outputs[0])
by={}
def layout(n,column=0):
    if n in by and by[n]>=column:return
    by[n]=column
    for i in n.inputs:
        for l in i.links:layout(l.from_node,column+1)
layout(out)
for col in set(by.values()):
    y=0
    for n,l in by.items():
        if l!=col:continue
        n.location=(-col*216,y);y-=470 if n.type=='TEX_NOISE' else 220
e=math.radians(6)
for j,(nt,nr) in enumerate([(825,159),(563,93),(415,45)]):
    # Look up impact parameters that reach each annulus on crossings 0, 1 and 2.
    a=np.linspace(-pi,pi,nt)[:,None]
    r=np.broadcast_to(6+28*np.linspace(0,1,nr)[None,:]**1.62,(nt,nr))
    chi=np.arctan2(sin(e),-np.sin(a)*cos(e))+pi*j
    B=np.empty_like(r)
    for i,x in enumerate((chi/step).ravel()):
        k=int(x);alpha=x-k
        row=table[k]*(1-alpha)+table[k+1]*alpha
        B[i]=np.interp(1/r[i],row[::-1],b[::-1])
    X=B*np.cos(a);Y=B*np.sin(a)
    # Apparent depth is monotonic with crossing number, as in a first-hit integrator.
    Z=-chi*1.22+.047*r*np.cos(chi)
    phi=np.arctan2(-cos(e)*np.cos(chi)+sin(e)*np.sin(a)*np.sin(chi),np.cos(a)*np.sin(chi))
    phi=np.broadcast_to(np.unwrap(phi,axis=0),r.shape)
    ob=mesh(['I. Near face + crown','II. Returning image','III. Photon arc'][j],np.stack((X,Y,Z),2).reshape(-1,3),grid(nt,nr))
    ob.data.materials.append(mat)
    # g = nu_obs / nu_emit for prograde circular motion. Compress dynamic range in display space.
    g=np.sqrt(1-3/r)/(1+X*cos(e)*r**(-1.5))
    fall=(6/r)**2.75*(1-np.clip((r-22)/12,0,1)**2)**2
    rim=.16+.84*(1-np.exp(-2.4*(r-6)))
    transfer=(1.19*g)**2.3*fall*rim*[1.56,1.71,1.58][j]
    for key,val in [('radius',r),('azimuth',phi),('transfer',transfer),('frequency_ratio',g)]:attr(ob,key,val)
    print(ob.name,'b extent',B.min(),B.max(),flush=True)
def curve(name,points,group,radius=.013,cyclic=False):
    cr=bpy.data.curves.new(name,'CURVE');cr.dimensions='3D';cr.bevel_depth=radius;cr.bevel_resolution=1
    s=cr.splines.new('POLY');s.points.add(len(points)-1)
    s.points.foreach_set('co',np.column_stack([points,np.ones(len(points))]).astype('f').ravel());s.use_cyclic_u=cyclic
    ob=bpy.data.objects.new(name,cr);group.objects.link(ob);return ob
phi=np.arange(1024)*2*pi/1024
def ring(r,z):return np.array([r*np.cos(phi),r*np.sin(phi),np.full_like(phi,z)]).T
o=curve('Critical curve · b = sqrt(27)',ring(bc,-11.2),light,.014,True)
glow=bpy.data.materials.new('Blue shift · rim');glow.use_nodes=True
ns=glow.node_tree.nodes
n=ns.new('ShaderNodeEmission');n.inputs[0].default_value=(.24,.79,1,1);n.inputs[1].default_value=1.28
glow.node_tree.links.new(n.outputs[0],ns.get('Material Output').inputs[0])
o.data.materials.append(glow)
for r in (3,6,8,10,14,20,26,34):curve(f'Radius {r} M',ring(r,0),lab,.02,True)
for q in (4.5,5.05,5.19,5.197,5.25,5.4,6.3,9.1,13.4):
    i=np.argmin(abs(b-q));sel=(table[:,i]>1/35)&(table[:,i]<.5)
    theta=np.arange(len(sel))[sel]*step
    curve('Orbit %.4f'%q,np.array([np.cos(theta),np.sin(theta),0*theta]).T/table[sel,i,None],lab,.031).data.materials.append(glow)
bpy.ops.mesh.primitive_uv_sphere_add(radius=2,segments=72,ring_count=48)
o=bpy.context.object;o.name='Event horizon · 2 M'
sc.collection.objects.unlink(o);lab.objects.link(o);lab.hide_viewport=True
cam=bpy.data.cameras.new('Infinity   /   optical axis')
cam.type='ORTHO';cam.clip_end=150
camera=bpy.data.objects.new('Witness',cam);light.objects.link(camera);sc.camera=camera
camera.location=(0,0,48)
for fr,width,roll in [(1,138.,-19),(69,75.,-13),(138,56.6,-9),(201,48.6,-5.2),(244,42.9,1.3),(280,25.6,7.2),(301,14.5,11.8)]:
    cam.ortho_scale=width;cam.keyframe_insert(data_path='ortho_scale',frame=fr)
    camera.rotation_euler[2]=math.radians(roll);camera.keyframe_insert(data_path='rotation_euler',frame=fr)
for f,name in [(1,'First dropped packet'),(144,'No reply'),(194,'Draft'),(260,'Last pixel')]:sc.timeline_markers.new(name,frame=f)
for act in bpy.data.actions:
    for fc in act.fcurves:
        for key in fc.keyframe_points:
            key.handle_left_type=key.handle_right_type='AUTO_CLAMPED'
            if 'default_value' in fc.data_path:key.interpolation='LINEAR'
sc.frame_set(176)
for area in bpy.context.screen.areas:
    if area.type=='VIEW_3D':
        space=area.spaces.active;space.region_3d.view_perspective='CAMERA'
        space.overlay.show_overlays=False;space.region_3d.view_camera_zoom=13
sc.render.use_overwrite=True
if job=='proof':
    sc.render.filepath=str(output/'proof.png');bpy.ops.render.render(write_still=True)
else:
    bpy.context.preferences.filepaths.save_version=0
    bpy.ops.wm.save_as_mainfile(filepath=str(root/'NoReply.blend'),compress=True)
    if job=='film':
        angles=[]
        for i in range(1,302):
            sc.frame_set(i);angles.append((1920*bc/cam.ortho_scale,camera.rotation_euler[2]))
        np.save(output/'camera.npy',angles)
        bpy.ops.render.render(animation=True)
