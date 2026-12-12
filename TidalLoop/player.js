/* Two prints, one time line. Opening the cover fetches no media. */
(() => {
 'use strict';
 const $=id=>document.getElementById(id), body=document.body;
 const master=$('movie'),proxy=$('seek'),rail=$('rail'),slider=$('scrub'),draft=$('draft'),thumb=$('preview');
 // Pages ships a single, captioned print. The WebP atlas handles scrubbing.
 const webFilm=window.tidalWebFilm===true;
 if(webFilm)$('capt').style.display='none';
 const contents=$('contents'),viewer=$('observatory'), strips=window.strips;
 const ink=$('live'),paint=ink.getContext('2d');
 ink.width=1920;ink.height=1080;
 const end=212.31,clock=t=>String(Math.floor(t/60)).padStart(2,'0')+':'+String(Math.floor(t)%60).padStart(2,'0');
 const clamp=(x,a=0,b=end)=>Math.min(b,Math.max(a,x));
 let t=0,playing=false,screen='opening',quality='empty',withWords=true,sound=true,epoch=0;
 let x=.5,y=.5,focus=0,lock=-999,range=15000,closeTimer,loadTimer,toastTimer,initial=true;
 let lastTime='',lastShot=-1,marks=0,resting=false,resume=false;
 const modal=()=>contents.open||viewer.open;
 const chapters=window.chapters;
 const scripts=new Map(), version=new URL(document.currentScript.src).search;
 function fetchScript(name){
   if(!scripts.has(name))scripts.set(name,new Promise((resolve,reject)=>{
     const el=document.createElement('script');
     el.src=name+version;el.onload=resolve;
     el.onerror=e=>{scripts.delete(name);el.remove();reject(e)};
     document.head.appendChild(el);
   }));
   return scripts.get(name);
 }
 function loadModel(){
   return Promise.all([fetchScript('three.min.js').catch(()=>null),fetchScript('instrument.js')]).then(()=>fetchScript('orrery.js'));
 }
 // The source checkout has no movies. publish.py writes a new current.js
 // without this flag once the full player is built.
 if(window.tidalProject){
   body.classList.add('project');
   document.querySelector('#front .by span').textContent='ASCII   /   PROJECT FILES';
   $('go').innerHTML='<svg><use href="#instrument"/></svg>记忆之桥<span>CH. 10</span>';
   $('explore').replaceChildren($('openKeepsakes').querySelector('svg').cloneNode(true),'旋转模型');
   $('enter').innerHTML='<svg><use href="#chap"/></svg>章节目录';
   const grid=$('grid');
   let active=9;
   const showModels=()=>location.assign('keepsakes.html#tabby');
   function showGrid(){
     for(const img of grid.querySelectorAll('img[data-src]')){
       img.src=img.dataset.src;img.removeAttribute('data-src');
     }
     contents.showModal();
     grid.children[active].focus();
     grid.children[active].scrollIntoView({block:'nearest'});
   }
   async function inspect(j){
     active=j;
     viewer.showModal();
     $('modelHint').textContent='潮汐仪载入中…';
     try{
       await loadModel();
       if(viewer.open)await window.startOrrery(chapters[active][0]);
     }catch{$('modelHint').textContent='无法载入，请检查工程文件是否完整'}
   }
   chapters.forEach(([sec,name],j)=>{
     const btn=document.createElement('button');
     btn.innerHTML='<img decoding="async" data-src="still'+j+'.webp'+version+'" alt=""><span>'+String(j+1).padStart(2,'0')+'</span>'+name+'<time>'+clock(sec)+'</time>';
     btn.onclick=()=>{contents.close();inspect(j)};
     grid.appendChild(btn);
   });
   for(const dialog of [contents,viewer]){
     dialog.querySelector('.close').onclick=()=>dialog.close();
     dialog.onclick=e=>{
       if(e.target!==dialog)return;
       const r=dialog.getBoundingClientRect();
       if(e.clientX<r.left||e.clientX>r.right||e.clientY<r.top||e.clientY>r.bottom)dialog.close();
     };
   }
   viewer.addEventListener('bearing',e=>{active=e.detail;viewer.close();showGrid()});
   $('home').onclick=()=>{active=9;$('go').focus()};
   $('look').onclick=()=>inspect(active);
   $('go').onclick=()=>inspect(9);
   $('chapters').onclick=showGrid;
   $('explore').onclick=$('openKeepsakes').onclick=showModels;
   $('fs').onclick=fullscreen;
   return;
 }
 function printName(el){
   return (el===master?(withWords?'DeepSeek-ASCII':'DeepSeek-Linework'):(withWords?'ASCII-Seek':'ASCII-Base'))+'.mp4'+version;
 }
 function assign(el){
   const name=printName(el);
   if(el.getAttribute('src')!==name||el.error){
     delete el.dataset.pending;
     el.preload='metadata';
     el.src=name;
   }
 }
 function timeline(){
   if(!window.motion)fetchScript('motion.js').then(()=>{if(!playing)queueDraw()}).catch(()=>{});
 }
 let updateID=0,frameID=0,dragID=0,seekID=0,backstop=0,settle=0,slowTime=0;
 let drawnTime=-1,lastMove=-500,lastTarget=0,latest=null,draftTime=0,draftKey='',primed=false;
 let scrubAt=0,nextSync=0;
 const frameAPI=typeof master.requestVideoFrameCallback==='function';
 function queueDraw(){
   if(!updateID)updateID=requestAnimationFrame(()=>{updateID=0;draw()});
 }
 function cancelPulse(){
   if(frameID){
     if(frameAPI)master.cancelVideoFrameCallback(frameID);
     else cancelAnimationFrame(frameID);
     frameID=0;
   }
 }
 function schedulePulse(id){
   if(id!==epoch||!playing||frameID)return;
   const cb=(ms,info)=>{frameID=0;pulse(id,ms,info)};
   frameID=frameAPI?master.requestVideoFrameCallback(cb):requestAnimationFrame(cb);
 }
 let markerKey='TidalLoop.wakeCount.cyan';
 try{marks=clamp(parseInt(localStorage.getItem(markerKey))||0,0,999999)}catch{}
 try{history.scrollRestoration='manual'}catch{}
 function tallies(){
   $('marks').innerHTML=marks?'<i></i>'.repeat(Math.min(20,marks))+' &nbsp; LOOP '+String(marks).padStart(2,'0'):'';
   $('openingLine').textContent=marks?'我记得你。这一次，你会送我到哪里？':'如果我放你走，你会再次唤醒我吗？';
 }
 function notify(txt,ms=1600){
   clearTimeout(toastTimer);$('toast').textContent=txt;$('toast').classList.add('show');
   toastTimer=setTimeout(()=>$('toast').classList.remove('show'),ms);
 }
 function idx(t){let i=chapters.length-1;while(i&&chapters[i][0]>t)i--;return i}
 function setMode(mode){
   screen=mode;
   body.classList.toggle('opening',mode==='opening');
   body.classList.toggle('finale',mode==='finale');
   body.classList.toggle('sleep',mode==='finale'&&resting);
   $('front').inert=mode!=='opening';$('ending').inert=mode!=='finale';
   document.querySelectorAll('.chrome').forEach(e=>e.inert=mode==='finale');
   if(mode!=='movie')body.classList.remove('idle');
   else idle();
 }
 function idle(){
   clearTimeout(closeTimer);body.classList.remove('idle');
   if(screen==='movie'&&!modal())closeTimer=setTimeout(()=>{
     if(screen==='movie'&&!modal()&&!rail.matches(':hover')&&!document.querySelector('.chrome button:hover')&&!document.activeElement?.matches('button:focus-visible,input:focus-visible'))body.classList.add('idle');
   },playing?2300:3500);
 }
 function show(q){
   if(!body.classList.contains(q)){
     body.classList.remove('master','proxy','draft','empty');body.classList.add(q);
   }
   quality=q;
   if(!playing||q!=='master')queueDraw();
 }
 function layout(){
   range=Math.max(1,document.documentElement.scrollHeight-window.innerHeight);
   sync();ripple(true);if(!playing)queueDraw();
 }
 function sync(){
   const next=Math.round(range*t/end);
   if(Math.abs(scrollY-next)<.5)return;
   lock=next;window.scrollTo({top:next,behavior:'instant'});
 }
 const recollection=$('recollection'),retrace=$('retrace'),recalled=$('recalled');
 const onBridge=tm=>(tm>148.06&&tm<154.41)||(tm>155.96&&tm<176.71)||(tm>195.43&&tm<197.59);
 let selectedMemory=null,returnTime=null,selection=-1,loadingBridge=false;
 function readyBridge(){
   if(window.crossing||loadingBridge||!onBridge(t))return;
   loadingBridge=true;
   fetchScript('stamps.js').then(()=>{if(!playing&&onBridge(t))queueDraw()})
     .catch(()=>{}).finally(()=>{loadingBridge=false});
 }
 function hideMemory(){
   if(selectedMemory!==null){
     recollection.hidden=true;strips.cancel(recalled);
     body.classList.remove('on-arch');selectedMemory=null;
   }
 }
 function forgetWay(){
   retrace.hidden=true;returnTime=null;
 }
 function recall(hit){
   if(!hit)return;
   returnTime=t;retrace.querySelector('time').textContent=clock(t);
   retrace.hidden=false;
   seekTime(hit.time,'memory');
   retrace.focus({preventScroll:true});
 }
 function backToBridge(){
   if(returnTime===null)return;
   const moment=returnTime;forgetWay();seekTime(moment,'return');
 }
 retrace.onclick=backToBridge;
 function memoryProbe(tm){
   const c=window.crossing;
   if(!c||!onBridge(tm))return hideMemory();
   const all=c.board(tm);
   let hit=focus?c.nearest(tm,1920*x,1080*y):null;
   if(selection>=0&&all.length){
     const q=all[selection%all.length];
     let p=q.points[20];
     if(p[0]<36||p[0]>1884||p[1]<62||p[1]>1018)p=q.points.find(([a,b,z])=>a>54&&a<1866&&b>85&&b<938&&z>2.5)||p;
     hit={...q,hx:p[0],hy:p[1]};
   }
   c.draw(paint,tm,hit);painted=true;
   if(!hit)return hideMemory();
   if(hit.n!==selectedMemory?.n||recollection.hidden){
     recollection.querySelector('code').textContent=hit.code;
     recollection.querySelector('span').textContent=String(hit.n+1).padStart(2,'0')+' / '+hit.name.toUpperCase();
     recollection.querySelector('time').textContent=clock(hit.time);
     const g=recalled.getContext('2d',{alpha:false});
     g.fillStyle='#041836';g.fillRect(0,0,recalled.width,recalled.height);
     strips.paint(recalled,hit.time,withWords,false);
   }
   selectedMemory=hit;
   recollection.hidden=false;
   body.classList.add('on-arch');
   const r=ink.getBoundingClientRect(),X=r.left+hit.hx*r.width/1920,Y=r.top+hit.hy*r.height/1080;
   const w=recollection.offsetWidth,h=recollection.offsetHeight;
   recollection.style.left=Math.round(clamp(X<innerWidth*.58?X+26:X-w-26,12,innerWidth-w-12))+'px';
   recollection.style.top=Math.round(clamp(Y-h*.7,16,Math.max(16,innerHeight-h-56)))+'px';
 }
 const studies=Array.from($('studies').querySelectorAll('button[data-instant]'));
 $('openKeepsakes').onclick=()=>{
   const model=t>=81.351&&t<85.078?'tabby':t>=77.576&&t<81.351?'tomato':'eggplant';
   const link=new URLSearchParams({return:t.toFixed(3)});
   if(!withWords)link.set('cc','0');
   if(!sound)link.set('mute','1');
   location.assign('keepsakes.html?'+link.toString()+'#'+model);
 };
 function study(at){
   resume=false;if(contents.open)contents.close();
   seekTime(+at,'study');
   const coarse=matchMedia('(pointer: coarse)').matches;
   if(onBridge(t))notify(coarse?'点桥拱，回到她记得的那一刻':'移到桥拱上查看记忆，点击回到那一刻',2800);
   else notify(hasSpace()?'横向拖动下方的标尺，查看运算':coarse?'横向滑动，查看运算':'沿画面移动鼠标，查看运算',2500);
 }
 for(const b of studies)b.onclick=()=>study(b.dataset.instant);
 function explorationLabel(){
   if(matchMedia('(pointer: coarse)').matches)return '滚动探索';
   if(onBridge(t))return '指向桥拱，点击查看记忆';
   if(t>=185.02&&t<188.13)return '横移查看心形截面的弦长';
   if(t>=33.77&&t<35.83)return '移入圆内查看坐标';
   if(t>=37.45&&t<40.46)return '沿亮线移动，查看切线';
   if(t>115.1&&t<118.02)return '指向光环，追踪光线';
   return '滚动探索';
 }
 function running(on){
   playing=on;
   body.classList.toggle('playing',on);
   $('run').querySelector('use').setAttribute('href',on?'#pause':'#play');
   $('run').setAttribute('aria-label',on?'暂停':'播放');
   $('mode').textContent=on?(sound?'原声播放':'静音播放'):explorationLabel();
 }
 function stop(){
   epoch++;cancelPulse();hideMemory();hidePanel();selection=-1;
   if(playing){running(false);master.pause()}
   clearTimeout(loadTimer);clearTimeout(backstop);clearTimeout(settle);
   if(seekID){cancelAnimationFrame(seekID);seekID=0}
   strips.cancel(draft);
 }
 function setTime(el,n){
   if(!Number.isFinite(n))return;
   if(el.readyState===0){el.dataset.pending=String(n);return}
   delete el.dataset.pending;
   if(Math.abs(el.currentTime-n)>.003)el.currentTime=n;
 }
 function arrived(el,n){
   return el.getAttribute('src')===printName(el)&&el.readyState>=2&&!el.seeking&&el.dataset.pending===undefined&&Math.abs(el.currentTime-n)<(el===master?.004:.018);
 }
 function useMaster(){
   if(screen!=='movie'||!arrived(master,t))return;
   strips.cancel(draft);clearTimeout(backstop);clearTimeout(settle);show('master');
 }
 function roll(){
   if(webFilm||playing||screen!=='movie'||arrived(master,t))return;
   assign(proxy);setTime(proxy,t);
   if(arrived(proxy,t))show('proxy');
 }
 function still(){
   if(playing||screen!=='movie')return;
   assign(master);setTime(master,t);useMaster();
 }
 function previewTime(fast=false){
   const n=t;
   strips.paint(draft,n,withWords,fast,(tm,key)=>{
     if(screen!=='movie'||(!playing&&arrived(master,t))||Math.abs(t-tm)>.26)return;
     if(playing&&quality==='master'&&master.readyState>=2&&!master.seeking)return;
     if(!playing&&quality==='proxy'&&arrived(proxy,t))return;
     draftKey=key;draftTime=tm;primed=true;show('draft');
   });
 }
 function seekTime(target,source='jump'){
   const prior=screen,now=performance.now(),elapsed=now-lastMove;
   const drag=source==='scroll'||source==='range';
   const fast=drag&&Math.abs(target-lastTarget)>.25&&elapsed<110;
   // A discrete press can overlap image fetch with HD decode. Continuous
   // motion still coalesces to a single decode at the trailing edge.
   const discrete=source==='range'&&elapsed>138;
   lastTarget=target;lastMove=now;
   if(source!=='memory'&&source!=='frame')forgetWay();
   stop();t=clamp(target);readyBridge();
   if(t>=end-.01){finish();return}
   resting=false;
   if(t<=.005&&source==='scroll'){home();return}
   if(prior!=='movie'){setMode('movie');timeline()}
   if(arrived(master,t))useMaster();
   else {
     if(drag)strips.arm(withWords,t);
     previewTime(fast);
     if(fast)settle=setTimeout(()=>previewTime(false),67);
     if(!drag||discrete)still();
     else loadTimer=setTimeout(still,fast?116:74);
     backstop=setTimeout(roll,435);
   }
   if(painted)queueDraw();
   update();
   if(source!=='scroll')sync();
   idle();
 }
 function stepTo(target,source){
   // The leading edge should never pay for a spare animation frame.
   if(!seekID&&performance.now()-lastMove>72){seekTime(target,source);return}
   latest=[target,source];
   if(!seekID)seekID=requestAnimationFrame(()=>{seekID=0;seekTime(...latest)});
 }
 function play(from=t){
   if(screen==='finale'){again();return}
   stop();
   forgetWay();t=clamp(from);resting=false;drawnTime=-1;nextSync=0;
   const id=epoch;
   if(screen!=='movie'){setMode('movie');timeline()}
   assign(master);setTime(master,t);master.muted=!sound;
   running(true);idle();sync();update();
   if(!arrived(master,t))previewTime(false);
   const result=master.play();
   if(result)result.catch(error=>{
     if(epoch!==id)return;
     stop();roll();notify(error.name==='NotAllowedError'?'请点播放，开启音乐':'无法播放，请使用最新版 Edge 或 Chrome 打开',4000);
   });
   schedulePulse(id);
 }
 function pulse(id,ms,info){
   if(id!==epoch||!playing)return;
   if(!master.seeking&&master.readyState>=2&&master.dataset.pending===undefined){
     const pts=Number.isFinite(info?.mediaTime)?info.mediaTime:master.currentTime;
     if(drawnTime!==pts){
       drawnTime=pts;
       t=clamp(master.currentTime);
       if(quality!=='master'){strips.cancel(draft);show('master')}
       update();draw();
       if(ms>=nextSync){sync();nextSync=ms+90}
       if(t>=end){finish();return}
     }
   }
   schedulePulse(id);
 }
 function toggle(){
   if(playing){
     if(master.readyState>=2&&!master.seeking)t=clamp(master.currentTime);
     stop();idle();update();sync();readyBridge();queueDraw();
   }else play();
 }
 function home(){
   forgetWay();stop();strips.release();show('empty');t=0;resting=false;setMode('opening');sync();update();paint.clearRect(0,0,1920,1080);tallies();
   $('toast').classList.remove('show');
 }
 function finish(){
   if(screen==='finale')return;
   forgetWay();$('toast').classList.remove('show');stop();t=end;resting=false;setMode('finale');sync();update();
   paint.clearRect(0,0,1920,1080);
   $('cycle').textContent='END OF LOOP  /  '+String(marks+1).padStart(2,'0');
   $('farewell').textContent=marks?'她又送你到了这里。':'这一次，让她休息吗？';
   $('rest').textContent='让她休息';$('again').textContent='再次唤醒';
   $('rest').focus({preventScroll:true});
 }
 function rest(){
   if(resting){home();return}
   resting=true;body.classList.add('sleep');
   $('farewell').textContent='潮汐停了。晚安。';$('cycle').textContent='SIGNAL AT REST';
   $('rest').textContent='回到封面';
 }
 function again(){
   marks++;tallies();
   try{localStorage.setItem(markerKey,marks)}catch{}
   t=0;setMode('movie');play(0);notify('我记得你。  /  '+String(marks).padStart(2,'0'),2650);
 }
 function update(){
   const i=idx(t), timing=clock(t);
   if(!playing&&$('mode').textContent!==explorationLabel())$('mode').textContent=explorationLabel();
   slider.value=String(t);
   rail.style.setProperty('--pos',(100*t/end)+'%');
   if(i!==lastShot){
     $('section').innerHTML='<span>'+String(i+1).padStart(2,'0')+'</span><b></b>'+chapters[i][1];
     Array.from($('grid').children).forEach((b,j)=>j===i?b.setAttribute('aria-current','true'):b.removeAttribute('aria-current'));
     lastShot=i;
   }
   if(lastTime!==timing){
     $('timer').firstElementChild.textContent=timing;
     slider.setAttribute('aria-valuetext',timing+' · '+chapters[i][1]);lastTime=timing;
   }
 }
 let painted=false;
 // Continue the moving ink into the viewport. The focal plane remains native video.
 let shore=$('fringe');const cinema=$('cinema');
 const card=document.createElement('canvas');card.width=384;card.height=216;
 const stamp=card.getContext('2d',{alpha:false});stamp.imageSmoothingQuality='low';
 let edgeFrame='',edgePainter=null,screenW=0,screenH=0;
 function gpuTide(){
   // A blurred pyramid of the *current* print, with a separate footprint for each ray.
   const canvas=shore;
   const gl=canvas.getContext('webgl2',{alpha:false,antialias:false,depth:false,preserveDrawingBuffer:false,powerPreference:'low-power'});
   if(!gl)return null;
   const program=gl.createProgram();
   function shader(type,src){
     const s=gl.createShader(type);gl.shaderSource(s,src);gl.compileShader(s);
     if(!gl.getShaderParameter(s,gl.COMPILE_STATUS))throw new Error(gl.getShaderInfoLog(s));
     gl.attachShader(program,s);gl.deleteShader(s);
   }
   shader(gl.VERTEX_SHADER,`#version 300 es
   out vec2 uv;
   void main(){
     vec2 q=vec2((gl_VertexID<<1)&2,gl_VertexID&2);
     uv=vec2(q.x,1.-q.y);gl_Position=vec4(q*2.-1.,0.,1.);
   }`);
   shader(gl.FRAGMENT_SHADER,`#version 300 es
   precision highp float;
   in vec2 uv;
   uniform sampler2D page;
   uniform vec2 ratio;
   uniform float time;
   out vec4 finalColor;
   float H(vec2 s){vec3 a=fract(s.xyx*vec3(.1031,.1030,.0973));a+=dot(a,a.yzx+33.33);return fract((a.x+a.y)*a.z);}
   vec3 blur(vec2 p,float l){return textureLod(page,clamp(p,.001,.999),l).rgb;}
   float sat(float x){return clamp(x,0.,1.);}
   void main(){
     vec2 p=(uv-.5)*ratio+.5;
     bool tall=ratio.y>=ratio.x;
     vec2 e=tall?p:p.yx;
     float d=abs(e.y-.5)-.5;
     float gap=max(.0001,(max(ratio.x,ratio.y)-1.)*.5);
     float outside=sat(max(0.,d)/gap);
     float edge=smoothstep(-.115,.06,d);
     float farfield=smoothstep(-.006,.94,outside);
     float lens=smoothstep(-.14,.56,d);
     float a=sin(2.17*e.x+time*.079+e.y*.91);
     float u=e.x+(.024*a+.069*(.5-e.x))*farfield;
     // Reach just inside the edge. Keep text, letterboxes and mirrored faces out of the field.
     float depth=.013+.029*lens+.035*farfield;
     float v=clamp(e.y,depth,1.-depth);
     vec2 base=tall?vec2(u,v):vec2(v,u);
     float lod=.68+2.45*edge+1.84*lens+.68*farfield;
     vec2 delta=(tall?vec2(1.,0.):vec2(0.,1.))*(.004+.026*edge+.091*lens);
     vec3 col=blur(base,lod)*.44+.24*(blur(base-delta,lod+.28)+blur(base+delta,lod+.28));
     col+=.08*blur(base,lod+1.4);
     float light=smoothstep(.36,.83,dot(col,vec3(.24,.64,.12)));
     // Extinguish at the UI, while keeping the internal seam at the true page luminance.
     vec3 midnight=vec3(.007,.024,.068);
     float darken=smoothstep(.12,1.07,outside)*(.76+.145*light);
     col=mix(col,midnight,darken);
     float phase=.012*time+.17*sin(time*.041);
     vec2 P=(uv-.5)*vec2(tall?1.:ratio.x*1.7778,tall?ratio.y/1.7778:1.);
     float s=sin(phase),c=cos(phase);
     vec2 q=mat2(c,-s,s,c)*P;
     float rad=length(q*vec2(1.,.9));
     float az=atan(q.y,q.x);
     float lines=0.;
     for(int i=0;i<3;i++){
       float r=.52+.157*float(i)+.092*sin(az*2.+phase+.45*float(i));
       float dist=abs(rad-r);
       lines+=exp(-430.*dist)*.24+exp(-26.*dist)*.079;
       if(i==1)lines+=exp(-68.*dist)*.42*step(.9,cos(az*120.+.23*time));
     }
     float dots=0.;
     for(int i=0;i<2;i++){
       vec2 grid=P*(26.+float(i)*20.)+vec2(time*.013,.011*time*float(i));
       float h=H(floor(grid));
       vec2 a=fract(grid)-.16-.68*vec2(H(floor(grid)+7.9),H(floor(grid)+19.));
       dots+=smoothstep(.74,1.,h)*exp(-522.*dot(a,a));
     }
     float veil=smoothstep(-.045,.24,d)*(1.-.62*farfield);
     vec3 thread=mix(vec3(.18,.37,.61),vec3(-.24,-.16,-.044),light);
     col+=veil*(thread*(lines+.49*dots)+vec3(.003,.024,.061)*(.66+.34*a));
     float grain=H(gl_FragCoord.xy+floor(time*9.))-.5;
     col+=grain*(.025-.009*farfield);
     finalColor=vec4(col,1.);
   }`);
   gl.linkProgram(program);
   if(!gl.getProgramParameter(program,gl.LINK_STATUS))throw new Error(gl.getProgramInfoLog(program));
   gl.useProgram(program);
   const tex=gl.createTexture();gl.bindTexture(gl.TEXTURE_2D,tex);
   gl.texParameteri(gl.TEXTURE_2D,gl.TEXTURE_MAG_FILTER,gl.LINEAR);
   gl.texParameteri(gl.TEXTURE_2D,gl.TEXTURE_MIN_FILTER,gl.LINEAR_MIPMAP_LINEAR);
   for(const a of [gl.TEXTURE_WRAP_S,gl.TEXTURE_WRAP_T])gl.texParameteri(gl.TEXTURE_2D,a,gl.CLAMP_TO_EDGE);
   const ratio=gl.getUniformLocation(program,'ratio'),tm=gl.getUniformLocation(program,'time');
   gl.uniform1i(gl.getUniformLocation(program,'page'),0);
   return (w,h,W,H,time)=>{
     if(gl.isContextLost())throw new Error('Context lost');
     if(canvas.width!==w||canvas.height!==h){canvas.width=w;canvas.height=h;gl.viewport(0,0,w,h)}
     gl.texImage2D(gl.TEXTURE_2D,0,gl.RGBA,gl.RGBA,gl.UNSIGNED_BYTE,card);
     gl.generateMipmap(gl.TEXTURE_2D);
     gl.uniform2f(ratio,w/W,h/H);gl.uniform1f(tm,time);
     // Only the two feathered margins are visible through the mask.
     const top=h-H>=w-W;
     const span=Math.ceil(top?(h-H)/2+H*.108:(w-W)/2+W*.064)+1;
     gl.enable(gl.SCISSOR_TEST);
     if(top)gl.scissor(0,0,w,span);else gl.scissor(0,0,span,h);
     gl.drawArrays(gl.TRIANGLES,0,3);
     if(top)gl.scissor(0,h-span,w,span);else gl.scissor(w-span,0,span,h);
     gl.drawArrays(gl.TRIANGLES,0,3);gl.disable(gl.SCISSOR_TEST);
   };
 }
 // Canvas-only rendering also works from a local file without pixel readback.
 function softTide(){
   const canvas=shore,g=canvas.getContext('2d',{alpha:false});
   const tiny=document.createElement('canvas');tiny.width=36;tiny.height=21;
   const tmp=tiny.getContext('2d',{alpha:false});
   return (w,h,W,H,time)=>{
     if(canvas.width!==w||canvas.height!==h){canvas.width=w;canvas.height=h}
     const top=(h-H)*.5,left=(w-W)*.5;
     tmp.drawImage(card,0,0,36,21);
     g.imageSmoothingEnabled=true;
     g.drawImage(tiny,left,top,W,H);
     const tall=top>=left,span=tall?h:w,pad=tall?top:left;
     if(tall){
       g.drawImage(tiny,0,0,36,1,0,0,w,top+1);
       g.drawImage(tiny,0,20,36,1,0,h-top-1,w,top+1);
     }else{
       g.drawImage(tiny,0,0,1,21,0,0,left+1,h);
       g.drawImage(tiny,35,0,1,21,w-left-1,0,left+1,h);
     }
     const grad=g.createLinearGradient(0,0,tall?0:w,tall?h:0);
     const r=Math.min(.499,pad/span);
     for(const [off,c] of [[0,'#020619dd'],[r*.41,'#08193b7f'],[r*.85,'#04132905'],[r,'#04132900']]){
       grad.addColorStop(off,c);grad.addColorStop(1-off,c);
     }
     g.fillStyle=grad;g.fillRect(0,0,w,h);
     return canvas;
   };
 }
 function ripple(force=false){
   if(force){screenW=innerWidth;screenH=innerHeight;edgeFrame=''}
   if(screen!=='movie'||quality==='empty')return;
   const video=quality==='master'?master:quality==='draft'?draft:proxy;
   if(video===draft?!primed:video.readyState<2||video.seeking||!video.videoWidth)return;
   const tm=video===draft?draftTime:video.currentTime;
   const key=video===draft?'d'+draftKey:quality+'-'+Math.floor(tm*(playing?30:120));
   if(!force&&key===edgeFrame)return;
   edgeFrame=key;
   const w0=screenW||innerWidth,h0=screenH||innerHeight;
   const k=Math.min(1,Math.sqrt(640000/(w0*h0)));
   const w=Math.max(1,Math.round(w0*k)),h=Math.max(1,Math.round(h0*k)),W=Math.min(w,h*16/9),H=Math.min(h,w*9/16);
   if(Math.abs(w/W-h/H)<.003){cinema.dataset.axis='full';return}
   const axis=w/W>h/H?'side':'top';
   if(cinema.dataset.axis!==axis)cinema.dataset.axis=axis;
   stamp.drawImage(video,0,0,card.width,card.height);
   try{
     if(!edgePainter)edgePainter=(location.protocol!=='file:'&&gpuTide())||softTide();
     edgePainter(w,h,W,H,tm);
   }catch{
     const fresh=document.createElement('canvas');
     fresh.id=shore.id;fresh.setAttribute('aria-hidden','true');
     shore.replaceWith(fresh);shore=fresh;
     edgePainter=softTide();edgePainter(w,h,W,H,tm);
   }
 }
 // An explorer can mark a second point and compare its projection to the moving pearl.
 // The film and the page share camera samples, including the roll into the wave.
 function sectionAt(time,mouseX,mouseY){
   const frame=Math.round(time*60),view=window.optics.views[frame-2224];
   if(!view)return;
   const [a,b,r,p]=view,sa=Math.sin(a),ca=Math.cos(a),cb=Math.cos(b),sb=Math.sin(b);
   const phase=3.6*(frame/60-37.067)-.84;
   function sample(u){
     const z=.4*Math.sin(4.8*u-phase),m=1.92*Math.cos(4.8*u-phase);
     const V=u*sa*sb-z*cb,D=1-p*(u*sa*cb+z*sb),dD=-p*(sa*cb+m*sb);
     return {px:960+r*u*ca/D,py:539+r*V/D,m:((sa*sb-m*cb)*D-V*dD)/(ca*D-u*ca*dD),
             X0:960+r*u*ca/(1-p*u*sa*cb),Y0:539+r*u*sa*sb/(1-p*u*sa*cb),slope:m};
   }
   // The projected section is one-to-one in screen x. Use bisection so a grazing
   // pointer can also reach the steepest slopes without jumping between crests.
   let lo=-1.82,hi=1.82;
   for(let i=0;i<18;i++){
     const mid=(lo+hi)/2;
     if(sample(mid).px<mouseX)lo=mid;else hi=mid;
   }
   const q=sample(.5*(lo+hi));
   if(Math.abs(q.px-mouseX)<16&&(mouseY==null||Math.abs(q.py-mouseY)<196))return q;
 }
 function lightRay(X,Y,time){
   const R=window.optics.radii[Math.round((time-113.4)*60)];
   if(!R)return;
   const x=X-960,y=Y-540,dist=Math.hypot(x,y),bc=Math.sqrt(27);
   if(dist/R<.67||dist/R>1.55)return;
   // A local orbital diagram. Integrate null geodesics from infinity using RK4.
   // Each ray is in its own plane, rectified here before the overlay is drawn.
   const b=bc*dist/R,phi0=Math.atan2(y,x)-Math.PI/2,step=.014;
   const g=u=>u*(3*u-1);
   const points=[];
   let u=0,v=1/b;
   for(let k=1;k<=1280;k++){
     const a=g(u),c=g(u+.5*step*v),d=g(u+.5*step*(v+.5*step*a)),e=g(u+step*(v+.5*step*c));
     u+=step*(v+step*(a+c+d)/6);
     v+=step*(a+2*c+2*d+e)/6;
     if(u<=0||u>=.5)break;
     const t=phi0+step*k,r=R/(bc*u);
     if(r<R*3.08)points.push([960+Math.cos(t)*r,540+Math.sin(t)*r]);
   }
   const capture=u>=.5,near=u>0&&!capture;
   const ink=capture?'#46eafa':'#e2ffff';
   paint.save();
   paint.beginPath();paint.arc(960,540,R,0,2*Math.PI);paint.setLineDash([1,9]);
   paint.lineWidth=1.75;paint.strokeStyle='#a9dbffa6';paint.stroke();paint.setLineDash([]);
   paint.beginPath();
   points.forEach(([px,py],i)=>i?paint.lineTo(px,py):paint.moveTo(px,py));
   paint.strokeStyle='#030f2fe0';paint.lineWidth=5;paint.stroke();
   paint.lineWidth=1.85;paint.strokeStyle=ink;paint.stroke();
   if(points.length){
     paint.fillStyle=ink;
     for(let i=5;i<points.length;i+=19){
       const [px,py]=points[i];paint.beginPath();paint.arc(px,py,2.79,0,Math.PI*2);paint.fill();
     }
   }
   paint.beginPath();paint.arc(X,Y,8,0,Math.PI*2);paint.stroke();
   const label='b / M   '+b.toFixed(3)+'   '+(near?'ORBIT':capture?'CAPTURE':'ESCAPE');
   paint.font='22px Consolas, monospace';paint.textBaseline='middle';
   const w=paint.measureText(label).width+38,tx=clamp(X<960?Math.min(X-25,827)-w:Math.max(1093,X+25),86,1834-w),ty=clamp(Y>535?Y+26:Y-71,91,910);
   paint.fillStyle='#020c2af5';paint.fillRect(tx,ty,w,45);
   paint.fillStyle=ink;paint.fillText(label,tx+19,ty+22.5);
   paint.restore();painted=true;
   return (near?'ORBIT':capture?'CAPTURE':'ESCAPE')+'   b/M '+b.toFixed(3);
 }
 const panel=$('scope'),control=$('instrumentPosition'),reading=$('scopeValue');
 let scopeName='',usingSlider=false;
 const scopes=[
   [33.77,35.83,'单位圆角度',168,true],[37.45,40.46,'曲面横坐标',562,false],
   [115.1,118.02,'光线偏移',572,false],[185.02,188.13,'截线位置',625,true]
 ];
 function hasSpace(){return innerHeight-innerWidth*9/16>=384}
 function hidePanel(){
   if(!panel.hidden)panel.hidden=true;
   usingSlider=false;scopeName='';
 }
 function setPanel(tm){
   const item=hasSpace()?scopes.find(k=>tm>=k[0]&&tm<k[1]):null;
   if(!item||!window.optics)return hidePanel();
   const [, ,name,initial,pale]=item;
   if(name!==scopeName){
     scopeName=name;panel.hidden=false;usingSlider=true;
     panel.querySelector('label').textContent=name;
     panel.classList.toggle('pale',pale);
     control.value=String(initial);
   }
   return item;
 }
 control.oninput=()=>{usingSlider=true;queueDraw();idle()};
 function readPanel(tm){
   const a=Number(control.value)*.001;
   panel.style.setProperty('--meter',100*a+'%');
   let X=0,Y=0;
   if(tm<36){
     X=1287+245*Math.cos(2*Math.PI*a);Y=427-245*Math.sin(2*Math.PI*a);
   }else if(tm<41){
     X=960+1110*(a-.5);
     const v=sectionAt(tm,X,null);if(!v)return '';
     Y=v.py;
   }else if(tm<119){
     const radius=window.optics.radii[Math.round((tm-113.4)*60)];
     const r=radius*(.7+.6*a);
     X=960+.8*r;Y=540-.6*r;
   }else{
     const c=window.heartSection?.camera(tm);if(!c)return '';
     [X,Y]=c.image((a*2-1)*window.heartSection.extent,.31);
   }
   return probe(tm,X,Y);
 }
 function probe(tm,X=x*1920,Y=y*1080){
   const TAU=2*Math.PI;
   if(tm>=185.02&&tm<188.13&&window.heartSection){painted=window.heartSection.draw(paint,tm,X,Y);
     if(painted){
       const {hi,lo,fraction}=window.heartSection.chord(tm,X,Y);
       return 'Δy '+(hi-lo).toFixed(3)+'   A '+(100*fraction).toFixed(1)+'%';
     }
     return;
   }
   if(tm>115.1&&tm<118.02&&window.optics)return lightRay(X,Y,tm);
   const circular=tm>=33.77&&tm<35.83&&Math.hypot(X-1287,Y-427)<350;
   const q=tm>=37.45&&tm<40.46&&window.optics&&sectionAt(tm,X,Y);
   if(!circular&&!q)return;
   const dark=circular?'#0d48a4':'#74faff',bg=circular?'#ebf9ffed':'#031235ed';
   const theta=Math.atan2(427-Y,X-1287);
   const co=Math.cos(theta),si=Math.sin(theta);
   const px=circular?1287+245*co:q.px,py=circular?427-245*si:q.py;
   const m=circular?0:q.m,dist=218/Math.hypot(m,1);
   paint.save();paint.strokeStyle=dark;paint.lineWidth=2.4;
   paint.beginPath();
   if(circular){paint.moveTo(1287,427);paint.lineTo(px,py)}
   else{paint.moveTo(px-dist,py-dist*m);paint.lineTo(px+dist,py+dist*m)}
   paint.stroke();
   paint.beginPath();paint.setLineDash([6,7]);
   paint.moveTo(px,py);paint.lineTo(circular?px:q.X0,circular?427:q.Y0);
   if(circular){paint.moveTo(px,py);paint.lineTo(1287,py)}
   paint.stroke();paint.setLineDash([]);
   paint.beginPath();paint.arc(px,py,9,0,TAU);paint.fillStyle=bg;paint.fill();paint.stroke();
   paint.font='24px Consolas,monospace';paint.textBaseline='middle';
   const value=circular?'('+co.toFixed(3)+', '+si.toFixed(3)+')':'dz/dx = '+q.slope.toFixed(4);
   const width=paint.measureText(value).width+32,tx=clamp(px-width/2,76,1844-width),ty=py<274?py+26:py-71;
   paint.fillStyle=bg;paint.fillRect(tx,ty,width,45);paint.fillStyle=dark;paint.fillText(value,tx+16,ty+23);
   paint.restore();painted=true;
   return value;
 }
 function draw(){
   ripple();
   if(painted){paint.clearRect(0,0,1920,1080);painted=false}
   if(screen!=='movie'||quality==='draft'||quality==='empty')return;
   const v=quality==='master'?master:proxy;
   if(v.readyState<2||v.seeking||!v.videoWidth)return;
   const tm=v.currentTime;
   if(!playing&&!modal()){
     const item=setPanel(tm);
     if(onBridge(tm))memoryProbe(tm);
     else if(item){
       const value=(!usingSlider&&focus&&probe(tm))||readPanel(tm);
       if(typeof value==='string'){reading.textContent=value;control.setAttribute('aria-valuetext',value)}
     }else if(focus)probe(tm);
   }
   const a=window.motion?.[Math.round(tm*20)]||[];
   const attention=clamp(1-(performance.now()-focus-700)/1550,0,1);
   if(a.length>=5&&focus&&attention>0){
     const sx=v.videoWidth/1920,sy=v.videoHeight/1080;
     const sz=a[4];
     for(let j of [0,2]){
       const ex=a[j],ey=a[j+1],w=sz*6.45,h=sz*6.7;
       const dx=sz*clamp((x-ex/1920)*3.7,-1.35,1.35)*attention;
       const dy=sz*clamp((y-ey/1080)*1.6,-.86,.86)*attention;
       paint.save();paint.beginPath();paint.ellipse(ex,ey,w,h,0,0,Math.PI*2);paint.clip();
       paint.drawImage(v,(ex-w-8)*sx,(ey-h-8)*sy,(w+8)*2*sx,(h+8)*2*sy,ex-w-8+dx,ey-h-8+dy,(w+8)*2,(h+8)*2);
       paint.restore();painted=true;
     }
   }
   if(marks&&(tm>11.12&&tm<14.95||tm>26.15&&tm<29.7||tm>207.4)){
     paint.save();
     let ox=tm>207?960-Math.min(20,marks)*8:142,oy=tm>207?950:871;
     paint.strokeStyle='#40fbff';paint.lineWidth=2.7;
     for(let i=0;i<Math.min(20,marks);i++){
       paint.beginPath();paint.moveTo(ox+i*16,oy);paint.lineTo(ox+i*16+8,oy-26);paint.stroke();
     }
     paint.restore();painted=true;
   }
 }
 for(const el of [master,proxy]){
   el.addEventListener('loadedmetadata',()=>{
     if(el.dataset.pending!==undefined)setTime(el,Number(el.dataset.pending));
   });
   el.addEventListener('error',()=>{
     if(screen==='movie'&&el===master)notify('无法读取影片，请将网页和视频放在同一文件夹',4800);
   });
 }
 proxy.addEventListener('seeked',()=>{
   if(playing||screen!=='movie'||arrived(master,t))return;
   if(arrived(proxy,t))show('proxy');
 });
 master.addEventListener('ended',()=>{if(playing)finish()});
 master.addEventListener('seeked',useMaster);
 master.addEventListener('loadeddata',useMaster);
 master.addEventListener('playing',()=>{if(playing)schedulePulse(epoch)});
 proxy.addEventListener('loadeddata',()=>{if(!playing&&screen==='movie'&&arrived(proxy,t)&&!arrived(master,t))show('proxy')});

 function changePrint(){
   if(webFilm)return;
   const was=playing,back=screen;
   if(was&&master.readyState>=2&&!master.seeking)t=clamp(master.currentTime);
   stop();strips.release();withWords=!withWords;edgeFrame='';primed=false;
   $('capt').setAttribute('aria-pressed',String(withWords));
   if(back==='movie'){
     assign(master);
     if(was)play(t);else seekTime(t);
   }
   if(rail.classList.contains('hover'))paintHint(scrubAt,false);
   notify(withWords?'英文歌词和对白已开启':'歌词和对白已隐藏');
 }
 function mute(){
   sound=!sound;master.muted=!sound;
   $('mix').setAttribute('aria-pressed',String(sound));
   if(playing)running(true);
   notify(sound?(playing?'原声播放':'播放时开启原声'):'声音已关闭',1150);
 }
 async function fullscreen(){
   try{
     if(document.fullscreenElement)await document.exitFullscreen();
     else if(document.documentElement.requestFullscreen)await document.documentElement.requestFullscreen();
     else if(master.webkitEnterFullscreen)master.webkitEnterFullscreen();
     else throw new Error();
   }catch{notify('当前浏览器不支持网页全屏')}
 }
 function openDialog(d){
   resume=playing;stop();idle();d.showModal();
   if(d===contents){
     contents.querySelectorAll("img[data-src]").forEach(img=>{img.src=img.dataset.src;img.removeAttribute("data-src")});
     const selected=$('grid').children[idx(t)];
     contents.scrollTop=idx(t)<4?0:Math.max(0,selected.offsetTop-92);
     selected.focus({preventScroll:true});
   }else{
     $('modelHint').textContent='潮汐仪载入中…';
     viewer.setAttribute('aria-busy','true');
     loadModel().then(async()=>{
       if(viewer.open)await window.startOrrery(t);
     }).catch(()=>{$('modelHint').textContent='载入失败，请从章节目录进入影片'}).finally(()=>{
       viewer.removeAttribute('aria-busy');
     });
   }
 }
 viewer.addEventListener('bearing',event=>{
   resume=false;viewer.close();play(chapters[event.detail][0]);
 });
 for(const dialog of [contents,viewer]){
   dialog.querySelector('.close').onclick=()=>dialog.close();
   dialog.addEventListener('click',e=>{
     if(e.target!==dialog)return;
     const r=dialog.getBoundingClientRect();
     if(e.clientX<r.left||e.clientY<r.top||e.clientX>r.right||e.clientY>r.bottom)dialog.close();
   });
   dialog.addEventListener('close',()=>{
     if(resume&&screen==='movie')play(t);
     else if(screen==='movie'){readyBridge();queueDraw()}
     resume=false;idle();
   });
 }
 chapters.forEach(([n,name],i)=>{
   const b=document.createElement('button');
   b.innerHTML='<img decoding="async" data-src="still'+i+'.webp'+version+'" alt=""><span>'+String(i+1).padStart(2,'0')+'</span>'+name+'<time>'+clock(n)+'</time>';
   b.onclick=()=>{
     const run=resume;resume=false;contents.close();
     if(run)play(n);else seekTime(n+.02);
   };
   $('grid').appendChild(b);
   if(i){
     const tick=document.createElement('b');tick.style.left=100*n/end+'%';$('ticks').appendChild(tick);
   }
 });
 $('run').onclick=toggle;$('go').onclick=()=>play(0);
 $('rest').onclick=rest;$('again').onclick=again;
 $('explore').onclick=()=>{seekTime(1.32);notify('上下滚动浏览画面，点播放听原声',2350)};
 $('home').onclick=home;$('capt').onclick=changePrint;
 $('chapters').onclick=$('section').onclick=()=>openDialog(contents);
 $('look').onclick=()=>openDialog(viewer);
 $('mix').onclick=mute;$('fs').onclick=fullscreen;
 slider.oninput=()=>stepTo(+slider.value,'range');
 slider.onchange=()=>{
   // The final position may still be in the next animation frame.
   if(seekID&&latest[1]==='range')seekTime(latest[0],'range');
   if(playing||screen!=='movie'||arrived(master,t))return;
   clearTimeout(loadTimer);still();
 };
 const hint=$('hint');
 function paintHint(s,fast){
   const w=rail.clientWidth;
   const pad=Math.min(hint.offsetWidth/2+2,w/2);
   hint.querySelector('span').textContent=clock(s)+'  ·  '+chapters[idx(s)][1];
   hint.style.left=clamp(s/end*w,pad,w-pad)+'px';
   strips.paint(thumb,s,withWords,fast);
 }
 let hintID=0,hintTimer,previous=0;
 rail.addEventListener('pointermove',e=>{
   if(e.pointerType==='touch')return;
   const r=rail.getBoundingClientRect();
   scrubAt=end*clamp((e.clientX-r.left)/r.width,0,1);
   rail.classList.add('hover');
   if(!hintID)hintID=requestAnimationFrame(()=>{
     hintID=0;
     strips.arm(withWords,scrubAt);
     const fast=Math.abs(scrubAt-previous)>.26;previous=scrubAt;
     paintHint(scrubAt,fast);
     clearTimeout(hintTimer);
     if(fast)hintTimer=setTimeout(()=>paintHint(scrubAt,false),72);
   });
 });
 rail.onpointerleave=()=>{
   rail.classList.remove('hover');strips.cancel(thumb);clearTimeout(hintTimer);
   cancelAnimationFrame(hintID);hintID=0;
 };
 addEventListener('scroll',()=>{
   if(modal()||initial)return;
   if(Math.abs(scrollY-lock)<1.6){lock=-999;return}
   if(Math.abs(scrollY-range*t/end)<.66)return;
   lock=-999;stepTo(end*clamp(scrollY/range,0,1),'scroll');
 },{passive:true});
 addEventListener('wheel',e=>{
   if(modal()||e.ctrlKey||!e.deltaY)return;
   if(playing){stop();idle();notify('已切换到滚动探索',980)}
 },{passive:true});
 addEventListener('pointermove',e=>{
   const now=performance.now();
   if(body.classList.contains('idle')||now-slowTime>225){idle();slowTime=now}
   if(screen!=='movie'||modal())return;
   if(e.target.closest('#scope'))return;
   selection=-1;
   const r=ink.getBoundingClientRect();
   if(!panel.hidden){
     if(e.clientY<r.top||e.clientY>r.bottom)return;
     usingSlider=false;
   }
   x=clamp((e.clientX-r.left)/r.width,0,1);y=clamp((e.clientY-r.top)/r.height,0,1);
   focus=now;
   if(!playing)queueDraw();
 },{passive:true});
 $('screen').addEventListener('click',e=>{
   if(screen!=='movie'||e.target.closest('button, input, #rail, #ending, #scope'))return;
   if(!playing&&window.crossing&&onBridge(t)&&quality!=='draft'){
     const r=ink.getBoundingClientRect();
     const hit=window.crossing.nearest(t,(e.clientX-r.left)*1920/r.width,(e.clientY-r.top)*1080/r.height,e.pointerType==='touch');
     if(hit){recall(hit);return}
   }
   if(body.classList.contains('idle')&&e.pointerType==='touch')idle();
   else toggle();
 });
 addEventListener('keydown',e=>{
   if(e.altKey||e.metaKey||e.ctrlKey||modal()||e.defaultPrevented)return;
   if(e.key==='Escape'&&screen==='finale'){home();return}
   if(screen==='finale')return;
   if((e.target===slider||e.target===control)&&['Home','End','ArrowLeft','ArrowRight','ArrowUp','ArrowDown','PageUp','PageDown'].includes(e.key))return;
   if(e.key==='Enter'&&selectedMemory&&selection>=0){recall(selectedMemory);e.preventDefault();return}
   if(e.target.closest('button')&&(e.key==='Enter'||e.key===' '&&e.target.matches(':focus-visible')&&e.target.id!=='run'))return;
   const k=e.key.toLowerCase();
   if(k===' '||k==='k')toggle();
   else if(k==='arrowright'||k==='arrowleft')seekTime(t+(k==='arrowright'?5:-5));
   else if(k===','||k==='.'){
     seekTime((Math.round(t*60)+(k==='.'?1:-1))/60,'frame');
     clearTimeout(loadTimer);still();
   }
   else if(k==='b'&&returnTime!==null)backToBridge();
   else if(k==='j'){
     const next=studies.find(b=>+b.dataset.instant>t+.17)||studies[0];
     study(next.dataset.instant);
   }
   else if(!playing&&onBridge(t)&&window.crossing&&(k==='['||k===']')){
     const n=window.crossing.board(t).length;
     if(n){selection=selection<0?(k==='['?n-1:0):(selection+n+(k==='['?-1:1))%n;queueDraw();idle()}
   }
   else if(k==='enter'&&selectedMemory)recall(selectedMemory);
   else if(k==='f')fullscreen();
   else if(k==='m')mute();
   else if(k==='c')changePrint();
   else if(k==='home')home();
   else if(k==='end')finish();
   else{idle();return}
   e.preventDefault();
 });
 addEventListener('resize',layout);
 addEventListener('pageshow',layout);
 addEventListener('visibilitychange',()=>{if(document.hidden&&playing){stop();idle()}});
 function cue(){
   const m=location.hash.match(/^#t=(\d{1,3}(?:\.\d{1,4})?)$/);
   if(m)seekTime(Number(m[1]),'link');
 }
 addEventListener('hashchange',cue);
 addEventListener('pointerout',e=>{if(!e.relatedTarget){focus=0;if(!playing)queueDraw()}});
 const backSettings=new URLSearchParams(location.search);
 if(!webFilm&&backSettings.get('cc')==='0'){
   withWords=false;$('capt').setAttribute('aria-pressed','false');
 }
 if(backSettings.get('mute')==='1'){
   sound=false;master.muted=true;$('mix').setAttribute('aria-pressed','false');
 }
 running(false);home();layout();requestAnimationFrame(()=>{layout();initial=false;cue()});
})();
