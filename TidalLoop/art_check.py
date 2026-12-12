"""Release checks for the editable vector, the glyph field and all three models.

The surface check uses the actual visibility buffer after deformation and
projection. A dormant plate in the cache cannot satisfy it.
"""
from xml.etree import ElementTree as ET
from math import cos,sin,radians,dist,ceil
import json,re
import numpy as np,moderngl as gl
from score import ROOT
from cabinet import Cabinet,ITEMS,inscription,aubergine,tomato,cat
from typecase import body,FAMILIES
from direction import Score
from portrait import iris
from render import edition

def vector_data():
    def elements(name):
        doc=ET.parse(ROOT/name)
        items=list(doc.iter())
        for el in items:
            assert not el.tag.endswith(('}image','}script','}foreignObject'))
            for k,v in el.attrib.items():
                if k.endswith('href'):assert v.startswith('#')
                for h in re.findall(r'(?<!\w)#([a-fA-F0-9]{6})\b',v):
                    r,g,b=bytes.fromhex(h)
                    assert r<=b and (r<=g or r<66)
        return items
    art=elements('Whale-Rig.svg')
    text=elements('Whale.svg')
    counts={name:sum(n.tag.endswith('}'+name) for n in art) for name in
             ('path','circle','ellipse','linearGradient','radialGradient','clipPath')}
    assert counts['path']>400 and counts['linearGradient']>100
    letters=''.join(n.text or '' for n in text if n.tag.endswith('}text'))
    assert len(letters)>6000 and all(32<=ord(ch)<127 for ch in letters)
    x,y,c,n,_,split=body()
    assert np.isfinite(x).all() and np.isfinite(y).all() and len(c)>split>0
    assert min(c)>=32 and max(c)<=126 and min(n)>=0 and max(n)<len(FAMILIES)
    counts.update(printable_ascii=len(letters),bridge_total=len(c),bridge_fine_cells=len(c)-split)
    return counts

def tracking():
    # Reproject the iris through the two joints using homogeneous coordinates.
    # Compare with the actual JSON read by the interactive player.
    def matrix(a,x,y,scale):
        r=radians(a);c=scale*cos(r);s=scale*sin(r)
        return np.array([[c,-s,x],[s,c,y],[0.,0.,1.]])
    js=(ROOT/'motion.js').read_text('utf8')
    track=json.loads(js.split('window.motion=',1)[1].split(';',1)[0])
    maximum=0.;times={}
    for n,points in track.items():
        d=Score(int(n)/20);p=d.girl
        assert p and p.blink<.3
        times[d.name]=times.get(d.name,0)+1
        m=matrix(p.roll,p.x,p.y,p.scale)@matrix(p.head,0,-273+1.5*sin(p.time*3),1)
        for side,j in ((-1,0),(1,2)):
            x,y=iris(p,side)
            target=(m@[x,y-232,1])[:2]
            maximum=max(maximum,dist(target,points[j:j+2]))
    assert len(track)>80 and maximum<.0071
    return dict(keys=len(track),shots=times,max_iris_error_px=maximum)
def models():
    result={}
    for key,fn in zip(ITEMS,(aubergine,tomato,cat)):
        mesh=fn()
        v,idx=mesh.data()
        assert v.dtype==np.float32 and np.isfinite(v).all()
        assert idx.min()>=0 and idx.max()<len(v) and len(idx)%3==0
        error=np.max(np.abs(np.linalg.norm(v[:,3:6],axis=1)-1.))
        assert error<2.e-6
        if key!='tabby':
            # The fluted stem and its cut face must have exactly the same rim.
            a=next(i for i,x in enumerate(mesh.arr) if x[0,8]==14)
            ring=mesh.arr[a].reshape(7,-1,10)[-1,:,:3]
            assert np.array_equal(ring,mesh.arr[a-1][-len(ring):,:3])
            assert len([x for x in mesh.arr if x[0,8]==3])==(7 if key=='tomato' else 6)
        else:
            # Whiskers follow the head. Each ear has one joint, separate from the tail.
            assert set((1,2,4,5,8)).issubset(set(v[:,9].astype(int)))
        result[key]=dict(vertices=len(v),triangles=len(idx)//3,parts=len(mesh.arr),max_normal_error=float(error))
    return result

def tracking_bounds():
    c=gl.create_standalone_context(require=330)
    case=Cabinet(c,(960,540))
    outline={}
    for f in range(ceil(74.045*60),ceil(85.078*60)):
        d=Score(f/60)
        if d.f<.22:continue # No hard silhouette during the particle buildup
        assert d.name in ITEMS
        case.render(d)
        cover=np.frombuffer(case.out.read(),np.uint8).reshape(540,960,4)[:,:,3]>155
        assert cover.any() and not (cover[:,[0,-1]].any() or cover[[0,-1]].any())
        # Find left/right visible extremes for each scanline. Squared
        # elliptical distance is convex, so one of these is farthest.
        rows=np.where(cover.any(axis=1))[0]
        x=np.concatenate((cover[rows].argmax(axis=1),959-cover[rows,::-1].argmax(axis=1)))
        y=np.tile(rows,2)
        X,Y,A,B,a=inscription(d.name,d.t)
        dx=x*2.+1.-X;dy=y*2.+1.-Y
        u=(cos(a)*dx+sin(a)*dy)/A;v=(cos(a)*dy-sin(a)*dx)/B
        far=np.sqrt(u*u+v*v).max()
        assert far<1.,(d.name,d.t,far)
        rec=outline.setdefault(d.name,dict(frames=0,radius_fraction=0.,min_clearance_px=1000.))
        rec['frames']+=1
        rec['radius_fraction']=max(rec['radius_fraction'],float(far))
        rec['min_clearance_px']=min(rec['min_clearance_px'],round(float(min(A,B)*(1.-far)),3))
    return outline

def compare_prints():
    """Match a fresh render to each MP4 and each resolution of each seek atlas.
    Half seconds are exact on the 60, 30, 8 and 2 Hz time bases. Compare
    low-pass luminance so 4:2:0 and WebP color rounding do not move a landmark.
    """
    import subprocess
    from score import FF
    from film import Plotter,render
    from PIL import Image
    from concurrent.futures import ThreadPoolExecutor
    stage=Plotter()
    samples=[6.,18.,18.5,20.5,21.5,68.5,75.5,79.5,83.5,116.5,119.,142.5,145.5,148.5,152.5,153.5,155.,156.,156.5,157.5,159.,161.,163.,190.5]
    def luma(pic):
        rgb=np.asarray(pic.convert('RGB'),dtype='f')
        y=rgb[:,:,0]*.2126+rgb[:,:,1]*.7152+rgb[:,:,2]*.0722
        return shrink(y)
    def shrink(y):
        h,w=y.shape
        return y.reshape(54,h//54,96,w//96).mean(axis=(1,3))
    def decode(pair):
        name,t=pair
        width=1920 if name.startswith('DeepSeek') else 960
        data=subprocess.check_output([FF,'-nostdin','-v','error','-threads','3','-ss',str(t),'-i',str(ROOT/name),
                        '-map','0:v:0','-frames:v','1','-vf','extractplanes=y','-f','rawvideo','-'])
        return (shrink(np.frombuffer(data,np.uint8).reshape(-1,width).astype('f'))-16)*(255/219)
    def page(key,t,quick):
        width,height=(192,108) if quick else (480,270)
        ix=int(t*2)%16 if quick else int(t*8)%8
        page=500+int(t/8) if quick else int(t)
        x=ix%4*width;y=ix//4*height
        with Image.open(ROOT/'strips'/f'{key}{page:03d}.webp') as doc:
            return luma(doc.crop((x,y,x+width,y+height)))
    results={}
    def compare(key,picture,expected,t):
        err=abs(picture-expected)
        mae=float(err.mean())
        rec=results.setdefault(key,dict(samples=0,worst_mae=0.,worst_t=0.))
        rec['samples']+=1
        if mae>rec['worst_mae']:rec.update(worst_mae=round(mae,5),worst_t=t)
    with ThreadPoolExecutor(3) as pool:
        for key,full,small in [('a','DeepSeek-ASCII.mp4','ASCII-Seek.mp4'),('b','DeepSeek-Linework.mp4','ASCII-Base.mp4')]:
            for t in samples:
                decoded=[pool.submit(decode,(name,t)) for name in (full,small)]
                ref=luma(Image.frombytes('RGBA',stage.size,bytes(render(stage,t,key=='a'))))
                compare(full,decoded[0].result(),ref,t)
                compare(small,decoded[1].result(),ref,t)
                compare(key+'-8fps',page(key,t,False),ref,t)
                compare(key+'-2fps',page(key,t,True),ref,t)
    print('Decoded samples:',results,flush=True)
    assert all(r['worst_mae']<4. for r in results.values())
    return dict(seconds=samples,average_luminance_grid=[96,54],variants=results)

if __name__=='__main__':
    import sys
    report=dict(edition=edition(),art=vector_data(),gaze=tracking(),models=models(),outlines=tracking_bounds())
    if '--prints' in sys.argv:report['prints']=compare_prints()
    print(report)
    (ROOT/'art-check.json').write_text(json.dumps(report,indent=2),encoding='utf8')
