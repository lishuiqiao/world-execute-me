"""Local microbenchmarks consistent with performance.json.

python bench.py             Full-resolution render timings after the disk has been built.
python bench.py --compare   Compare the software and supersampled GPU rig paths.
python bench.py --timeline  Test the seek bar in your own browser.
The HTTP test is optional, bound to the loopback interface, and saves nothing.
"""
from pathlib import Path
import json, time, os, sys
from statistics import median, mean
os.environ['OPENBLAS_NUM_THREADS']='1'
os.environ['OMP_NUM_THREADS']='1'

def character():
    from score import CACHE
    from film import Plotter, render
    if not (CACHE/'bending'/'camera.npy').is_file():
        raise SystemExit('需要黑洞帧缓存。请先按 README 生成影片并使用同一个 TIDE_CACHE。')
    stage=Plotter()
    ts=[5.61,68.29,116.50,145.29,190.03]
    warm=[render(stage,t) for t in ts]
    rows=[]
    for trial in range(2):
        for t in ts:
            a=[]
            for j in range(14):
                now=time.perf_counter()
                render(stage,t+(14*trial+j)/60)
                a.append((time.perf_counter()-now)*1000)
            rows.append(a)
            print('t=%.2f   median %.2f ms    mean %.2f ms'%(t,median(a),mean(a)),flush=True)
    print('140 frames, median',median([x for row in rows for x in row]),'ms')
    out=CACHE/'bench-character.json'
    out.write_text(json.dumps(rows),encoding='utf8')
    print(out)

def summarize(folder):
    result=dict(
        size=[1920,1080],unit='ms',samples_per_backend=140,
        description='One print, identical shots, changing the rig renderer only. 5 warm-ups then two rounds of 14 frames per shot.',
        shot_start_seconds=[5.61,68.29,116.50,145.29,190.03],fps=60,measurements={})
    for mode in ('cpu','gpu'):
        path=folder/('bench-'+mode+'.json')
        rows=json.loads(path.read_bytes())
        assert len(rows)==10 and all(len(r)==14 for r in rows)
        flat=[n for r in rows for n in r]
        data=dict(raw=path.name,median_ms=round(median(flat),4),
                  shot_medians_ms=[round(median(rows[i]+rows[i+5]),4) for i in range(5)],
                  total_seconds=round(sum(flat)*.001,5))
        result['measurements'][mode]=data
    a,b=result['measurements'].values()
    result['ratio_of_medians']=round(a['median_ms']/b['median_ms'],3)
    result['ratio_by_shot']=[round(c/g,3) for c,g in zip(a['shot_medians_ms'],b['shot_medians_ms'])]
    (folder/'bench-character.json').write_text(json.dumps(result,indent=2),encoding='utf8')
    print(result)
    return result

def compare():
    """Keep measurements from local experiments outside the published edition."""
    from score import CACHE
    import subprocess
    for key in ('cpu','gpu'):
        env=dict(os.environ,TIDE_VECTOR=key)
        subprocess.run([sys.executable,'-B','-u',__file__],check=True,env=env)
        (CACHE/'bench-character.json').replace(CACHE/f'bench-{key}.json')
    summarize(CACHE)

hook="""<script>
addEventListener('DOMContentLoaded',()=>{
    const seeks=[9.13,17.33,34.83,38.7,62.11,82.43,116.67,139.03,159.08,167.14,185.43,203.77];
    const score=document.createElement('output');
    score.id='bench';score.setAttribute('aria-label','Timeline measurements');
    score.style.cssText='position:fixed;bottom:10%;left:12%;width:76%;padding:14px;background:#031526ee;color:white;z-index:999999;font:16px/1.5 monospace;pointer-events:none';
    score.textContent='Measuring…';document.body.appendChild(score);
    const trace=[],m=()=>performance.getEntriesByType('resource').filter(a=>a.name.includes('/strips/'));
    let slider=document.getElementById('scrub'),master=document.getElementById('movie'),proxy=document.getElementById('seek');
    const delay=n=>new Promise(r=>setTimeout(r,n));
    async function run(){
      const early=[],full=[],notes=[];
      await delay(2000);
      for(const t of seeks){
        const begin=performance.now();
        let draft=document.body.classList.contains('draft'),reported=false;
        const count0=m().length;slider.value=t;slider.dispatchEvent(new Event('input',{bubbles:true}));
        await new Promise(resolve=>{
          function count(){
            const elapsed=performance.now()-begin;
            const ok=(video,layer)=>document.body.classList.contains(layer)&&video.readyState>=2&&!video.seeking&&Math.abs(video.currentTime-t)<.05;
            const ready=ok(master,'master');
            const coarse=(!draft&&document.body.classList.contains('draft'))||ok(proxy,'proxy');
            if((coarse||ready)&&!reported){
              early.push(Math.round(elapsed));reported=true;notes.push(coarse?'d':'f');
            }
            if(ready||elapsed>3200){full.push(ready?Math.round(elapsed):null);resolve()}
            else requestAnimationFrame(count);
          }
          requestAnimationFrame(count);
        });
        trace.push([count0,m().length,document.hidden]);await delay(110);
      }
      const median=a=>{const b=a.filter(Number.isFinite).sort((a,b)=>a-b),n=b.length;return (b[(n-1)>>1]+b[n>>1])*.5};
      score.textContent=JSON.stringify({hidden:document.hidden,ram:navigator.deviceMemory,net:navigator.connection?.effectiveType,trace,first:early,master:full,notes:notes.join(''),initialMedian:median(early),settleMedian:median(full)});
    }
    run();
});
</script>"""

def timeline():
    from serve import ROOT, Handler, Room
    from urllib.parse import urlsplit
    class Scenario(Handler):
        def do_GET(self):
            if urlsplit(self.path).path!='/study':return super().do_GET()
            raw=(ROOT/'index.html').read_text('utf8').replace('<head>','<head>'+hook).encode()
            self.send_response(200)
            self.send_header('Content-Type','text/html; charset=utf-8')
            self.send_header('Cache-Control','no-store')
            self.send_header('Content-Length',str(len(raw)))
            self.end_headers()
            self.wfile.write(raw)
    with Room(('127.0.0.1',0),Scenario) as httpd:
        print('http://127.0.0.1:'+str(httpd.server_port)+'/study',flush=True)
        try:httpd.serve_forever()
        except KeyboardInterrupt:pass

if __name__=='__main__':
    if '--timeline' in sys.argv:timeline()
    elif '--compare' in sys.argv:compare()
    else:character()
