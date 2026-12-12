"""Static web release, shot artwork, glyph motion and the video masters."""
from film import *
from score import FF,AUDIO,CACHE
import sys, subprocess, json, shutil, base64, gzip, struct
def point(x,y,a,X,Y,z):
    a=radians(a)
    return [round(X+z*(x*cos(a)-y*sin(a)),2),round(Y+z*(x*sin(a)+y*cos(a)),2)]
def eyes(p):
    from portrait import gaze_center
    return [round(v,2) for j in (-1,1) for v in gaze_center(p,j)]+[round(p.scale,3)]
def movement():
    from navigating import window,nearby
    motion={}
    for i in range(4247):
        t=i/20;d=Score(t)
        e=eyes(d.girl) if d.girl and window(d)[0]<0 and nearby(d)[0]==0 and d.girl.blink<.30 and .115<=d.f<=.888 else []
        if any(abs(v)>3000 for v in e):e=[]
        if e:motion[i]=e
    from causeway import KEYS,V,GLYPHS,MEM
    scenes=[56.10,31.52,34.83,38.72,75.67,79.66,83.14,68.87,5.94,142.96,186.34,190.64]
    memory=dict(keys=KEYS.tolist(),velocity=V.round(10).tolist(),code=GLYPHS,names=MEM,scenes=scenes,words=[list(k[:2]) for k in lines[86:98]])
    data=json.dumps(memory,separators=(',',':'))
    js=(ROOT/'crossing.js').read_text('utf8')
    (ROOT/'stamps.js').write_text('window.bridgeData='+data+';\n'+js,encoding='utf8')
    from spatial import camera_log,params
    # Read the actual animated camera and the same section coordinates used by the shaders.
    probes=dict(radii=camera_log()[:,0].round(4).tolist(),
                views=[[round(n,7) for n in params('sine',i/60)[1]] for i in range(2224,2444)])
    from manifold import camera
    def meridian(i):
        (x,y,scale),(a,b,c),_=camera(Score(i/60))
        return [round(k,8) for k in (scale,a,b)]
    probes['meridians']=[meridian(i) for i in range(11072,11309)]
    (ROOT/'current.js').write_text('window.chapters='+json.dumps(chapters,ensure_ascii=False,separators=(',',':'))+';\n',encoding='utf8')
    (ROOT/'motion.js').write_text('window.motion='+json.dumps(motion,separators=(',',':'))+';\nwindow.optics='+json.dumps(probes,separators=(',',':'))+';\n'+(ROOT/'heart.js').read_text('utf8'),encoding='utf8')

def creases(points,faces,angle=24):
    """Bake object-space crease and boundary indices once per release, irrespective
    of split material seams and split normals."""
    a,b,c=points[faces].astype('f').transpose(1,0,2)
    normals=np.cross(b-a,c-a)
    length=np.linalg.norm(normals,axis=1)
    normals/=np.maximum(length,1e-8)[:,None]
    # Work on welded positions but retain indices in the shaded mesh.
    ids=np.unique(points,axis=0,return_inverse=True)[1].ravel()
    sides={}
    threshold=cos(radians(angle))
    for tri,face in enumerate(faces.tolist()):
        if length[tri]<1:continue
        for j in range(3):
            x,y=face[j-1],face[j]
            u,v=ids[x],ids[y]
            key=(min(u,v),max(u,v))
            if key not in sides:sides[key]=[tri,x,y,True]
            else:
                prior=sides[key]
                prior[3]=np.dot(normals[prior[0]],normals[tri])<=threshold
    return np.asarray([[x,y] for _,x,y,keep in sides.values() if keep],'<u2').ravel()

def pack():
    data=np.load(ROOT/'orrery.npz')
    body=bytearray()
    info=[]
    for i in range(10):
        geo=data[str(i)]
        # compact 10-byte record, indexed within each object
        v,ix=np.unique(geo,axis=0,return_inverse=True)
        pos=(v[:,:3]*3000).round().astype('<i2')
        normal=(v[:,3:6]*126).round().astype('i1')
        p=np.concatenate([pos.view('u1'),normal.view('u1'),v[:,6:].astype('u1')],axis=1)
        assert len(v)<65536
        edges=creases(pos,ix.reshape(-1,3))
        info.append([len(body),len(v),ix.size,edges.size])
        body+=p.tobytes()+ix.astype('<u2').tobytes()+edges.tobytes()
    ob=dict(parts=info,palette=data['palette'].round(3).tolist(),geo=base64.b64encode(gzip.compress(body,mtime=0)).decode())
    (ROOT/'instrument.js').write_text('window.orrery='+json.dumps(ob,separators=(',',':'))+';',encoding='utf8')
# Guard both chroma planes in the final BT.709 output, including antialiased text and rim lighting.
CYAN="lutyuv=u='if(lt(val,128),128+min(28,(128-val)*1.31),val)':v='if(gt(val,128),128-min(8,(val-128)*0.21),val)'"
def encode():
    def ff(source,*a):
        subprocess.run([FF,'-y','-nostdin','-hide_banner','-loglevel','error','-stats_period','12','-stats','-i',str(CACHE/source),*a],cwd=ROOT,check=True)
    jobs=[('DeepSeek-ASCII.mp4','null','28M','40M','55M',15,60),
                              ('DeepSeek-Linework.mp4','null','23M','33M','47M',15,60),('ASCII-Seek.mp4','fps=30,scale=960:540:flags=lanczos','3700k','5000k','6800k',20,5),
                              ('ASCII-Base.mp4','fps=30,scale=960:540:flags=lanczos','4450k','5900k','7900k',18,5)]
    def master(job):
        name,vf,rate,peak,buf,level,kf=job
        source='engraved.mp4' if name in ('DeepSeek-ASCII.mp4','ASCII-Seek.mp4') else 'stripped.mp4'
        # Protect the neutral fringes of very small white glyphs. H.264 4:2:0
        # quantization on a moving highlight can ring in the opposite direction
        # on both chroma planes. The 540p prints also resample the glyph edges.
        rim,qp=(4,12) if kf==5 else ((3,11) if source=='engraved.mp4' else (2,10))
        matrix=(vf+',' if vf!='null' else '')+CYAN+f",lutyuv=u='max({128+rim},val)':v='min({128-rim},val)'"
        chroma=str(-qp)
        ff(source,'-filter_threads','5','-vf',matrix,'-c:v','h264_nvenc','-preset','p5','-tune','hq','-qp_cb_offset',chroma,'-qp_cr_offset',chroma,'-rc','vbr','-b:v',rate,'-maxrate',peak,'-bufsize',buf,'-cq',str(level),'-spatial-aq','1','-aq-strength','7','-g',str(kf),'-bf','2','-pix_fmt','yuv420p','-movflags','+faststart',*(['-an'] if kf==5 else ['-c:a','copy']),str(CACHE/name))
        tmp=ROOT/(name+'.partial')
        shutil.copyfile(CACHE/name,tmp)
        tmp.replace(ROOT/name)
        print('Published',name,flush=True)
    from concurrent.futures import ThreadPoolExecutor
    with ThreadPoolExecutor(2) as pool:
        only={s for s in sys.argv[1:] if s.lower().endswith('.mp4')}
        if only-set(j[0] for j in jobs):raise ValueError('Unknown requested movie')
        def selected(job):
            name=job[0]
            if only and name not in only:return False
            if 'main' in sys.argv:return name=='DeepSeek-ASCII.mp4'
            if 'lyric' in sys.argv:return name in ('DeepSeek-ASCII.mp4','ASCII-Seek.mp4')
            if 'bare' in sys.argv:return name in ('DeepSeek-Linework.mp4','ASCII-Base.mp4')
            return True
        list(pool.map(master,filter(selected,jobs)))
def highlights():
    for i,t in enumerate((5.93,18.43,38.69,56.02,68.73,83.24,97.68,116.73,145.21,156.46,185.9,196.34)):
        raw=subprocess.check_output([FF,'-v','error','-ss',str(t),'-i',str(ROOT/'DeepSeek-ASCII.mp4'),'-frames:v','1','-pix_fmt','rgb24','-f','rawvideo','-'])
        frame=Image.frombytes('RGB',(1920,1080),raw)
        frame.resize((560,315),Image.Resampling.LANCZOS).save(ROOT/f'still{i}.webp',quality=91)
        if not i:sheet=Image.new('RGB',(3*642+2,4*362+2),'#0c1530')
        sheet.paste(frame.resize((640,360),Image.Resampling.LANCZOS),(2+642*(i%3),2+362*(i//3)))
    sheet.save(ROOT/'Storyboard.jpg',quality=94)
def preview():
    # Contiguous extracts with their unaltered local time bases. Join at the next downbeat.
    sources=[(3.873,7.446),(14.97,22.34),(33.412,40.706),(66.601,70.084),(74.045,85.078),(95.465,99.349),(110.9,118.333),(140.44,147.66),(154.01,166.016),(184.54,192.16),(195.37,198.21)]
    args=[FF,'-y','-nostdin','-loglevel','error']
    for a,b in sources:args+=['-ss',str(a),'-t',str(b-a),'-i',str(ROOT/'DeepSeek-ASCII.mp4')]
    graph=[]
    for i,(a,b) in enumerate(sources):
        graph.append(f'[{i}:v]scale=1280:720:flags=lanczos,fps=30,setpts=PTS-STARTPTS[v{i}]')
        graph.append(f'[{i}:a]afade=t=in:st=0:d=0.018,afade=t=out:st={b-a-.04}:d=0.04,asetpts=PTS-STARTPTS[a{i}]')
    graph.append(''.join(f'[v{i}][a{i}]' for i in range(len(sources)))+f'concat=n={len(sources)}:v=1:a=1[original][audio];[original]'+CYAN+",lutyuv=u='max(132,val)':v='min(124,val)'[video]")
    subprocess.run(args+['-filter_complex',';'.join(graph),'-map','[video]','-map','[audio]','-c:v','libx264','-crf','16','-x264-params','chroma-qp-offset=-10','-maxrate','9400k','-bufsize','15M','-preset','fast','-pix_fmt','yuv420p','-c:a','aac','-b:a','192k','-movflags','+faststart',str(ROOT/'ASCII-Preview.mp4')],check=True)
if __name__=='__main__':
    import sys
    if 'video' in sys.argv:encode()
    elif 'preview' in sys.argv:preview()
    elif 'stills' in sys.argv:highlights()
    else:pack();movement()
