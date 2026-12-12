/* The meridian of the implicit surface, z=0. Taking the real cube root gives
   y² - cbrt(x²) y + x² - 1 = 0. The discriminant is the squared chord.
   Work in the same undistorted coordinates as the vertex program. */
(() => {
 'use strict';
 const {min,max,cos,sin,sqrt,cbrt,abs,round}=Math;
 function ends(x){
   const c=cbrt(x*x),h=sqrt(max(0,.25*c*c+1-x*x));
   return [.5*c+h,.5*c-h];
 }
 let a=1,b=1.5;
 for(let i=0;i<47;i++){
   const u=(a+b)/2,w=cbrt(u*u);
   if(.25*w*w+1-u*u>0)a=u;else b=u;
 }
 const extent=(a+b)/2;
 const n=1024,area=new Float64Array(n+1);
 const dx=2*extent/n;
 function span(x){const [hi,lo]=ends(x);return hi-lo}
 for(let i=1;i<=n;i++){
   // Simpson integration of vertical sections on each subinterval.
   const x=i*dx-extent;
   area[i]=area[i-1]+dx*(span(x-dx)+4*span(x-dx*.5)+span(x))/6;
 }
 function camera(time){
   const c=window.optics.meridians[round(time*60)-11072];
   if(!c)return;
   const [s,yaw,pitch]=c;
   const sa=sin(yaw),ca=cos(yaw),cb=cos(pitch),sb=sin(pitch);
   return {
     image(x,y){
       y-=.145;
       const scale=s/(1-.195*(x*sa*cb+y*sb));
       return [1282+scale*ca*x,460-scale*(cb*y-x*sa*sb)];
     },
     inverse(X,Y){
       const u=(X-1282)/s,v=(460-Y)/s;
       const d=1/(1+.195*(u*sa/ca+v*sb)/cb);
       return [d*u/ca,d*(v+u*sa*sb/ca)/cb+.145];
     }
   };
 }
 function chord(time,X,Y){
   const c=camera(time);if(!c)return;
   const [u,v]=c.inverse(X,Y);
   if(abs(u)>extent+.12||v>1.6||v< -1.27)return;
   const x=max(-extent,min(u,extent)),[hi,lo]=ends(x);
   const q=(x+extent)/dx,k=min(n-1,Math.floor(q)),r=q-k;
   const fraction=((1-r)*area[k]+r*area[k+1])/area[n];
   return {x,y:v,hi,lo,fraction,upper:c.image(x,hi),lower:c.image(x,lo),image:c.image};
 }
 function draw(g,time,X,Y){
   const q=chord(time,X,Y);if(!q)return false;
   const {image,x,hi,lo,fraction,upper,lower}=q;
   g.save();g.lineCap='round';g.lineJoin='round';
   const slices=124;
   g.beginPath();
   for(let i=0;i<=slices;i++){
     const u=-extent+(x+extent)*i/slices;
     const [px,py]=image(u,ends(u)[0]);if(i)g.lineTo(px,py);else g.moveTo(px,py);
   }
   for(let i=slices;i>=0;i--){
     const u=-extent+(x+extent)*i/slices;g.lineTo(...image(u,ends(u)[1]));
   }
   g.closePath();
   const fill=g.createLinearGradient(880,220,1640,653);
   fill.addColorStop(0,'#195aff39');fill.addColorStop(1,'#00eeea61');g.fillStyle=fill;g.fill();
   g.strokeStyle='#085ea388';g.lineWidth=2;g.stroke();
   g.beginPath();g.moveTo(...upper);g.lineTo(...lower);
   g.strokeStyle='#e6ffffdd';g.lineWidth=6;g.stroke();
   g.strokeStyle='#0453b1';g.lineWidth=2.8;g.stroke();
   const fmt=v=>(v<0?'−':'+')+abs(v).toFixed(3);
   g.font='23px Consolas, monospace';g.textBaseline='middle';
   for(const [p,k] of [[upper,hi],[lower,lo]]){
     const [px,py]=p;
     g.beginPath();g.arc(px,py,9,0,2*Math.PI);
     g.fillStyle='#d8ffff';g.fill();g.strokeStyle='#074da4';g.stroke();
     g.fillStyle='#0d4d93';
     g.beginPath();g.arc(px,py,3.6,0,2*Math.PI);g.fill();
     if(hi-lo<.24&&k===lo)continue;
     const tx=px<1320?px+19:px-149,ty=py+(k===hi?(py<198?45:-28):(py>815?-42:29));
     g.fillStyle='#f4fdffed';g.fillRect(tx-7,ty-18,136,37);
     g.fillStyle='#0a4388';g.fillText('y '+fmt(k),tx,ty);
   }
   // Keep the equation on the left free of overprinting.
   g.fillStyle='#e6f8ffe5';g.fillRect(138,792,568,102);
   g.fillStyle='#0c3b73';g.font='25px Consolas, monospace';
   g.fillText('x  '+fmt(x)+'     Δy  '+(hi-lo).toFixed(3),155,822);
   g.fillStyle='#007e9b';g.font='21px Consolas, monospace';
   g.fillText('AREA   '+(fraction*100).toFixed(1)+'%',155,863);
   g.fillStyle='#a8cfe8';g.fillRect(357,860,310,3);
   g.fillStyle='#1162cc';g.fillRect(357,859,310*fraction,5);
   g.restore();return true;
 }
 window.heartSection={camera,chord,ends,area:area[n],extent,draw};
})();
