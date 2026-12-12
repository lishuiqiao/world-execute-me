"""Numerical and GPU checks for both whale orbits. All inputs are local."""
from score import ROOT
from direction import Score, Plotter
from cetacean import RING_SHOTS,Orbit,bead
from film import render
import math,subprocess,json
import numpy as np

def cover():
    # Run the actual plane and drawing functions against a recording context,
    # without running a browser or the UI. Test both depth passes at each phase.
    src=(ROOT/'cover.js').read_text('utf8')
    core=src[src.index(' const turnSeconds='):src.index(' function draw(t)')]
    code="""
const {sin,cos,PI}=Math,T=2*PI;
let px=0,py=0;
const blue='',mist='',milk='',aqua='',ice='';
let lines=[],heads=[],dots=[];
const ring=(g,x,y,a,b,rot,color,alpha,w,start=0,end=T)=>lines.push([x,y,a,b,rot,start,end]);
const halo=()=>{},star=()=>{},dot=(g,x,y,s)=>dots.push([x,y,s]);
const ignore=()=>{};
const g=new Proxy({
 translate:(x,y)=>heads.push([x,y]),
 createLinearGradient:()=>({addColorStop:ignore})},{get:(obj,k)=>obj[k]||ignore});
"""+core+"""
let err=0,tip=0,forward=0,tests=0,full=0;
for (const pointer of [[0,0],[-1,1],[1,-1],[-1,-1],[1,1]]){
  [px,py]=pointer;
  let p0=orbit(0).phase,prev=p0;
  for (let n=0;n<=360;n++) {
    const t=n*turnSeconds/360;
    const o=orbit(t);
    if (n>0 && o.phase<=prev) throw Error("Orbit reversed");
    prev=o.phase;
    if (n===360)forward=Math.max(forward,Math.abs(o.phase-p0-T));
    lines=[];heads=[];dots=[];
    for (const front of [false,true])starRing(t,o,front);
    const tracks=lines.filter(v=>v[2]>400);
    if (tracks.length!==6 || !heads.length)throw Error("Missing pass or pearl");
    for(const [x,y,a,b,r,s,e] of tracks){
      if(x||y||a!==o.a||b!==o.b||r!==0||e-s!==T) throw Error("Partial arc");
      full++;
    }
    for (const [x,y] of heads){
      const sx=o.a*cos(o.phase),sy=o.b*sin(o.phase);
      tip=Math.max(tip,Math.hypot(x-sx,y-sy));
    }
    for (const [x,y,s] of dots) if(s<6){
      err=Math.max(err,Math.abs((x/o.a)**2+(y/o.b)**2-1));
    }
    tests++;
  }
}
console.log(JSON.stringify({tests,full,turnSeconds,tip,err,forward}));"""
    q=subprocess.run(['node','--input-type=commonjs','-'],input=code,text=True,encoding='utf8',capture_output=True)
    if q.returncode:raise RuntimeError(q.stderr)
    data=json.loads(q.stdout)
    assert max(data['tip'],data['err'],data['forward'])<1e-10
    return data

def conic():
    count=0;wake=0
    err=0.;dz=0.;gap=0.;step=0.;sphere=0.
    prev=None;ranges={}
    for i in range(12739):
        t=i/60
        if not (14.96<=t<=22.35 or 140.43<=t<=144.23):continue
        d=Score(t)
        if d.name not in RING_SHOTS:continue
        o=Orbit(d)
        first=np.array(o.at(0));last=np.array(o.at(math.tau))
        gap=max(gap,float(np.linalg.norm(last-first)))
        assert bead(d)==o.at(o.phase)[:2]
        trail=o.trail()
        assert trail[0]==bead(d)
        for x,y in trail:
            dx=x-o.x;dy=y-o.y
            u=(o.c*dx+o.s*dy)/(o.a*o.scale)
            v=(o.c*dy-o.s*dx)/(o.b*o.scale)
            err=max(err,abs(u*u+v*v-1.))
            wake+=1
        for j in range(96):
            x,y,z=o.at(j*math.tau/96)
            a,b=o.depth_plane()
            dz=max(dz,abs(z-((x-o.x)*a+(y-o.y)*b)))
            sphere=max(sphere,abs(math.hypot((x-o.x)/o.scale,(y-o.y)/o.scale,z)-o.a))
            assert 0<x<1920 and 0<y<1080
        if prev and prev[0]==d.name:
            step=max(step,math.dist(prev[1],trail[0]))
        prev=(d.name,trail[0])
        ranges[d.name]=ranges.get(d.name,0)+1
        count+=1
    assert max(err,dz,sphere,gap)<1e-9 and step<12
    return dict(frames=count,shots=ranges,wake_points=wake,closure_px=gap,orbit_residual=err,depth_error=dz,radius_error=sphere,max_step_px=step)

def depth():
    stage=Plotter()
    whale=stage.cetacean
    results=[]
    # The light passes the previous seam, ducks behind the whale, and emerges.
    for t in [17.65,18.,18.45,18.46666667,18.48333333,18.50,19.25,20.02,20.37,20.68,21.18,21.50,142.3,142.85,143.30]:
        d=Score(t)
        shape=Orbit(d)
        render(stage,t)
        zbuf=np.frombuffer(whale.depth.read(),np.float32).reshape(1080,1920)
        under=np.frombuffer(whale.out.read(),np.uint8).reshape(1080,1920,4)
        final=np.frombuffer(whale.print.read(),np.uint8).reshape(1080,1920,4)
        ink=whale.pix
        yy,xx=np.where(ink[:,:,3]>110)
        slope=shape.depth_plane()
        track=(xx+.5-shape.x)*slope[0]+(yy+.5-shape.y)*slope[1]
        skin=(.5-zbuf[yy,xx])/.00067
        back=(skin>track+2.)&(under[yy,xx,3]>211)
        ahead=(skin<track-2.)
        base=under[yy,xx].astype('f')
        arc=ink[yy,xx][:,[2,1,0,3]].astype('f')
        expected=arc+base*(1.-arc[:,3:]/255.)
        diff=np.abs(final[yy,xx].astype('f')-base).max(axis=1)
        assert np.all(diff[back]==0),(t,'back',np.max(diff[back]))
        assert np.max(abs(final[yy,xx][ahead]-expected[ahead]))<1.1
        x,y,z=shape.at(shape.phase)
        i,j=int(y),int(x)
        hidden=bool((.5-zbuf[i,j])/.00067>z+2. and under[i,j,3]>211)
        if 17.6<t<19.4 or 21.15<t<21.6:assert not hidden
        if 20.<t<20.69:assert hidden
        results.append(dict(time=t,visible_pixels=int(ahead.sum()),blocked_pixels=int(back.sum()),pearl_behind=hidden))
    return results

if __name__=='__main__':
    data=dict(cover=cover(),film=conic(),occlusion=depth())
    print(data['cover'],data['film'])
    print('Occulted:',[r['time'] for r in data['occlusion'] if r['pearl_behind']])
    (ROOT/'orbit-check.json').write_text(json.dumps(data,indent=2),encoding='utf8')
