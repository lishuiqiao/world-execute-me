/* Linked memories on the actual projected inner arch, independent of playback
   history. The scene keys, velocities and lyric clock come from publish.py. */
(() => {
  'use strict';
  const {keys,velocity,code,names,scenes,words}=window.bridgeData;
  const {cos,sin,sqrt,PI,max,min,abs,hypot,floor,round}=Math,rad=PI/180;
  const clamp=x=>max(0,min(1,x));
  const rise=(a,b,x)=>{const v=clamp((x-a)/(b-a));return v*v*(3-2*v)};
  function pose(t){
    let j=0;
    while(j<keys.length-2&&keys[j+1][0]<t)j++;
    const a=keys[j],b=keys[j+1],dt=b[0]-a[0],u=clamp((t-a[0])/dt);
    return a.slice(1).map((v,i)=>v+(b[i+1]-v)*u*u*(3-2*u)+dt*u*(1-u)*(velocity[j][i]*(1-u)-velocity[j+1][i]*u));
  }
  function lane(s,r=0,h=0){
    const X=2.65*sin(.152*s-1.37)+.67*sin(.39*s+.76);
    const K=.4028*cos(.152*s-1.37)+.2613*cos(.39*s+.76);
    const Y=.31*sin(.24*s)+.65*sin(.112*s-.76);
    const d=r/sqrt(1+K*K);
    return [X+d,Y+h,-s+d*K];
  }
  function camera(t){
    const [S,yaw,pitch,L,bank,cx,cy,f]=pose(t);
    const a=yaw*rad,b=pitch*rad,r=bank*rad;
    const sa=sin(a),ca=cos(a),sb=sin(b),cb=cos(b),sr=sin(r),cr=cos(r);
    const [A,B,C]=lane(S);
    return (s,d,z)=>{
      const p=lane(s,d,z);
      const x=p[0]-A,y=p[1]-B,h=p[2]-C;
      const depth=L-sa*cb*x-sb*y-ca*cb*h;
      const k=f/max(.1,depth),R=ca*x-sa*h,D=sa*sb*x-cb*y+ca*sb*h;
      return [cx+k*(R*cr-D*sr),cy+k*(D*cr+R*sr),depth];
    };
  }
  function written(t){
    if(t>=158.78)return 12;
    let n=0;
    while(n<11&&words[n+1][0]<=t)n++;
    const [a,b]=words[n];
    return n+rise(.05,.93,(t-a)/(b-a));
  }
  function arc(camera,n,v){
    const u=sin(PI*v);
    return camera(6*n+3.72+.79*sin(n*1.977)*u,cos(PI*v)*(1.99+.22*cos(n*1.3)),-.09+u**.72*(3.92+1.05*cos(2.12*n)));
  }
  let last=-1,records=[];
  function board(time){
    const t=round(time*60)/60;
    if(last===t)return records;
    const project=camera(t);
    last=t;records=[];
    for(let n=0;n<floor(written(t)+.00001);n++){
      const points=Array.from({length:41},(_,i)=>arc(project,n,i/40));
      const [x,y,z]=points[20];
      if(z<.2||z>100)continue;
      if(!points.some(([a,b,c])=>a>54&&a<1866&&b>85&&b<938&&c>2.5))continue;
      records.push({x,y,z,points,n,time:scenes[n],code:code[n],name:names[n]});
    }
    return records;
  }
  function nearest(time,X,Y,wide=false){
    let best=Infinity,hit=null;
    for(const q of board(time)){
      const limit=wide?84:44;
      for(let j=1;j<q.points.length;j++){
        const [x,y,z]=q.points[j-1],p=q.points[j];
        if(z<.3||p[2]<.3)continue;
        const dx=p[0]-x,dy=p[1]-y;
        const u=clamp(((X-x)*dx+(Y-y)*dy)/max(.01,dx*dx+dy*dy));
        const xx=x+u*dx,yy=y+u*dy,r=hypot(X-xx,Y-yy);
        const score=r+Math.min(1,.00001*q.z);
        if(r>limit||score>best)continue;
        best=score;hit={...q,hx:xx,hy:yy};
      }
    }
    return hit;
  }
  function draw(g,time,hit){
    g.save();
    for(const q of board(time)){
      const active=q.n===hit?.n;
      const r=active?11:6;
      if(active){
        g.lineCap='round';g.lineJoin='round';
        g.beginPath();
        q.points.forEach(([x,y,z],j)=>{
          if(z<=2.5)return;
          if(j===0||q.points[j-1][2]<=2.5)g.moveTo(x,y);else g.lineTo(x,y);
        });
        g.strokeStyle='#032963b8';g.lineWidth=14;g.stroke();
        g.strokeStyle='#54faff';g.lineWidth=5;g.stroke();
        g.strokeStyle='#f5ffff';g.lineWidth=1.8;g.stroke();
        g.beginPath();g.arc(hit.hx,hit.hy,14,0,2*PI);g.stroke();
      }
      g.beginPath();g.arc(q.x,q.y,r,0,2*PI);g.fillStyle='#031638';g.fill();
      g.lineWidth=active?3.1:1.92;g.strokeStyle=active?'#fff':'#80efff';g.stroke();
      g.beginPath();g.arc(q.x,q.y,r*.49,0,2*PI);g.fillStyle='#67fbff';g.fill();
    }
    g.restore();
  }
  window.crossing={camera,nearest,arc,board,written,draw};
})();
