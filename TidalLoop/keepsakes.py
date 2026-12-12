"""Export the exact animated MV objects for the optional desktop / touch viewer.
No OBJ, sketch or reference sheet is involved. Channel-major finite differences
make the regular parametric grids and their index streams compress well.
"""
from pathlib import Path
from score import ROOT
from cabinet import Cabinet,ITEMS,aubergine,tomato,cat
from direction import Score
from PIL import Image
import base64,gzip,json,struct
import moderngl as gl
import numpy as np

SCALE=[20000]*3+[32766]*5+[1,1]
TIMES=[75.71,79.61,83.18]
def encode(mesh):
    v,idx=mesh.data()
    q=np.rint(v*SCALE)
    assert q.max()<=32767 and q.min()>=-32768 and idx.max()<len(v)
    # Preserve exact seams, signed normals and every triangle, including the
    # whisker stitches. Use 32-bit indices even on the two smaller meshes.
    d=np.diff(q,axis=0,prepend=np.zeros((1,10))).T.astype('<i2').tobytes()
    e=np.diff(idx.astype('i8'),prepend=0).astype('<i4').tobytes()
    data=struct.pack('<II',len(v),len(idx))+d+e
    packed=gzip.compress(data,compresslevel=7,mtime=0)
    raw=gzip.decompress(packed)
    a,b=struct.unpack_from('<II',raw)
    restored=np.frombuffer(raw,'<i2',10*a,8).reshape(10,a).T.cumsum(axis=0).astype('<i2')/SCALE
    order=np.frombuffer(raw,'<i4',b,8+20*a).cumsum()
    assert np.array_equal(order,idx) and np.array_equal(restored[:,8:],v[:,8:])
    err=abs(restored-v).max(axis=0)
    assert err.max()<.000026
    return base64.b64encode(packed).decode('ascii'),dict(vertices=len(v),triangles=len(idx)//3,
        sections=len(mesh.arr),gzip_bytes=len(packed),max_error=float(err.max()))

def shaders():
    # In OpenGL the first readback row is the top of the movie. A WebGL canvas
    # instead displays that row at the bottom. Flip the projection, not the mesh.
    prologue='#version 300 es\nprecision highp float;\nprecision highp int;\n'
    def es(suffix):
        shader=(ROOT/('specimen.'+suffix)).read_text('utf8')
        assert shader.startswith('#version 330')
        return prologue+shader.split('\n',1)[1]
    vs=es('vert').replace('uniform vec3 proj,pose;', 'uniform vec3 proj,pose;\nuniform vec2 halfSize;')
    vs=vs.replace('p/vec2(960.,540.)-frac','(p/halfSize-frac)*vec2(1.,-1.)')
    fs=es('frag').replace('noise(', 'pigment(')
    assert vs.count('halfSize')==2
    return dict(vert=vs,frag=fs)
def export():
    meta=dict(shaders=shaders(),scales=SCALE,objects=[])
    c=gl.create_standalone_context(require=330)
    case=Cabinet(c,(1920,1080))
    for j,fn in enumerate((aubergine,tomato,cat)):
        raw,info=encode(fn())
        info.update(key=ITEMS[j],time=TIMES[j])
        meta['objects'].append(info)
        (ROOT/f'memory-{j}.js').write_text(f'window.tidalCase.store({j},"{raw}");\n',encoding='ascii')
        # A transparent, independently rendered poster for slow connections or
        # browsers without WebGL 2. Only the live geometry responds to input.
        d=Score(info['time'])
        assert d.name==ITEMS[j]
        case.render(d)
        plate=Image.frombytes('RGBA',(1920,1080),case.out.read())
        box=plate.getbbox()
        assert box and 0<box[0] and box[2]<1920 and 0<box[1] and box[3]<1080
        plate=plate.crop(box)
        plate.thumbnail((800,800),Image.Resampling.LANCZOS)
        plate.save(ROOT/f'memory-{j}.webp',quality=95,method=5)
        print(info,flush=True)
    (ROOT/'optical.js').write_text('window.tidalModels='+json.dumps(meta,separators=(',',':'))+';\n',encoding='utf8')
if __name__=='__main__':export()
