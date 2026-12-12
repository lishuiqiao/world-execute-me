"""GPU pen plotter. Blender meshes, manually drawn vector studies, ODE paths.
All textures are transient calculation buffers. No stock or reference pixels."""
from motifs import *
from score import ROOT,CACHE,lines,BEAT
from pathlib import Path
import numpy as np,moderngl as gl
from bisect import bisect_right
from PIL import Image
import time
N=512*128
def sources():
    # generate all point sets deterministically
    rng=np.random.default_rng(918)
    out={}
    parts=np.load(ROOT/'orrery.npz')
    def cloud(m):
        tris=m[:,:3].reshape(-1,3,3)
        A,B,C=tris[:,0],tris[:,1],tris[:,2]
        dist=np.linalg.norm(np.cross(B-A,C-A),axis=1)
        pick=rng.choice(len(dist),N,p=(dist/dist.sum()).astype('f'))
        b=tris[pick];q=rng.random((N,1));s=np.sqrt(rng.random((N,1)))
        s[:N//2]=1
        pts=b[:,0]*(1-s)+b[:,1]*q*s+b[:,2]*(1-q)*s
        return pts
    for key,indices in [('beacon',[0,1,2,6]),('brass',[7]),('tiny',[9])]:
        v=cloud(np.concatenate([parts[str(k)] for k in indices]))
        v[:,2]-=2.25 if key=='beacon' else .1
        out[key]=np.column_stack([v/(4.54 if key!='tiny' else 6.8),np.ones(N)])
    # order projected traces by angle so emitting the same points in stages is possible
    for name in ('she','bow','egg','tomato','tabby','whale','eyes'):
        img=sk.Surface(1080,1080);u=Ink(img.getCanvas());u.c.clear(0)
        if name=='she':girl(u,Pose(525,530,1,head=-7,left=42,right=78))
        elif name=='eyes':girl(u,Pose(530,2202,5.02,head=2))
        else:
            with u.at(540,540,{'bow':12,'egg':3,'tomato':3,'tabby':2.2,'whale':13}[name]):
                if name=='bow':bow(u,True)
                else:{'egg':aubergine,'tomato':tomato,'tabby':cat,'whale':whale}[name](u)
        v=img.toarray(colorType=sk.ColorType.kRGBA_8888_ColorType).astype('f')/255
        lum=v[:,:,:3].mean(axis=2);a=v[:,:,3]
        edge=np.abs(np.gradient(lum)[0])+np.abs(np.gradient(lum)[1])+np.abs(np.gradient(a)[0])+np.abs(np.gradient(a)[1])
        prob=edge*1.84+a*(.007+lum**1.7*.05)
        pick=rng.choice(lum.size,N,p=(prob/prob.sum()).ravel())
        y,x=np.unravel_index(pick,lum.shape)
        out[name]=np.column_stack([(x-540+rng.random(N))/540,(y-540+rng.random(N))/540,.12*lum[y,x],.4+np.minimum(edge[y,x]*2.4+.29*lum[y,x],1)])
    # Lorenz equations integrated by RK4 (the persistent trace of the second voice)
    def F(p):
        x,y,z=p
        return np.array([10*(y-x),x*(28-z)-y,x*y-(8/3)*z])
    def rk(p,h=.006):
        a=F(p);b=F(p+h*a/2);c=F(p+h*b/2);d=F(p+h*c)
        return p+h/6*(a+2*b+2*c+d)
    p=np.array([.14,-.37,3.81])
    for _ in range(500):p=rk(p)
    track=[]
    for i in range(8192):
        p=rk(p);track.append((p[0]/19.,(25-p[2])/24.,p[1]/44.,1))
    out['orbit']=np.array(track)
    np.savez(ROOT/'paths.npz',**{k:v.astype('f') for k,v in out.items()})
    print('Calculated',list(out))
def rgb(h):return tuple(i/255 for i in bytes.fromhex(h))
# base, etching, body ink, annotation
PALETTES=[
 ('040f2c','426fee','e3f7ff','24f6fa'),('041834','3984ed','d4fbff','26f8eb'),
 ('daf2ff','6694ca','09235a','0083ae'),('030934','345cfc','e5faff','05fffa'),
 ('011425','087cae','c9fbff','39fbe5'),('060c31','4958d1','e0f2ff','49e6ff')]
def setu(p,**kv):
    for k,v in kv.items():
        if k in p:p[k].value=v
QUAD="""#version 330
out vec2 uv;
void main(){vec2 a=vec2((gl_VertexID<<1)&2,gl_VertexID&2);uv=a;gl_Position=vec4(a*2.-1.,0.,1.);}"""
FRAG="""#version 330
in vec3 strength;
out vec4 outputInk;
uniform int cloud;
void main(){
 float cov=cloud==1?1.-smoothstep(.19,.51,length(gl_PointCoord-.5)):1.;
 outputInk=vec4(strength*cov,1.);
}"""
class Plotter:
    def __init__(s,W=1920,H=1080):
        c=s.ctx=gl.create_standalone_context(require=330)
        s.size=(W,H);s.scale=W/1920
        s.paths={}
        from lens import angles
        s.rays=c.texture((8192,1),1,angles().tobytes(),dtype='f4')
        s.rays.repeat_x=False;s.rays.use(12)
        archive=np.load(ROOT/'paths.npz')
        for key in archive.files:
            a=archive[key];s.paths[key]=c.texture((512,len(a)//512),4,a.tobytes(),dtype='f4')
        s.p=c.program(vertex_shader=(ROOT/'loom.vert').read_text('utf8'),fragment_shader=FRAG)
        s.va=c.vertex_array(s.p,[])
        s.program=c.program(vertex_shader=QUAD,fragment_shader=(ROOT/'press.frag').read_text('utf8'))
        s.display=c.vertex_array(s.program,[])
        s.trace=c.texture((W,H),4);s.trace.repeat_x=False;s.trace.repeat_y=False
        s.src=c.framebuffer([s.trace]);s.ms=c.framebuffer([c.renderbuffer((W,H),4,samples=4)])
        s.art=c.texture((W,H),4);s.art.repeat_x=False;s.art.repeat_y=False
        s.end=c.framebuffer([s.art])
        from navigating import Navigation
        s.nav=Navigation(c,s.size)
        from spatial import Relief
        s.surface=Relief(c,s.size)
        from causeway import Causeway
        s.pier=Causeway(c,s.size,s.nav.triangles)
        from cabinet import Cabinet
        s.keepsakes=Cabinet(c,s.size)
        from manifold import Manifold
        s.functions=Manifold(c,s.size)
        from cetacean import Cetacean
        s.cetacean=Cetacean(c,s.size)
        from halftone import Letterpress
        s.filament=Letterpress(c,s.size)
        s.overlay=c.texture((W,H),4);s.overlay.repeat_x=s.overlay.repeat_y=False
        s.pixels=np.zeros((H,W,4),np.uint8)
        s.canvas=sk.Surface.MakeRasterDirect(sk.ImageInfo.MakeN32Premul(W,H),s.pixels)
        s.u=Ink(s.canvas.getCanvas());s.u.c.scale(s.scale,s.scale)
        s.buffer=bytearray(W*H*4)
        s.ibos={}
    def start(s,d):
        c=s.ctx;s.d=d
        c.enable_only(gl.BLEND|gl.PROGRAM_POINT_SIZE)
        s.ms.use();s.ms.clear()
        s.u.c.clear(0)
        c.blend_func=(gl.ONE,gl.ONE)
        setu(s.p,t=d.t,level=d.lo,energy=d.hi,kick=d.hit,tex=0)
        s.paths['bow'].use(0)
    def mesh(s,mode,x=960,y=445,size=398,n=64,m=300,col=0,w=.42,tw=0,f=None,k=1,points=False,px=2.4,scatter=0,src=None,transfer=False):
        if size<=.01 or w<=.001:return
        if mode in (16,17):
            s.paths[src].use(0);points=True;n=128;m=512
        if mode==18:
            s.paths['orbit'].use(0);m=8192;n=3
        setu(s.p,mode=mode,center=(float(x),float(y)),scale=float(size),cols=m,rows=n,ink=col,
              twist=float(tw),phase=s.d.t if f is None else float(f),mixIn=float(k),
              plate=int(transfer),cloud=int(points),opacity=float(w),scatter=float(scatter),px=float(px*s.scale))
        if points:s.va.render(mode=gl.POINTS,vertices=n*m)
        else:
            key=n,m
            if key not in s.ibos:
                ids=np.arange(m*n,dtype=np.uint32).reshape(n,m)
                indices=np.stack([ids[:,:-1],ids[:,1:]],-1).ravel()
                buf=s.ctx.buffer(indices.tobytes())
                s.ibos[key]=s.ctx.vertex_array(s.p,[],index_buffer=buf)
            s.ibos[key].render(mode=gl.LINES)
    def compose(s,d):
        c=s.ctx;c.disable(gl.BLEND)
        c.copy_framebuffer(s.src,s.ms)
        s.trace.build_mipmaps(0,7);s.trace.use(0)
        from causeway import NAMES
        from cabinet import ITEMS
        from manifold import KIND
        from cetacean import OCEAN
        if d.name in OCEAN:mode,optics=s.cetacean.render(d)
        elif d.name in KIND:mode,optics=s.functions.render(d)
        elif d.name in NAMES:mode,optics=s.pier.render(d)
        elif d.name in ITEMS or d.name=='delete':mode,optics=s.keepsakes.render(d)
        else:mode,optics=s.surface.render(d)
        secondary=d.name=='rewrite' and 90<=d.i<=92
        if secondary:
            s.keepsakes.render(d)
            s.keepsakes.out.use(11);s.pier.sheet.use(5)
        if d.girl:s.filament.draw(d)
        else:s.filament.silhouette.use(6)
        s.present(d,mode,optics,secondary)
    def present(s,d,mode,optics,secondary):
        s.last_relief=(mode,optics,secondary)
        s.ctx.enable_only(0)
        s.trace.use(0)
        s.overlay.write(s.pixels);s.overlay.use(1)
        s.end.use()
        s.rays.use(12)
        setu(s.program,rays=12,secondary=int(secondary),memory=11,sprite=6,live=int(bool(d.girl)),relief=mode,field=5,optics=optics,lines=0,overprint=1,t=d.t,paper=rgb(d.bg),frost=rgb(d.ice),pearl=rgb(d.white),flame=rgb(d.red),
            grain=d.grain,vignette=.19 if d.pal==2 else .32,invert=int(d.pal==2),cut=d.alpha,damage=d.damage,ghost=d.ghost)
        s.display.render(vertices=3)
    def read(s,output):
        (s.end if output is None else output).read_into(s.buffer,components=4,alignment=1)
        return s.buffer
if __name__=='__main__':
    sources();print('GL',Plotter().ctx.info['GL_RENDERER'])
