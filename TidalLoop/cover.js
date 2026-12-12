/* Sounding · the cover is constructed entirely from families of cubic curves.
   Coordinates live in the dial's plane. Head, peduncle, flukes and fins use
   different wave delays. The spring draws the small orbit toward the visitor. */
(() => {
 'use strict';
 const $=id=>document.getElementById(id),c=$('weave'),g=c.getContext('2d');
 const backdrop=document.createElement('canvas'),stars=backdrop.getContext('2d');
 const reduce=matchMedia('(prefers-reduced-motion: reduce)');
 const {cos,sin,PI,abs,sqrt}=Math,T=2*PI;
 const cap=n=>Math.min(1,Math.max(0,n)),sq=n=>n*n;
 let seed=9253;
 const rand=()=>((seed=Math.imul(1664525,seed)+1013904223>>>0)/4294967296);
 const blue='#3886ff',haze='#689bff',mist='#94eaff',milk='#e8fcff',aqua='#32fbff',ice='#98fffa';
 const points=Array.from({length:2150},()=>[rand(),rand(),rand(),rand(),rand()]);
 const plankton=Array.from({length:135},()=>[rand(),rand(),rand(),rand()]);
 let x=0,y=0,r=1,w,h,dpi,small,raf=0,previous=0,start=performance.now(),aimX=0,aimY=0,vx=0,vy=0,px=0,py=0,hit=-1e4;
 const paper=document.createElement('canvas');paper.width=paper.height=180;
 const pg=paper.getContext('2d'),pd=pg.createImageData(180,180);
 for(let i=0;i<pd.data.length;i+=4){
   const v=rand()*255;pd.data[i]=pd.data[i+1]=pd.data[i+2]=v;pd.data[i+3]=255;
 }
 pg.putImageData(pd,0,0);$('grain').style.backgroundImage='url('+paper.toDataURL()+')';
 function line(ctx,col,alpha=.5,size=1){
   ctx.globalAlpha=cap(alpha);ctx.strokeStyle=col;ctx.lineWidth=size;ctx.stroke();ctx.globalAlpha=1;
 }
 function dot(ctx,X,Y,a,col,alpha=1){
   ctx.beginPath();ctx.arc(X,Y,a,0,T);ctx.fillStyle=col;ctx.globalAlpha=cap(alpha);ctx.fill();ctx.globalAlpha=1;
 }
 function halo(ctx,X,Y,a,col,alpha=1){
   const f=ctx.createRadialGradient(X,Y,0,X,Y,a);
   f.addColorStop(0,col);f.addColorStop(.31,col+'69');f.addColorStop(.64,col+'16');f.addColorStop(1,col+'00');
   ctx.fillStyle=f;ctx.globalAlpha=cap(alpha);ctx.fillRect(X-a,Y-a,a*2,a*2);ctx.globalAlpha=1;
 }
 function star(ctx,X,Y,size,col,a=1,rot=0){
   ctx.save();ctx.translate(X,Y);ctx.rotate(rot);
   const s=size*.078;
   ctx.beginPath();ctx.moveTo(0,-size);
   for(let j=0;j<4;j++){ctx.bezierCurveTo(s,-s,s,-s,size,0);ctx.rotate(PI/2)}
   ctx.closePath();ctx.fillStyle=col;ctx.globalAlpha=cap(a);ctx.fill();ctx.restore();
 }
 function ring(ctx,X,Y,R,S,rotation,col,a=.4,l=1,b=0,e=T){
   ctx.beginPath();ctx.ellipse(X,Y,R,S,rotation,b,e);line(ctx,col,a,l);
 }
 function celestial(){
   backdrop.width=c.width;backdrop.height=c.height;
   const a=stars;
   a.setTransform(dpi,0,0,dpi,0,0);a.globalCompositeOperation='lighter';
   for(const [u,v,b,k,l] of points){
     const A=u*w,B=v*h,dist=Math.hypot((A-x)/r,(B-y)/r);
     const factor=(small?.72:1)*(dist<545?.45:1)*(dist>680?.56:1);
     const size=.17+b**5*.87;
     dot(a,A,B,size,k>.75?mist:haze,(.15+.81*l)*factor);
     if(b>.984&&k>.68)halo(a,A,B,5,blue,.29);
   }
   a.translate(x,y);a.scale(r,r);
   halo(a,0,-32,643,'#0672e1',.14);
   halo(a,-120,-148,395,'#00b8ff',.072);
   halo(a,145,121,374,'#004bff',.10);
   for(let k=0;k<8;k++){
     a.beginPath();
     a.moveTo(-1590,-175+76*k);a.bezierCurveTo(-620,64+43*k,-268,680-35*k,1240,107-53*k);
     line(a,haze,.04+.016*(k%3),1);
   }
   a.lineCap='round';
   for(const [R,opacity,weight] of [[307,.20,.85],[335,.33,1],[344,.13,.9],[379,.23,.93],[410,.22,.64],[487,.10,.8]]){
     ring(a,0,0,R,R,0,haze,opacity,weight);
   }
   ring(a,0,0,367,367,0,haze,.35,1,-3.02,-.58);
   ring(a,0,0,367,367,0,mist,.46,1.8,.31,2.36);
   ring(a,0,0,398,398,0,mist,.4,1.4,3.9,4.36);
   for(let j=0;j<360;j++){
     const ang=j*PI/180,main=j%30===0,mid=j%5===0;
     const R=380,l=main?21:mid?9:3.5;
     a.beginPath();a.moveTo(R*cos(ang),R*sin(ang));a.lineTo((R+l)*cos(ang),(R+l)*sin(ang));
     line(a,main?ice:mist,main?.83:mid?.58:.29,main?1.6:.86);
     if(main){
       dot(a,371*cos(ang),371*sin(ang),2.45,ice,.88);
       if(j!==0&&j!==180&&j!==300){
         const n=((j+90)%360)/30||12;
         a.save();a.translate(429*cos(ang),429*sin(ang));
         a.fillStyle=mist;a.globalAlpha=.61;
         a.font='17px Georgia,serif';a.textAlign='center';a.textBaseline='middle';
         a.fillText(['','I','II','III','IV','V','VI','VII','VIII','IX','X','XI','XII'][n],0,0);a.restore();
       }
     }else dot(a,336*cos(ang),336*sin(ang),.83,blue,.7);
   }
   for(let i=0;i<36;i++){
     const a0=i*.1745329,R=410+10*sin(i*5);
     dot(a,R*cos(a0),R*sin(a0),.94,mist,.53);
   }
   ring(a,0,0,466,264,-.61,mist,.16,.9);
   ring(a,0,0,492,120,.48,blue,.32,.8);
   ring(a,0,0,485,141,.49,blue,.17,1.2);
   for(const [u,v,b,k,l] of points){
     const radius=294+285*u,az=v*T;
     const A=radius*cos(az),B=radius*sin(az);
     dot(a,A,B,.3+b**7*1.21,k>.5?aqua:mist,.067+.52*l*l);
     if(l>.957&&b>.87){star(a,A,B,4.5+b*3,milk,.9,k-.5);halo(a,A,B,23,blue,.5)}
   }
   for(const [X,Y,size] of [[-358,-272,12],[165,-313,9],[343,177,13],[-269,266,12],[451,-47,5],[-141,-382,5]]){
     star(a,X,Y,size,milk,.98);halo(a,X,Y,size*3,blue,.57);dot(a,X,Y,1.8,milk);
   }
 }
 function reset(){
   w=c.clientWidth;h=c.clientHeight;
   small=(w<=680||w/h<=.8)&&!(w>h&&h<=560);
   dpi=Math.min(devicePixelRatio||1,2,Math.sqrt(3600000/(w*h)));
   c.width=Math.max(1,Math.round(w*dpi));c.height=Math.max(1,Math.round(h*dpi));
   x=w*(small?.5:.724);y=h*(small?.295:.482);
   r=small?Math.min(w/1230,h/2080):Math.min(w/2420,h/1250);
   if(small){
     const bottom=$('front').getBoundingClientRect().top-18,top=64;
     r=Math.min(r,Math.max(.09,(bottom-top)/906));
     y=top+(bottom-top)*.51;
   }
   celestial();draw((performance.now()-start)/1000);
 }
 // Parallel fibre bundles bounded by matching lists of cubic control points.
 function path(a,b,t,reverse=false){
   const n=a.length,m=1-t;
   let i=reverse?n-2:0,inc=reverse?-2:2;
   function read(){const v=m*a[i]+t*b[i],u=m*a[i+1]+t*b[i+1];i+=inc;return [v,u]}
   if(!reverse)g.moveTo(...read());else g.lineTo(...read());
   for(let j=2;j<n;j+=6)g.bezierCurveTo(...read(),...read(),...read());
 }
 function spanPath(a,b,t){
   const m=1-t;g.beginPath();g.moveTo(m*a[0]+t*b[0],m*a[1]+t*b[1]);
   for(let j=2;j<a.length;j+=6)g.bezierCurveTo(m*a[j]+t*b[j],m*a[j+1]+t*b[j+1],m*a[j+2]+t*b[j+2],m*a[j+3]+t*b[j+3],m*a[j+4]+t*b[j+4],m*a[j+5]+t*b[j+5]);
 }
 function bundle(a,b,grad,amount,style,strength,t){
   if(grad){
     g.beginPath();path(a,b,0);path(a,b,1,true);g.closePath();
     // Underpaint the moving curved silhouette before glazing the skin.
     // The far arc should stay visible through open water only.
     if(typeof grad!=='string'){g.fillStyle='#061b49';g.fill()}
     g.fillStyle=grad;g.fill();
   }
   g.save();g.globalCompositeOperation='lighter';
   for(let k=0;k<=amount;k++){
     const u=.5-.5*cos(k/amount*PI);
     const edge=!k||k===amount;
     const f=.37+.26*sin(k*3.44+t*.18)+.14*cos(k*2.28-t*.23);
     spanPath(a,b,u);
     line(g,edge?ice:style,edge?.76:strength*f,edge?1.86:.72+1.01*f);
   }
   g.restore();
 }
 function linear(x1,y1,x2,y2,...stops){
   const f=g.createLinearGradient(x1,y1,x2,y2);
   for(let i=0;i<stops.length;i++)f.addColorStop(i/(stops.length-1),stops[i]);
   return f;
 }
 function whale(t){
   const breath=sin(t*.85+.4),tail=26*sin(t*1.08-1.64),tip=27*sin(t*1.08-2.53);
   const ff=21*sin(t*.78-.86);
   g.save();
   g.translate(-15+7*sin(t*.47)+px*8,-11+9*breath+py*10);
   g.rotate(.138+.021*sin(t*.68)+.026*py);
   const along=linear(-390,-147,388,-90,'#ccffff','#1aceff','#2656ff','#45aaff','#90ffff');
   const glass=linear(-172,-161,-115,136,'#24beffac','#0a4dafec','#031d6af6','#0349bacf','#3ae5ff94');
   const finFill=linear(0,-4,65,277,'#062374','#014be1b8','#149bfbba','#9affff99');
   // Dorsal, far-side pectoral, and the two separate halves of the fluke.
   const dorsal=[67,-79,134,-56,134,-101+breath*3,167,-90,138,-84,174,-36,198,-24];
   const base=[67,-79,104,-61,127,-54,151,-38,164,-38,181,-26,198,-24];
   bundle(dorsal,base,'#1156c4cf',8,blue,.54,t);
   const farFin=[-164,55,-175,167,-155,224+ff,-19,260+ff];
   bundle(farFin,[-88,61,-72,146,-127,145+ff,-19,260+ff],'#071c55',15,blue,.41,t);
   g.save();g.translate(351+tail*.27,-132+tail);g.rotate(.01+tip*.0055);
   const fork=[-12,6,-46,-30,-143,-48,-159,-176-tip,-71,-128,-25,-182,19,-96];
   const root=[-14,6,-48,-37,-93,-96,-159,-176-tip,-84,-100,-39,-131,19,-96];
   const inner=[-11,6,-15,-47,-95,-108,-159,-176-tip,-62,-71,7,-44,19,-96];
   const grad=linear(0,-200,0,10,'#61f7ffbb','#0553b6fa','#04358acb');
   bundle(fork,root,grad,15,along,.64,t);
   bundle(root,inner,grad,11,along,.52,t);
   bundle([-8,3,2,-49,-76,-77,-87,-128],[9,3,8,-36,27,-97,18,-97],grad,8,blue,.49,t);
   const l1=[-14,4,-18,-55,-95,-109,-159,-176-tip],l2=[8,4,1,-75,-34,-115,-159,-176-tip];
   bundle(l1,l2,grad,15,mist,.57,t);
   const f1=[3,7,54,-19,155,-13,184,-117+tip,144,-104,63,-157,19,-96];
   const f2=[3,7,62,-62,125,-63,184,-117+tip,85,-75,59,-80,19,-96];
   bundle(f1,f2,grad,19,ice,.58,t);
   bundle([8,3,45,-41,101,-53,184,-117+tip],[-2,-3,2,-125,49,-134,184,-117+tip],grad,18,along,.76,t);
   g.restore();
   const X=351+tail*.27,Y=-132+tail;
   const dorsalLine=[-407,-119,-394,-212,-172,-211,-49,-153,69,-100,150,-24+breath*7,218,-33+breath*5,277,-36,316,Y+53,X-12,Y-3];
   const ribs=[-405,-111,-380,-132,-189,-21,-78,-5,56,15,144,67+breath*6,247,17+breath*5,299,-3,336,Y+81,X+1,Y-5];
   const jaw=[-407,-119,-413,-55,-241,34,-90,55,37,78,154,100+breath*6,250,31+breath*5,319,-4,342,Y+70,X+6,Y-4];
   const breast=[-407,-119,-417,-24,-304,83,-123,120,15,152+breath*6,187,121+breath*9,285,50+breath*5,327,14,363,Y+89,X+15,Y-1];
   bundle(dorsalLine,breast,glass,42,along,.29,t);
   bundle(dorsalLine,ribs,null,24,along,.32,t);
   bundle(jaw,breast,null,16,ice,.88,t);
   // The pleats curve away from the head. Shorter oblique geodesics hug the spine.
   bundle([-408,-117,-357,-124,-248,-14,-172,-25],[-407,-115,-361,-20,-219,53,-109,90],'#09429e5f',17,mist,.6,t);
   spanPath([-408,-114,-349,-110,-268,-22,-183,-32],jaw,0);
   line(g,'#031f60',.84,8);line(g,milk,.91,2.5);
   g.save();
   g.beginPath();path(dorsalLine,breast,0);path(dorsalLine,breast,1,true);g.closePath();g.clip();
   g.globalCompositeOperation='lighter';
   halo(g,-252,-178,202,blue,.6);halo(g,-331,-133,72,aqua,.38);
   halo(g,93,96,112,blue,.52);halo(g,-188,-23,60,blue,.84);
   for(let i=0;i<37;i++){
     const u=i/36,z=-450+u*825;
     g.beginPath();g.moveTo(z-85,-208);g.bezierCurveTo(z+41,-114,z+90,55,z-22,180);
     line(g,blue,.094+.068*sin(i*2.3),1);
   }
   for(let i=0;i<840;i++){
     const [u,v,b,l]=points[i],X=(u*880+t*(3+6*b))%880-438;
     const Y=-194+331*v+9*sin(X*.008+t*.57);
     if(i%23===0){
       g.font='11px Consolas,monospace';g.fillStyle=mist;g.globalAlpha=.51;
       g.fillText('01*+><{}=~#%/.[]'[i%16],X,Y);g.globalAlpha=1;
     }else dot(g,X,Y,.39+b**5*1.56,l>.56?milk:aqua,.3+.58*v);
   }
   for(let k=0;k<9;k++){
     spanPath(dorsalLine,jaw,(k+.9)/9);
     g.setLineDash([.5,5+2*(k%2),.5,16]);g.lineDashOffset=-(k*88+18*t);line(g,milk,.86,1.88);
   }
   g.restore();
   // A pectoral fin sweeps over the pleats.
   const fin=[-104,14,-45,12,-11,118,66,155,118,180,138+ff,255,219+ff,252+breath*7];
   const fin2=[-118,42,-89,96,-104,174,15,231,74,260,174+ff,290,219+ff,252+breath*7];
   bundle(fin,fin2,finFill,24,along,.79,t);
   const fin3=[-103,46,-52,97,-38,153,43,209,104,232,175+ff,251,219+ff,252+breath*7];
   bundle(fin3,fin2,null,8,ice,.51,t);
   g.save();g.globalCompositeOperation='lighter';
   halo(g,-179,-22,43,blue,.95);halo(g,-179,-22,19,aqua,.86);g.restore();
   dot(g,-179,-22,7,'#001737');ring(g,-179,-22,8.5,6.5,-.19,ice,.94,1.2);
   dot(g,-179+px*1.5,-23+py*1.2,3.8,milk);star(g,-181,-24,14,milk,.91,.21);
   g.restore();
 }
 // One inclined circle, viewed in the coordinates of the dial. Sign of the
 // minor-axis coordinate selects the front or back of the whale. The pointer
 // tips the plane itself, leaving the light and its wake on the same curve.
 const turnSeconds=32*60/130;
 function orbit(t){
   const tilt=-.511+.052*sin(.57*t)+.077*py-.019*px;
   const a=493,b=218+20*cos(t*.63)+10*px;
   const phase=2.27+T*t/turnSeconds;
   return {tilt,a,b,phase};
 }
 function starRing(t,plane,front){
   const {tilt,a,b,phase}=plane;
   g.save();g.rotate(tilt);
   // Native closed ellipses, two complementary half-planes. The bead is
   // clipped too, so it does not jump across layers at the line of nodes.
   g.beginPath();g.rect(-660,front?0:-415,1320,415);g.clip();
   g.globalCompositeOperation='lighter';
   const under=g.createLinearGradient(0,-b,0,b);
   under.addColorStop(0,'#195fff');under.addColorStop(.5,'#158dff');under.addColorStop(1,'#00daff');
   const main=g.createLinearGradient(0,-b,0,b);
   main.addColorStop(0,'#589aff');main.addColorStop(.5,'#69dfff');main.addColorStop(1,'#b2ffff');
   ring(g,0,0,a,b,0,under,.083,10.8);
   ring(g,0,0,a,b,0,under,.24,4.35);
   ring(g,0,0,a,b,0,main,.86,1.91);
   for(let j=0;j<96;j++){
     const f=j*T/96,side=sin(f),X=a*cos(f),Y=b*side;
     if(front?Y< -24:Y>24)continue;
     const pulse=.5+.5*cos(4*f-t*1.71),e=(.82+.18*side)*(.8+.2*pulse);
     if(j%8===0){
       halo(g,X,Y,15,blue,e*.57);
       dot(g,X,Y,3.21+.46*side,aqua,.89*e);
       dot(g,X,Y,1.59,milk,.95*e);
       if(j%24===8)star(g,X,Y,7.8+pulse*5,milk,e,-tilt);
     }else dot(g,X,Y,1.41+.27*side,milk,.84*e);
   }
   // Take the trailing coordinates from this frame's inclined plane.
   for(let j=1;j<=48;j++){
     const f=phase-.0049*j,e=1-j/49;
     const X=a*cos(f),Y=b*sin(f);
     if(front?Y< -4:Y>4)continue;
     dot(g,X,Y,2.63*e,aqua,e*.82);
   }
   const X=a*cos(phase),Y=b*sin(phase);
   if((front?Y:-Y)>-108){
     const k=.95+.11*sin(phase);
     g.translate(X,Y);g.rotate(-tilt);g.scale(k,k);
     halo(g,0,0,99,blue,.86);halo(g,0,0,38,aqua,.95);halo(g,0,0,15,ice,.96);
     dot(g,0,0,6.2,milk);star(g,0,0,22,milk,.9,.2*sin(t));
     const spin=.35*sin(.28*t)+.49+.05*py;
     ring(g,0,0,24,7,spin+.34*t,mist,.94,1.3);
     ring(g,0,0,16,16,0,ice,.61,1);
   }
   g.restore();
 }
 function draw(t){
   if(reduce.matches)t=.92;
   g.setTransform(1,0,0,1,0,0);g.clearRect(0,0,c.width,c.height);g.drawImage(backdrop,0,0);
   g.setTransform(r*dpi,0,0,r*dpi,dpi*x,dpi*y);g.lineCap=g.lineJoin='round';
   const plane=orbit(t);
   const f=.079*t;
   const phase=-2.24+.5*sin(f*1.8);
   for(let i=0;i<9;i++){
     const angle=-.58+.022*i+.016*sin(.8*t+i*.37);
     ring(g,0,3*i,484+4*i,140+6*i,angle,i%3?aqua:blue,.1,i%2?.95:1.1);
   }
   for(const [u,v,b,k] of plankton){
     const R=179+b*330,theta=u*T+t*(v-.5)*.23;
     const X=R*cos(theta),Y=R*.68*sin(theta)-.34*X;
     dot(g,X,Y,.51+1.41*v*v,k>.38?mist:aqua,.6+.39*cos(phase+k*28+t));
   }
   starRing(t,plane,false);
   whale(t);
   starRing(t,plane,true);
   g.save();g.globalCompositeOperation='lighter';
   const b=plane.tilt;
   const elapsed=t-hit;
   if(elapsed>=0&&elapsed<2.4)for(let i=0;i<3;i++){
     const k=cap((elapsed-i*.1)/2);
     if(k>0&&k<1)ring(g,px*500,py*500,8+310*k,7+113*k,b,ice,(1-k)**3*.87,1.69);
   }
   g.restore();
 }
 function awake(){
   return document.body.classList.contains('opening')&&!document.hidden&&!document.querySelector('dialog[open]');
 }
 function tick(now){
   raf=0;if(!awake())return;
   if(reduce.matches){draw(0);return}
   const dt=now-previous;
   const rate=Math.abs(vx)+Math.abs(vy)>.6?16.15:32.64;
   if(dt>rate){
     const s=Math.min(dt/1e3,.045);previous=now;
     vx+=(48*(aimX-px)-12*vx)*s;vy+=(48*(aimY-py)-12*vy)*s;
     px+=vx*s;py+=vy*s;
     draw((now-start)*.001);
   }
   raf=requestAnimationFrame(tick);
 }
 function wake(){if(awake()&&!raf)raf=requestAnimationFrame(tick)}
 addEventListener('pointermove',e=>{
   aimX=Math.min(1,Math.max(-1,(e.clientX-x)/(r*500)));
   aimY=Math.min(1,Math.max(-1,(e.clientY-y)/(r*500)));
 },{passive:true});
 addEventListener('pointerdown',e=>{
   if(awake()&&Math.hypot(e.clientX-x,e.clientY-y)<535*r)hit=(performance.now()-start)*.001;
 },{passive:true});
 addEventListener('pointerout',e=>{if(!e.relatedTarget){aimX=aimY=0}});
 const observer=new MutationObserver(wake);
 observer.observe(document.body,{attributes:true,attributeFilter:['class']});
 document.querySelectorAll('dialog').forEach(el=>observer.observe(el,{attributes:true,attributeFilter:['open']}));
 document.addEventListener('visibilitychange',wake);
 reduce.addEventListener('change',wake);
 addEventListener('resize',reset);reset();wake();
})();
