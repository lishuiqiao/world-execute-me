(() => {
 'use strict';
 const $=id=>document.getElementById(id), canvas=$('figure'), stage=$('stage'), turn=$('ring');
 const nav=[...document.querySelectorAll('nav a')], slider=$('scatter'), rad=Math.PI/180;
 const {objects,shaders,scales}=window.tidalModels;
 const words=[
  ['Eggplant','茄子','沿着弯曲的果梗向下看，六片萼叶之间透出果皮上的露珠。','eggplant.nutrients()'],
  ['Tomato','番茄','转到上方，六个不等宽的果瓣绕着果梗合成一个圆。','tomato.antioxidants()'],
  ['Tabby','虎斑猫','留意小猫呼噜时轻颤的胡须，耳尖和尾巴各有自己的节拍。','tabby.purr(you)']
 ];
 const params=[
   [75.71,.77*Math.sin(.97*75.71),.08+.21*Math.cos(1.8*75.71),-.52+.11*Math.cos(1.71*75.71),.257],
   [79.61,(79.61*.72)%(2*Math.PI),.31+.28*Math.sin(2.3*79.61),.104*Math.cos(1.73*79.61),.3],
   [83.18,.06+.27*Math.sin(83.18*1.68),.075+.088*Math.sin(4.7*83.18),.069*Math.cos(2.31*83.18),.28]
 ];
 const reduce=matchMedia('(prefers-reduced-motion: reduce)'), clamp=(v,a,b)=>Math.max(a,Math.min(v,b));
 const PACK='harbour45';
 const route=new URLSearchParams(location.search), opts=new URLSearchParams();
 if(window.tidalProject){
   $('back').lastChild.textContent='返回首页';
   $('watch').style.display='none';
 }
 if(route.get('cc')==='0')opts.set('cc','0');
 if(route.get('mute')==='1')opts.set('mute','1');
 const movie='index.html'+(opts.size?'?'+opts.toString():'');
 const cv=canvas.getContext('webgl2',{antialias:true,alpha:true,premultipliedAlpha:true,powerPreference:'low-power'});
 let palettes=[],program,uniform={},selected=-1,live=null,stamp=0,loadId=0,frame=0,clock=0;
 let moving=!reduce.matches,yaw=0,pitch=0,vy=0,vp=0,zoom=1,aim=1,spread=0,wanted=0,base=1;
 let timer=0,lastAngle=null,lost=false;
 const pointers=new Map(),loads=new Map();

 // The divisions belong to the same circular scale as the whale's star track.
 let marks='';
 for(let i=0;i<180;i++){
   const a=i*2*rad,x=Math.sin(a),y=-Math.cos(a),d=i%15===0?12:i%5===0?6:2.4;
   marks+='M'+(x*262)+' '+(y*262)+'l'+(-d*x)+' '+(-d*y);
 }
 $('marks').setAttribute('d',marks);
 let seed=11419;
 function rand(){seed=seed*16807%2147483647;return seed/2147483647}
 const dust=document.createDocumentFragment();
 for(let i=0;i<270;i++){
   const star=document.createElement('i');
   if(i%23===0)star.className='flare';
   star.style.cssText='left:'+rand()*100+'%;top:'+rand()*100+'%;opacity:'+(rand()*.56+.14);
   dust.appendChild(star);
 }
 $('sky').appendChild(dust);
 if(matchMedia('(pointer:coarse)').matches)$('scaleHint').textContent='双指缩放';

 function setup(){
   if(!cv||!window.DecompressionStream)throw new Error('No WebGL2 or gzip support');
   const g=cv;
   program=g.createProgram();
   for(const [kind,source] of [[g.VERTEX_SHADER,shaders.vert],[g.FRAGMENT_SHADER,shaders.frag]]){
     const part=g.createShader(kind);g.shaderSource(part,source);g.compileShader(part);
     if(!g.getShaderParameter(part,g.COMPILE_STATUS))throw new Error(g.getShaderInfoLog(part));
     g.attachShader(program,part);g.deleteShader(part);
   }
   g.linkProgram(program);
   if(!g.getProgramParameter(program,g.LINK_STATUS))throw new Error(g.getProgramInfoLog(program));
   g.useProgram(program);
   for(const name of ['halfSize','proj','pose','t','mode','item','loss','growth','hit','pixel','trans','light']){
     uniform[name]=g.getUniformLocation(program,name);
   }
   g.enable(g.DEPTH_TEST);g.depthFunc(g.LEQUAL);g.clearColor(0,0,0,0);
   g.blendFunc(g.ONE,g.ONE_MINUS_SRC_ALPHA);
 }
 async function unpack(i,raw){
   const str=atob(raw),data=new Uint8Array(str.length);
   for(let j=0;j<str.length;j++)data[j]=str.charCodeAt(j);
   const buffer=await new Response(new Blob([data]).stream().pipeThrough(new DecompressionStream('gzip'))).arrayBuffer();
   const [n,m]=new Uint32Array(buffer,0,2);
   if(n!==objects[i].vertices||m!==3*objects[i].triangles||buffer.byteLength!==8+n*20+m*4)throw new Error('Geometry count mismatch');
   const vertices=new Float32Array(n*10),q=new Int16Array(buffer,8,n*10);
   for(let c=0;c<10;c++){
     let sum=0;
     for(let j=0;j<n;j++){
       sum=((sum+q[c*n+j])<<16)>>16;
       vertices[j*10+c]=sum/scales[c];
     }
   }
   const indices=new Uint32Array(buffer,8+n*20,m);
   for(let j=1;j<m;j++)indices[j]+=indices[j-1];
   return {vertices,indices};
 }
 window.tidalCase={store(i,data){
   const task=loads.get(i);
   if(!task)return;
   unpack(i,data).then(task.accept,task.fail);
 }};
 function fetchCase(i){
   if(loads.has(i))return loads.get(i).pending;
   const record={};loads.set(i,record);
   record.pending=new Promise((resolve,reject)=>{
     const script=document.createElement('script');
     record.accept=resolve;record.fail=reject;
     script.src='memory-'+i+'.js?v='+PACK;
     script.onerror=()=>{script.remove();reject(new Error('Missing mesh '+i))};
     script.onload=()=>script.remove();
     document.head.appendChild(script);
   });
   return record.pending;
 }
 function upload(i,raw){
   if(palettes[i])return palettes[i];
   const g=cv, vao=g.createVertexArray();
   g.bindVertexArray(vao);
   g.bindBuffer(g.ARRAY_BUFFER,g.createBuffer());
   g.bufferData(g.ARRAY_BUFFER,raw.vertices,g.STATIC_DRAW);
   for(const [name,size,offset] of [['pos',3,0],['nrm',3,12],['props',4,24]]){
     const a=g.getAttribLocation(program,name);g.enableVertexAttribArray(a);
     g.vertexAttribPointer(a,size,g.FLOAT,false,40,offset);
   }
   g.bindBuffer(g.ELEMENT_ARRAY_BUFFER,g.createBuffer());
   g.bufferData(g.ELEMENT_ARRAY_BUFFER,raw.indices,g.STATIC_DRAW);
   g.bindVertexArray(null);
   return palettes[i]=vao;
 }
 function size(){
   const width=canvas.getBoundingClientRect().width;
   const side=Math.max(1,Math.round(Math.min(1800,Math.max(width,width*(devicePixelRatio||1)))));
   if(canvas.width!==side||canvas.height!==side)canvas.width=canvas.height=side;
   base=$('dial').getBoundingClientRect().width/Math.max(1,width);
   queue();
 }
 function draw(){
   const g=cv,d=objects[selected],p=params[selected],sw=canvas.width*.5;
   const sway=.135*Math.sin(clock*.74)*Math.cos(clock*.17),drift=.029*Math.sin(clock*.96);
   const a=yaw+sway,b=pitch+drift;
   g.viewport(0,0,sw*2,sw*2);
   g.clear(g.DEPTH_BUFFER_BIT|g.COLOR_BUFFER_BIT);
   g.useProgram(program);g.bindVertexArray(live);
   g.uniform2f(uniform.halfSize,sw,sw);
   g.uniform3f(uniform.proj,sw,sw,sw*2*base*p[4]*zoom);
   g.uniform3f(uniform.pose,p[1]+a,p[2]+b,p[3]+.014*Math.sin(clock*.84));
   g.uniform1i(uniform.item,selected);
   g.uniform1i(uniform.light,1);
   g.uniform1f(uniform.growth,1);
   g.uniform1f(uniform.loss,spread*.8);
   g.uniform1f(uniform.t,p[0]+clock);
   g.uniform1f(uniform.hit,.3+.28*Math.sin(4.9*clock));
   g.uniform1f(uniform.trans,1);
   g.uniform1f(uniform.pixel,Math.max(.86,sw/446));
   g.uniform1i(uniform.mode,0);
   g.drawElements(g.TRIANGLES,d.triangles*3,g.UNSIGNED_INT,0);
   if(spread>.001){
     g.uniform1i(uniform.mode,1);g.uniform1i(uniform.light,0);
     g.enable(g.BLEND);g.depthMask(false);
     g.drawArrays(g.POINTS,0,d.vertices);
     g.depthMask(true);g.disable(g.BLEND);
   }
   const degree=Math.round(a/rad)%360;
   if(lastAngle!==degree){
     $('angle').value=(degree>180?degree-360:degree< -180?degree+360:degree)+'°';lastAngle=degree;
   }
   const h=a/rad*.83+clock*2.12;
   turn.style.transform='rotate('+h+'deg)';
   $('dial').style.opacity=String(clamp(1-(zoom-1)*.95,.19,1));
 }
 function queue(){
   if(!frame&&live&&!document.hidden&&!lost)frame=requestAnimationFrame(pulse);
 }
 function pulse(now){
   frame=0;if(!live||document.hidden||lost)return;
   const dt=stamp?Math.min(.05,(now-stamp)*.001):.016;
   stamp=now;
   if(!pointers.size){
     if(moving)clock+=dt;
     yaw+=vy*dt;pitch=clamp(pitch+vp*dt,-1.49,1.49);
     const resistance=reduce.matches?0:Math.exp(-5.7*dt);
     vy*=resistance;vp*=resistance;
   }
   const alpha=reduce.matches?1:1-Math.exp(-15*dt);
   spread+=(wanted-spread)*alpha;zoom+=(aim-zoom)*alpha;
   if(Math.abs(wanted-spread)<.0005)spread=wanted;
   if(Math.abs(aim-zoom)<.0005)zoom=aim;
   draw();
   if((moving&&!pointers.size)||spread!==wanted||aim!==zoom||(!pointers.size&&(Math.abs(vy)+Math.abs(vp)>.002)))queue();
   else stamp=0;
 }
 function scale(rate){aim=clamp(aim*rate,.58,2.25);queue()}
 function disperse(v){
   slider.value=String(v);wanted=Number(slider.value)/1000;
   slider.style.setProperty('--q',wanted*100+'%');
   slider.setAttribute('aria-valuetext',Math.round(wanted*100)+'% 粒子');
   queue();
 }
 function origin(){
   yaw=pitch=vy=vp=clock=stamp=0;aim=zoom=1;spread=0;disperse(0);
 }
 function toggle(value=!moving){
   moving=value;
   if(!moving)vy=vp=0;
   const label=moving?'暂停运动':'继续运动';
   $('run').querySelector('use').setAttribute('href',moving?'#stop':'#go');
   $('run').title=label;$('run').setAttribute('aria-label',label);
   queue();
 }
 function fallback(err){
   live=null;
   document.body.classList.add('poster');
   stage.classList.remove('visible');
   $('status').textContent='静态预览 · 当前环境无法载入三维模型';
   if(err)console.warn(err.message);
 }
 async function show(force=false){
   const id=Math.max(0,nav.findIndex(a=>a.hash===location.hash));
   if(!force&&id===selected)return;
   const req=++loadId, meta=objects[id],line=words[id];
   selected=id;live=null;origin();
   document.body.classList.remove('poster');
   stage.classList.remove('visible');
   nav.forEach((a,j)=>{if(j===id)a.setAttribute('aria-current','true');else a.removeAttribute('aria-current')});
   $('ordinal').textContent='0'+(id+1);$('memory').textContent='memory['+id+']';
   $('name').textContent=line[0];$('subject').textContent=line[1];$('note').textContent=line[2];
   $('facet').textContent=meta.triangles.toLocaleString('en-US')+' 个三角面';
   $('code').textContent='01:'+(meta.time-60).toFixed(2);
   $('watch').href=movie+'#t='+meta.time;
   document.title=line[1]+' · 三件记忆 · 潮汐回环';
   $('orbitText').textContent=('   memory['+id+']   =   {  '+line[3]+'  }    /    ').repeat(5);
   $('orbitText').setAttribute('textLength','1764');
   $('orbitText').setAttribute('lengthAdjust','spacing');
   $('still').src='memory-'+id+'.webp?v='+PACK;$('still').alt=line[1];$('still').hidden=false;
   clearTimeout(timer);$('status').textContent='';
   if(lost||!program)return fallback();
   timer=setTimeout(()=>{if(req===loadId&&!live)$('status').textContent='正在载入三维模型…'},650);
   try{
     const raw=await fetchCase(id);
     if(req!==loadId||lost)return;
     clearTimeout(timer);
     live=upload(id,raw);
     size();draw();
     if(cv.getError()!==cv.NO_ERROR)throw new Error('Incomplete mesh');
     $('status').textContent='';stage.classList.add('visible');queue();
   }catch(err){
     if(req===loadId){clearTimeout(timer);loads.delete(id);fallback(err)}
   }
 }
 const pair=()=>{const [a,b]=pointers.values();return Math.hypot(a.x-b.x,a.y-b.y)};
 function sample(e){return {x:e.clientX,y:e.clientY,t:e.timeStamp}}
 canvas.addEventListener('pointerdown',e=>{
   if(e.button!==0||!live)return;
   canvas.setPointerCapture(e.pointerId);pointers.set(e.pointerId,sample(e));vy=vp=0;
 });
 canvas.addEventListener('pointermove',e=>{
   const p=pointers.get(e.pointerId);if(!p||!live)return;
   const old=pointers.size===2?pair():0;
   const n=sample(e);pointers.set(e.pointerId,n);
   if(pointers.size===2){if(old>3)scale(pair()/old);return}
   const k=5.5/Math.max(270,$('dial').clientWidth);
   const x=(p.x-n.x)*k,y=(n.y-p.y)*k,dt=Math.max(.011,(n.t-p.t)*.001);
   yaw+=x;pitch=clamp(pitch+y,-1.49,1.49);
   vy=.42*vy+.58*clamp(x/dt,-7,7);
   vp=.42*vp+.58*clamp(y/dt,-4,4);
   queue();
 });
 function up(e){
   if(!pointers.has(e.pointerId))return;
   if(e.timeStamp-pointers.get(e.pointerId).t>74||reduce.matches||!moving||e.type!=='pointerup')vy=vp=0;
   pointers.delete(e.pointerId);queue();
 }
 for(const event of ['pointerup','pointercancel','lostpointercapture'])canvas.addEventListener(event,up);
 canvas.addEventListener('wheel',e=>{
   if(!live||e.ctrlKey&&e.deltaMode!==0)return;
   e.preventDefault();scale(Math.exp(-clamp(e.deltaY*(e.deltaMode?18:1),-120,120)*.0019));
 },{passive:false});
 canvas.addEventListener('dblclick',origin);
 slider.addEventListener('input',()=>disperse(slider.value));
 $('run').onclick=()=>toggle();$('closer').onclick=()=>scale(1.17);$('further').onclick=()=>scale(1/1.17);$('origin').onclick=origin;
 window.addEventListener('keydown',e=>{
   if(e.ctrlKey||e.metaKey||e.altKey||e.target===slider||!live)return;
   switch(e.key){
    case 'ArrowLeft':yaw+=12*rad;break;
    case 'ArrowRight':yaw-=12*rad;break;
    case 'ArrowUp':pitch=Math.max(-1.49,pitch-10*rad);break;
    case 'ArrowDown':pitch=Math.min(1.49,pitch+10*rad);break;
    case ' ':if(e.target.closest('button,a'))return;toggle();break;
    case 'r':case 'R':origin();break;
    case '+':case '=':scale(1.17);break;
    case '-':scale(1/1.17);break;
    default:return;
   }
   e.preventDefault();vy=vp=0;queue();
 });
 function connect(){
   try{setup()}catch(err){program=null;console.warn(err.message)}
   show(true);
 }
 canvas.addEventListener('webglcontextlost',e=>{e.preventDefault();lost=true;live=null;clearTimeout(timer);fallback()});
 canvas.addEventListener('webglcontextrestored',()=>{lost=false;palettes=[];connect()});
 window.addEventListener('hashchange',()=>show());
 const from=route.get('return');
 $('back').href=movie+(from!==null&&Number.isFinite(+from)&&+from>0&&+from<212.32?'#t='+Number(from):'');
 document.addEventListener('visibilitychange',()=>{stamp=0;if(document.hidden){cancelAnimationFrame(frame);frame=0}else queue()});
 reduce.addEventListener('change',()=>{if(reduce.matches)toggle(false)});
 new ResizeObserver(size).observe(stage);
 window.addEventListener('resize',size);
 toggle(moving);connect();
})();
