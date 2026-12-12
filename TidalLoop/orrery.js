/* The same indexed Blender meshes used in the film. The source is Z-up. */
(() => {
 'use strict';
 const $=id=>document.getElementById(id);
 const canvas=$('object'), modal=$('observatory');
 const tilt=[0,0,0,1.19,.72,1.64,0,0,0,0];
 const rest=[0,0,0,2.6,2.6,2.6,.24,-.58,-.58,0];
 const slide=[-.6,1.24,1.73,.22,1.13,2.21,-1.11,-2.04,-2.04,.44];
 const turn=[0,0,3,1,-1,2,-1,1,-3,1];
 const {sin,cos,PI}=Math;
 const reduce=matchMedia('(prefers-reduced-motion: reduce)');
 const clamp=(n,a,b)=>Math.max(a,Math.min(n,b));
 const col=window.orrery.palette;
 const rev=new URL(document.currentScript.src).search;
 const dial=$('dialStill'),dialTime=$('dialTime');
 let refresh;
 let fit=.7;
 let yaw=-.46,pitch=.31,zoom=1,drift=0,explode=0,goal=0,draw=null,started=false,id=0,prev=0,clock=0;
 const touches=new Map();
 let destination=null,active=-1,bearing=0,homeSector=0;
 let targetZoom=1,omega=0,zoomRate=0,liftRate=0,lastPress=0;
 function wake(){
   if(!draw||!modal.open||document.hidden||id)return;
   prev=performance.now()-18;id=requestAnimationFrame(frame);
 }
 // Exact critically damped response, independent of refresh rate.
 function spring(x,v,to,k,dt){
   if(reduce.matches)return [to,0];
   const a=x-to,b=v+k*a,e=Math.exp(-k*dt);
   const n=to+(a+b*dt)*e,w=(v-k*b*dt)*e;
   return Math.abs(n-to)+Math.abs(w)<.00015?[to,0]:[n,w];
 }
 function stopFrame(){if(id)cancelAnimationFrame(id);id=0;touches.clear()}
 modal.addEventListener('close',stopFrame);
 addEventListener('resize',wake);reduce.addEventListener('change',wake);
 document.addEventListener('visibilitychange',()=>document.hidden?stopFrame():wake());
 const step=PI/6, startAngle=.43, ring=$('meridians');
 const nodes=window.chapters.map(([time,name],i)=>{
   const b=document.createElement('button');
   b.textContent=String(i+1).padStart(2,'0');
   b.title=name;b.setAttribute('aria-label','转到'+name);
   b.style.left=(50+50*sin(i*step))+'%';b.style.top=(50-50*cos(i*step))+'%';
   b.onclick=()=>turnTo(i);ring.appendChild(b);return b;
 });
 function setBearing(i){
   bearing=((i%12)+12)%12;
   if(active===bearing)return;
   active=bearing;
   nodes.forEach((e,j)=>j===active?e.setAttribute('aria-current','true'):e.removeAttribute('aria-current'));
   $('degree').textContent='θ '+String(active*30).padStart(3,'0')+'°  /  '+String(active+1).padStart(2,'0');
   const [t,name,eng]=window.chapters[active];
   $('landmark').textContent=name;
   $('passageTitle').textContent=eng.toUpperCase();
   dialTime.textContent=[Math.floor(t/60),Math.floor(t%60)].map(v=>String(v).padStart(2,'0')).join(':');
   clearTimeout(refresh);dial.style.opacity=.17;
   refresh=setTimeout(()=>{
     dial.onload=()=>dial.style.opacity=1;
     dial.src='still'+active+'.webp'+rev;
   },85);
 }
 function turnTo(i){
   drift=0;setBearing(i);
   const a=-startAngle-step*i;
   destination=a+Math.round((yaw-a)/(2*PI))*2*PI;wake();
 }
 $('enter').onclick=()=>modal.dispatchEvent(new CustomEvent('bearing',{detail:bearing}));
 const reset=()=>{
   pitch=.31;targetZoom=1;goal=drift=omega=0;turnTo(homeSector);
   $('unfold').textContent='拆开机关';
 };
 $('reset').onclick=reset;
 $('unfold').onclick=()=>{
   goal=1-goal;wake();
   $('unfold').textContent=goal?'合拢机关':'拆开机关';
 };
 canvas.onwheel=e=>{
   e.preventDefault();targetZoom=clamp(targetZoom*Math.exp(-.001*e.deltaY),.5,3.1);wake();
 };
 canvas.onpointerdown=e=>{
   destination=null;omega=0;lastPress=e.timeStamp;canvas.setPointerCapture(e.pointerId);wake();
   touches.set(e.pointerId,[e.clientX,e.clientY]);drift=0;
 };
 function span(){
   const [a,b]=touches.values();return Math.max(1,Math.hypot(a[0]-b[0],a[1]-b[1]));
 }
 canvas.onpointermove=e=>{
   if(!touches.has(e.pointerId))return;
   const [x,y]=touches.get(e.pointerId),before=touches.size>1?span():0;
   touches.set(e.pointerId,[e.clientX,e.clientY]);
   if(before){targetZoom=zoom=clamp(zoom*span()/before,.5,3.1);zoomRate=omega=0;return}
   drift=(e.clientX-x)*.008;
   const elapsed=Math.min(80,Math.max(7,e.timeStamp-lastPress));
   omega=.54*omega+.46*clamp(drift*1000/elapsed,-9,9);lastPress=e.timeStamp;
   yaw+=drift;setBearing(Math.round((-yaw-startAngle)/step));pitch=clamp(pitch+(e.clientY-y)*.006,-1.25,1.25);
 };
 canvas.onlostpointercapture=canvas.onpointercancel=canvas.onpointerup=e=>{
   if(!touches.delete(e.pointerId)||touches.size)return;
   if(reduce.matches||e.type!=='pointerup'||e.timeStamp-lastPress>92)omega=0;
   turnTo(Math.round((-yaw-startAngle-.095*omega)/step));
 };
 canvas.onkeydown=e=>{
   if(!['ArrowLeft','ArrowRight','ArrowUp','ArrowDown','+','-','Home'].includes(e.key))return;
   e.preventDefault();
   if(e.key==='Home')reset();
   else if(e.key==='ArrowRight'||e.key==='ArrowLeft')turnTo(bearing+(e.key==='ArrowRight'?1:-1));
   else if(e.key==='ArrowUp'||e.key==='ArrowDown')pitch=clamp(pitch+(e.key==='ArrowUp'?-.1:.1),-1.3,1.3);
   else targetZoom=clamp(targetZoom*(e.key==='+'?1.1:.91),.5,3.1);
   wake();
 };
 const zSpin=i=>(i-2)*.78+clock*turn[i]*.62831853;
 const xPos=i=>i===8?5.18+explode*.84:0;
 const zPos=i=>rest[i]+explode*slide[i]-2.13;
 // Chapter X. The tabletop path is part of the island, in Blender's local
 // Z-up coordinates. The free stretch of harbour faces the tenth bearing.
 const waySteps=144;
 let opening=0,waySpeed=0;
 function wayPoint(u,x=0,h=0){
   const a=9*step+startAngle-.53,c=cos(a),s=sin(a);
   const r=2.12+6.19*u;
   const q=x+.38*sin(2*PI*u)*u-.27*u*u;
   return [r*c-q*s,r*s+q*c,.86+h+.25*u+.13*sin(PI*2*u)+.38*u*u*u];
 }
 function glasswork(){
   const rails=[],slabs=[],segments=new Uint16Array(waySteps+1);
   for(let i=0;i<waySteps;i++){
     const a=i/waySteps,b=(i+1)/waySteps;
     const left=wayPoint(a,-.38),right=wayPoint(a,.38),l=wayPoint(b,-.38),r=wayPoint(b,.38);
     slabs.push(...left,...right,...l,...l,...right,...r);
     rails.push(...l,...left,...r,...right);
     if(i%3===0)rails.push(...left,...right);
     if(i%12===9){
       // Keep the order of all twelve arches for incremental draw ranges.
       for(let j=0;j<14;j++){
         const node=k=>wayPoint(a,.52*cos(PI*k/14),(.77+.15*cos(i*.17))*sin(PI*k/14));
         rails.push(...node(j),...node(j+1));
       }
       for(const x of [-.45,.45])rails.push(...wayPoint(a,x,-.27),...wayPoint(a,x,.14));
     }
     if(i===waySteps-1){
       // The two luminous rims of the same exit seen at the far end of the film.
       for(const r of [.63,.72]){
         const node=k=>wayPoint(1,r*cos(PI*k/18),.35+r*sin(PI*k/18));
         for(let j=0;j<36;j++)rails.push(...node(j),...node(j+1));
       }
     }
     segments[i+1]=rails.length/6;
   }
   return {rails,slabs,segments};
 }
 function progressLight(){
   return opening*(reduce.matches?.86:(clock*.58)%1);
 }
 async function unpack(){
   let data;
   if(Uint8Array.fromBase64)data=Uint8Array.fromBase64(window.orrery.geo);
   else{
     const raw=atob(window.orrery.geo);
     data=new Uint8Array(raw.length);
     for(let i=0;i<raw.length;i++)data[i]=raw.charCodeAt(i);
   }
   const stream=new Blob([data]).stream().pipeThrough(new DecompressionStream('gzip'));
   const bytes=await new Response(stream).arrayBuffer();
   const view=new DataView(bytes);
   delete window.orrery.geo;
   return window.orrery.parts.map(([off,n,m,k])=>{
     const pos=new Float32Array(n*3),norm=new Float32Array(n*3),colors=new Uint8Array(n);
     for(let j=0;j<n;j++){
       for(let k=0;k<3;k++){
         pos[3*j+k]=view.getInt16(off+2*k,true)/3000;
         norm[3*j+k]=view.getInt8(off+6+k)/126;
       }
       colors[j]=view.getUint8(off+9);off+=10;
     }
     const index=new Uint16Array(bytes,off,m),edges=new Uint16Array(bytes,off+2*m,k);
     return {pos,norm,colors,index,edges};
   });
 }
 function studio(parts,gl){
   const T=window.THREE;
   const renderer=new T.WebGLRenderer({canvas,context:gl,alpha:true,antialias:true});
   // Cap the multisample buffers on 4K screens and HiDPI phones.
   const scene=new T.Scene(), camera=new T.PerspectiveCamera(45,1,.1,140), group=new T.Group();
   scene.add(group);
   const palette=col.map(([r,g,b])=>new T.Color(r,g,b).convertSRGBToLinear());
   const items=parts.map(({pos,norm,colors,index,edges:links},i)=>{
     const geom=new T.BufferGeometry(),rgb=new Float32Array(pos.length);
     for(let j=0;j<colors.length;j++)palette[colors[j]].toArray(rgb,3*j);
     for(const [key,array] of [['position',pos],['normal',norm],['color',rgb]])geom.setAttribute(key,new T.BufferAttribute(array,3));
     geom.setIndex(new T.BufferAttribute(index,1));
     const mat=new T.MeshStandardMaterial({vertexColors:true,side:T.DoubleSide,metalness:i>2?.5:.28,roughness:i>2?.36:.45,emissive:0x08132b,emissiveIntensity:.52});
     const mesh=new T.Mesh(geom,mat);
     mesh.rotation.order='ZYX';group.add(mesh);
     const edges=new T.BufferGeometry();
     edges.setAttribute('position',geom.getAttribute('position'));
     edges.setIndex(new T.BufferAttribute(links,1));
     mesh.add(new T.LineSegments(edges,new T.LineBasicMaterial({color:(i>=3&&i<=5)?0x51f5ff:0xb9eeff,transparent:true,opacity:(i===1?.33:i>=3?.42:.13),depthWrite:false})));
     return mesh;
   });
   const hemi=new T.HemisphereLight(0xe6f4ff,0x778dbf,1.85);scene.add(hemi);
   const top=new T.DirectionalLight(0xe5faff,2.95);top.position.set(-3,8,6);scene.add(top);
   const fill=new T.DirectionalLight(0x6dc9ff,2.4);fill.position.set(4,2,-6);scene.add(fill);
   const lamp=new T.PointLight(0x50ffff,28,10);lamp.position.set(.36,0,5.05);items[1].add(lamp);
   const dust=new Float32Array(3300);
   for(let i=0;i<dust.length;i++)dust[i]=sin(i*17+sin(i*.38)*251)*18;
   const specks=new T.BufferGeometry();specks.setAttribute('position',new T.BufferAttribute(dust,3));
   const haze=new T.Points(specks,new T.PointsMaterial({color:0xcbe9ff,size:.048,opacity:.84,transparent:true}));
   scene.add(haze);
   // A travelling sheet of light, aligned to the optical centre of the cabin.
   const phases={time:{value:0},lift:{value:0},bearing:{value:0}};
   const shaftGeom=new T.CylinderGeometry(.094,1.24,7.6,48,1,true);
   shaftGeom.translate(0,-3.8,0);shaftGeom.rotateZ(Math.PI/2);
   const shaft=new T.Mesh(shaftGeom,new T.ShaderMaterial({uniforms:phases,side:T.DoubleSide,
     depthWrite:false,transparent:true,blending:T.AdditiveBlending,
     vertexShader:`varying vec2 s;
       void main(){s=uv;gl_Position=projectionMatrix*modelViewMatrix*vec4(position,1.);}`,
     fragmentShader:`varying vec2 s;uniform float time;
       void main(){
        float a=s.y*s.y*(.19+.014*sin(289.*s.x+time)+.034*cos(53.*s.x-2.2*time));
        gl_FragColor=vec4(.26,.86,1.,a);
       }`}));
   shaft.position.z=5.05;items[1].add(shaft);
   const dustLight=document.createElement('canvas');dustLight.width=dustLight.height=168;
   const d=dustLight.getContext('2d'),spr=d.createRadialGradient(84,84,0,84,84,84);
   for(const [off,c] of [[0,'#f8ffff'],[.07,'#91fffffa'],[.19,'#33ddffad'],[.52,'#2152ff39'],[1,'#071fff00']])spr.addColorStop(off,c);
   d.fillStyle=spr;d.fillRect(0,0,168,168);
   const starMap=new T.CanvasTexture(dustLight);
   const {rails,slabs,segments}=glasswork();
   function geometry(vertices){
     const geo=new T.BufferGeometry();
     geo.setAttribute('position',new T.Float32BufferAttribute(vertices,3));
     return geo;
   }
   const route=new T.Group();items[0].add(route);
   const wire=new T.LineSegments(geometry(rails),new T.LineBasicMaterial({color:0x80faff,transparent:true,opacity:.89,depthWrite:false}));
   const floor=new T.Mesh(geometry(slabs),new T.MeshBasicMaterial({color:0x2565ff,transparent:true,opacity:.72,depthWrite:false,side:T.DoubleSide}));
   const visitor=new T.Sprite(new T.SpriteMaterial({map:starMap,depthWrite:false,blending:T.AdditiveBlending}));
   visitor.scale.setScalar(1.42);
   route.add(floor,wire,visitor);
   const spark=new T.Sprite(new T.SpriteMaterial({map:starMap,depthWrite:false,blending:T.AdditiveBlending}));
   spark.position.set(0,0,5.05);items[1].add(spark);
   const water=new T.Mesh(new T.PlaneGeometry(18,18,142,142),new T.ShaderMaterial({
     uniforms:phases,transparent:true,depthWrite:false,side:T.DoubleSide,blending:T.AdditiveBlending,
     vertexShader:`varying vec2 point;varying float wave;uniform float time;
       void main(){
         vec3 p=position;point=p.xy;
         float r=length(p.xy);
         wave=sin(4.8*r-4.1*time+.38*sin(5.*p.y+time))+.57*sin(dot(p.xy,vec2(2.8,-7.7))+3.*time);
         p.z=.087*wave+.19*sin(p.x+.73*time)*sin(p.y-.84*time);
         gl_Position=projectionMatrix*modelViewMatrix*vec4(p,1.);
       }`,
     fragmentShader:`varying vec2 point;varying float wave;uniform float time,lift,bearing;
       void main(){
         float r=length(point),a=atan(point.y,point.x);
         float level=smoothstep(0.,2.7,r)*(1.-smoothstep(5.1,8.8,r));
         float v=r*2.+.3*wave-.73*time;
         float contour=1.-smoothstep(.0,max(.04,1.34*fwidth(v)),abs(fract(v)-.5));
         float pulse=pow(max(0.,cos(a+2.27*time)),29.);
         float dial=pow(max(0.,cos(12.*a)),61.)*(1.-smoothstep(.028,.053,abs(r-5.17)));
         float wake=.28+.16*wave+.46*pulse;
         float signal=pow(max(0.,cos(a-bearing)),103.)*exp(-2.6*abs(r-5.17));
         gl_FragColor=vec4(mix(vec3(.03,.29,.85),vec3(.4,1.,1.),clamp(wake,0.,1.)),level*(.077+contour*wake+.4*dial+.39*signal)*(.86-.39*lift));
       }`}));
   group.add(water);
   const orbits=new T.Group();group.add(orbits);
   const threads=[];
   for(let k=0;k<8;k++){
     const radius=5.1+k*.195;
     for(let j=0;j<200;j++){
       const u=j*2*Math.PI/200;
       threads.push(radius*cos(u),radius*sin(u),-3.23+.58*sin(3*u+k*.27));
     }
   }
   const grain=new T.BufferGeometry();grain.setAttribute('position',new T.Float32BufferAttribute(threads,3));
   orbits.add(new T.Points(grain,new T.PointsMaterial({size:.045,color:0x6aebff,opacity:.77,transparent:true,depthWrite:false,blending:T.AdditiveBlending})));
   let w=0,h=0;
   return ()=>{
     if(w!==canvas.clientWidth||h!==canvas.clientHeight){
       w=canvas.clientWidth;h=canvas.clientHeight;
       if(!w||!h)return;
       renderer.setPixelRatio(Math.min(2,devicePixelRatio||1,Math.sqrt(2800000/(w*h))));
       renderer.setSize(w,h,false);camera.aspect=w/h;camera.updateProjectionMatrix();
     }
     camera.position.z=20.5/Math.min(1,camera.aspect);
     group.rotation.set(-PI/2+pitch,0,yaw,'XYZ');
     group.scale.setScalar(zoom*fit*(1.073-.16*explode));
     items.forEach((o,i)=>{
       o.rotation.x=tilt[i]*(1-explode*.77);
       o.rotation.z=turn[i]?zSpin(i):0;
       o.position.set(xPos(i),0,zPos(i));
     });
     route.visible=opening>0;
     if(route.visible){
       const cells=Math.ceil(clamp(opening,0,1)*waySteps);
       floor.geometry.setDrawRange(0,6*cells);
       wire.geometry.setDrawRange(0,2*segments[cells]);
       visitor.position.set(...wayPoint(progressLight(),0,.22));
     }
     haze.rotation.y=clock*.015;lamp.intensity=38+12*sin(clock*3.6);
     phases.time.value=clock;phases.lift.value=explode;phases.bearing.value=bearing*step;
     shaft.rotation.z=clock*1.22+1.54;shaft.rotation.y=.12-.09*sin(clock*.57);
     spark.scale.setScalar(2.9+.53*sin(clock*3.6));orbits.rotation.z=-clock*.17;orbits.position.z=-1.62*explode;
     water.position.z=-3.65-explode*1.65;
     renderer.render(scene,camera);
   };
 }
 function plotter(parts){
   // Software 3D: use the packed mesh vertices as an ink cloud if WebGL is unavailable.
   const g=canvas.getContext('2d');
   const {rails,segments}=glasswork();
   const rgb=col.map(a=>'rgb('+a.map(x=>Math.round(x*255)).join(',')+')');
   return ()=>{
     const dpi=Math.min(1.6,devicePixelRatio||1),w=Math.floor(canvas.clientWidth*dpi),h=Math.floor(canvas.clientHeight*dpi);
     if(canvas.width!==w||canvas.height!==h){canvas.width=w;canvas.height=h}
     g.clearRect(0,0,w,h);
     const buckets=rgb.map(()=>new Path2D());
     const scale=Math.min(w,h)*zoom*fit/(16.25+3.5*explode);
     parts.forEach(({pos,colors},i)=>{
       const ax=tilt[i]*(1-.77*explode),a=turn[i]?zSpin(i):0;
       const co=cos(a),si=sin(a),cp=cos(pitch),sp=sin(pitch);
       for(let j=0;j<pos.length;j+=6){
         let x=pos[j],y=pos[j+1]*cos(ax)-pos[j+2]*sin(ax),z=pos[j+1]*sin(ax)+pos[j+2]*cos(ax)+zPos(i);
         let A=x*co-y*si+xPos(i),B=y*co+x*si,X=A*cos(yaw)-B*sin(yaw),Y=B*cos(yaw)+A*sin(yaw);
         let factor=scale/(1+(Y*cp-z*sp)/21);
         const px=w/2+X*factor,py=h/2-(z*cp+Y*sp)*factor,s=dpi*(i>2?1.39:1.9);
         const c=colors[j/3];buckets[c===0?3:c].rect(px,py,s,s);
       }
     });
     g.globalCompositeOperation='lighter';g.globalAlpha=.77;
     buckets.forEach((p,i)=>{g.fillStyle=rgb[i];g.fill(p)});
     if(opening>0){
       const screen=(x,y,z)=>{
         z+=zPos(0);
         const X=x*cos(yaw)-y*sin(yaw),Y=y*cos(yaw)+x*sin(yaw);
         const f=scale/(1+(Y*cos(pitch)-z*sin(pitch))/21);
         return [w/2+X*f,h/2-(z*cos(pitch)+Y*sin(pitch))*f];
       };
       const cells=Math.ceil(clamp(opening,0,1)*waySteps);
       g.beginPath();
       for(let j=0;j<segments[cells]*6;j+=6){
         g.moveTo(...screen(rails[j],rails[j+1],rails[j+2]));
         g.lineTo(...screen(rails[j+3],rails[j+4],rails[j+5]));
       }
       g.lineWidth=dpi;g.strokeStyle='#63e6ff';g.stroke();
       g.beginPath();g.arc(...screen(...wayPoint(progressLight(),0,.22)),2.6*dpi,0,2*PI);
       g.fillStyle='#f6ffff';g.fill();
     }
   };
 }
 function frame(tm){
   id=0;if(!modal.open||document.hidden)return;
   const moving=touches.size||(destination!==null&&yaw!==destination)||zoom!==targetZoom||goal!==explode;
   const delta=tm-prev;
   if(delta<(moving?15.7:32.55)&&!reduce.matches){id=requestAnimationFrame(frame);return}
   const dt=clamp(delta*.001,.001,.085);prev=tm;
   if(!touches.size){
     if(!reduce.matches)clock+=dt*.46;
     if(destination!==null)[yaw,omega]=spring(yaw,omega,destination,11.4,dt);
   }
   [zoom,zoomRate]=spring(zoom,zoomRate,targetZoom,17.8,dt);
   [explode,liftRate]=spring(explode,liftRate,goal,9.5,dt);
   [opening,waySpeed]=spring(opening,waySpeed,bearing===9?1:0,bearing===9?6.2:15,dt);
   ring.style.setProperty('--angle',(-yaw-startAngle)+'rad');
   const width=Math.min(canvas.clientWidth,canvas.clientHeight);
   fit=width>0?clamp(ring.clientWidth/width,.47,.94):.7;
   draw();if(!reduce.matches||touches.size)id=requestAnimationFrame(frame);
 }
 window.startOrrery=async(time)=>{
   homeSector=Math.max(0,window.chapters.filter(a=>a[0]<=time).length-1);
   opening=waySpeed=0;
   clock=time;reset();yaw=destination;zoom=targetZoom;explode=liftRate=zoomRate=0;
   if(!started){
     started=true;
     try{
       const parts=await unpack(),gl=window.THREE&&canvas.getContext('webgl2',{alpha:true,antialias:true});
       draw=gl?studio(parts,gl):plotter(parts);
       canvas.dataset.renderer=gl?'Three.js':'Canvas 2D';
     }catch(err){
       $('modelHint').textContent='无法载入模型，请用最新版 Edge 或 Chrome 打开';
       console.warn(err);return;
     }
   }
   if(draw)$('modelHint').textContent='旋转选章 · 滚轮或双指缩放';
   wake();
 };
})();
