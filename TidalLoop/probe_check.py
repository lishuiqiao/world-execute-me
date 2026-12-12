"""Compare browser geometry with rendered geometry at 200+ fixed locations.
Run offline, reads only small local JavaScript functions (Node required)."""
import json,subprocess
from score import ROOT
from spatial import *
def landing():
    """Check the glass seam, support on the island, and the outgoing visitor."""
    from causeway import (QUAY,SIZE,HUB,UP,JOINT,dock,lane,projection,rig,pearl_position,progress)
    from direction import Score
    # Compare both deck edges and the three rail pairs, in world coordinates.
    ports=[(x*r,y) for x in (-1,1) for r,y in ((1.56,0),(1.59,0),(1.733,.75),(1.876,-1.39))]
    gap=max(float(np.linalg.norm(dock(0,r,h)-lane(0,r,h))) for r,h in ports)
    inset=2.95-np.linalg.norm(dock(-QUAY)-HUB-.86*SIZE*UP)/SIZE
    a=JOINT-dock(-.0001)
    b=np.asarray(lane(.0001))-JOINT
    cosine=float(a@b/(np.linalg.norm(a)*np.linalg.norm(b)))
    assert gap<1e-6 and inset>.6 and cosine>.99999999
    ts=np.arange(8871,9531)/60
    for t in ts:
        for point in (HUB,HUB+5.05*SIZE*UP,JOINT):
            x,y,z=projection(t,point)
            assert 90<x<1830 and 70<y<946 and z>2
    step=np.linalg.norm(np.diff([pearl_position(Score(t)) for t in ts],axis=0),axis=1)
    assert step.max()<18 and np.min(np.diff([rig(i/60)[-1] for i in range(8838,11901)]))>=-1e-8
    assert np.min(np.diff([progress(Score(t)) for t in ts]))>=-1e-8
    return dict(frames=len(ts),gap=gap,overlap_in_model_units=round(float(inset),6),
                tangent_cosine=cosine,max_visitor_step_px=round(float(step.max()),3))
def bridges():
    from causeway import project,progress
    from direction import Score
    from math import pi,cos,sin
    pts=[]
    for i in list(range(8910,9261,23))+list(range(9360,10590,13))+list(range(11727,11849,12)):
        t=i/60;u=progress(Score(t))
        for j in range(int(u)):
            for v in (.10,.25,.50,.70,.90):
                q=sin(pi*v)
                x,y,z=project(t,6*j+3.72+.79*sin(j*1.977)*q,cos(pi*v)*(1.99+.22*cos(j*1.3)),-.09+q**.72*(3.92+1.05*cos(2.12*j)))
                if z<2.5 or not 60<x<1860 or not 90<y<920:continue
                pts.append([t,j,v,x,y,z,u])
    script='global.window={};\n'+(ROOT/'stamps.js').read_text('utf8')+"""
const P=window.crossing, cases="""+json.dumps(pts)+""";
let err=0,hit=0,miss=0,owned=0;
for(const [t,n,v,x,y,z,u] of cases){
    const [a,b,c]=P.arc(P.camera(t),n,v);
    err=Math.max(err,Math.abs(x-a),Math.abs(y-b),Math.abs(z-c),Math.abs(u-P.written(t)));
    const found=P.nearest(t,x,y);
    if(!found){
      const [,,depth]=P.arc(P.camera(t),n,.5);
      if(depth>2.5 && depth<92)miss++;
    }else{hit++; if(found.n===n)owned++}
}
console.log(JSON.stringify({coordinates:cases.length,projectedMaxError:err,hits:hit,miss:miss,sameArch:owned}));
"""
    g=subprocess.run(['node','--input-type=commonjs','-'],input=script,cwd=ROOT,text=True,encoding='utf8',capture_output=True,check=True)
    a=json.loads(g.stdout)
    print('bridge',a)
    assert a['coordinates']>2000 and a['projectedMaxError']<.0001 and a['sameArch']==a['coordinates'] and a['miss']==0
    return a
def hearts():
    from math import sqrt
    from direction import Score
    from manifold import project
    pts=[]
    for i in range(11103,11288,5):
        d=Score(i/60)
        for x in np.linspace(-1.1,1.1,31):
            a=abs(x)**(2/3)
            h=sqrt(1.+a*a*.25-x*x)
            p=project(d,(x,.5*a-.145,0.))
            pts.append([i/60,*p[:2],x,*project(d,(x,.5*a+h-.145,0.))[:2],*project(d,(x,.5*a-h-.145,0.))[:2]])
    script='global.window={};\n'+(ROOT/'motion.js').read_text('utf8')+"""
const H=window.heartSection, pts="""+json.dumps(pts)+""";
let err=0,defect=0;
for(const [t,X,Y,u,U,V,L,M] of pts){
 const {x,hi,lo,upper,lower}=H.chord(t,X,Y);
 for(const y of [hi,lo])defect=Math.max(defect,Math.abs((x*x+y*y-1)**3-x*x*y**3));
 err=Math.max(err,Math.abs(u-x),Math.hypot(upper[0]-U,upper[1]-V),Math.hypot(lower[0]-L,lower[1]-M));
}
console.log(JSON.stringify({pairs:pts.length,maxError:err,residual:defect,area:H.area,extent:H.extent}));
"""
    p=subprocess.run(['node','--input-type=commonjs','-'],input=script,cwd=ROOT,text=True,encoding='utf8',capture_output=True,check=True)
    result=json.loads(p.stdout)
    # Compare the page quadrature with a much finer integration of the analytic chord.
    x=np.linspace(-result['extent'],result['extent'],200001)
    chord=np.sqrt(np.maximum(0.,np.abs(x)**(4/3)-4*x*x+4))
    reference=float(np.trapezoid(chord,x))
    result['areaError']=abs(result['area']-reference)
    print('heart',result)
    assert result['residual']<1e-10 and result['areaError']<.0001 and result['maxError']<.001
    return result
def validate():
    code=(ROOT/'player.js').read_text(encoding='utf8')
    funcs=code[code.index('function sectionAt('):code.index('const panel=')]
    pts=[]
    for i in range(2248,2427,3):
        t=i/60
        for x in (-1.28,-.67,.0,.37,1.34):
            X,Y=sinePoint(t,x)
            pts.append([t,X,Y,slope(t,x),gradX(x,t)])
    script='global.window={};\n'+(ROOT/'motion.js').read_text('utf8')+'\n'+funcs+"""
let err=0;const cases="""+json.dumps(pts)+""";
for(const [t,X,Y,m,zx] of cases){
  const q=sectionAt(t,X,Y);if(!q)throw new Error("missed section");
  err=Math.max(err,Math.abs(q.px-X),Math.abs(q.py-Y),Math.abs(q.m-m),Math.abs(q.slope-zx));
}
const t=116.7,R=window.optics.radii[198];
let status=[],painted=false;
const paint=new Proxy({measureText:()=>({width:10}),fillText:x=>status.push(x)},{get:(obj,key)=>obj[key]||(()=>{})});
function clamp(x,lo,hi){return Math.max(lo,Math.min(hi,x))}
for(const a of [.84,.999,1.,1.001,1.3])lightRay(960+a*R,540,t);
console.log(JSON.stringify({points:cases.length,maxError:err,light:status}));
"""
    g=subprocess.run(['node','--input-type=commonjs','-'],input=script,cwd=ROOT,text=True,encoding='utf-8',capture_output=True,check=True)
    check=json.loads(g.stdout)
    print(check)
    assert check['maxError']<.01
    assert [x.split()[-1] for x in check['light']]==['CAPTURE','CAPTURE','ORBIT','ESCAPE','ESCAPE']
    check['bridge']=bridges()
    check['landing']=landing()
    print('landing',check['landing'])
    check['heart']=hearts()
    (ROOT/'probes.json').write_text(json.dumps(check,indent=2),encoding='utf-8')
if __name__=='__main__':validate()
