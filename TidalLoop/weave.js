/* The controls are small mechanisms. A single damped oscillator loop sleeps at rest.
   Only the drawing moves; focus rings and hit targets keep their layout positions. */
addEventListener('DOMContentLoaded',()=>{
  const reduced=matchMedia('(prefers-reduced-motion: reduce)');
  const $=s=>document.querySelector(s), $$=s=>Array.from(document.querySelectorAll(s));
  const TAU=2*Math.PI,clip=(v,r=1)=>Math.min(r,Math.max(-r,v)),fmt=n=>n.toFixed(3);
  const logo=$('#home svg'),dial=$('#look svg'),chap=$('#chapters svg'),wide=$('#fs svg');
  const tails=(r,n)=>Array.from({length:n},(_,i)=>'<circle r="'+(r*(1-i/n*.74))+'" fill="#47fcff" stroke="none"/>').join('');
  logo.innerHTML='<g transform="translate(27 27)">'+
    '<circle r="19" opacity=".86"/><g data-frame><path d="M0 -25V25 M-8 0H8"/><path d="M0 -15Q2 -1 11 0Q2 1 0 15Q-2 1 -11 0Q-2 -1 0 -15Z" data-core fill="currentColor"/></g>'+
    '<g data-wheel><ellipse rx="26" ry="8"/><ellipse data-second rx="26" ry="8" opacity="0" stroke-width=".9" stroke="#61aaff"/>'+
    '<g data-tail opacity="0">'+tails(2.1,7)+'</g><circle data-sun r="3" fill="#3ff9ff" stroke="#eaffff" stroke-width=".78"/></g></g>';
  dial.innerHTML='<g transform="translate(12 12)"><circle r="7.5"/><path d="M0 -10V10" data-frame/>'+
    '<g data-wheel><ellipse rx="12" ry="3.8"/><ellipse data-second rx="12" ry="3.8" opacity="0" stroke-width="1"/>'+
    '<circle data-sun r="1.7" stroke="none" fill="#5dfaff"/></g></g>';
  chap.innerHTML=[6,12,18].map((y,i)=>'<path d="M3 '+y+'H'+[21,15,19][i]+'"/>').join('');
  wide.innerHTML=['M9 4H4V9','M15 4H20V9','M4 15V20H9','M15 20H20V15'].map(d=>'<path d="'+d+'"/>').join('');
  for(const s of [logo,dial,chap,wide])s.setAttribute('viewBox',s===logo?'0 0 54 54':'0 0 24 24');
  const stars=[];
  function bearing(el,big){
    const wheel=el.querySelector('[data-wheel]'),ring=wheel.querySelector('ellipse'),
          extra=el.querySelector('[data-second]'),planet=el.querySelector('[data-sun]'),
          tail=el.querySelector('[data-tail]'),frame=el.querySelector('[data-frame]'),
          core=el.querySelector('[data-core]'),inks=tail?[...tail.children]:[];
    return (h,x,y,a,speed)=>{
      const radius=big?26:12,ry=(big?8:3.8)*(1+h*.25+clip(y)*.37+h*.18*Math.sin(a*1.4));
      const tilt=-35+29*x+14*y+14*h*Math.sin(a*.52);
      const position=(c,p)=>{c.setAttribute('cx',fmt(radius*Math.cos(p)));c.setAttribute('cy',fmt(ry*Math.sin(p)))};
      wheel.setAttribute('transform','rotate('+fmt(tilt)+')');
      ring.setAttribute('ry',fmt(ry));
      extra.setAttribute('transform','rotate('+fmt(-83*h-18*y)+')');
      extra.setAttribute('opacity',fmt(Math.max(0,.66*h)));
      frame.setAttribute('transform','rotate('+fmt(12*x-9*y)+')');
      if(core)core.setAttribute('transform','rotate('+fmt(-a*90/Math.PI)+') scale('+fmt(1+.09*h+.08*h*Math.sin(2*a))+')');
      position(planet,a);
      if(tail){
        tail.setAttribute('opacity',fmt(clip(Math.abs(speed)*.21)*.83));
        inks.forEach((c,j)=>{position(c,a-.038*speed*(j+1));c.setAttribute('opacity',fmt(.76-j*.089))});
      }
    };
  }
  const active=new Set();
  let frameId=0,last=0;
  function animate(ms){
    frameId=0;
    const dt=Math.min(.04,Math.max(.001,(ms-last)*.001));last=ms;
    const steps=Math.ceil(dt*180),ds=dt/steps;
    for(const s of active){
      if(s.target&&!s.b.matches(':hover,:focus-visible')){s.target=0;s.down=0;s.rest=Math.round((s.angle+s.speed*.13)/TAU)*TAU}
      const on=s.target&&!reduced.matches?1:0;
      for(let j=0;j<steps;j++){
        const pull=(i,target,frequency,drag)=>{
          const point=s.axes[i];point.v+=ds*((target-point.q)*frequency*frequency-2*drag*frequency*point.v);
          point.q+=point.v*ds;
        };
        pull(0,on,17,.54);pull(1,on*s.x,21,.62);pull(2,on*s.y,21,.62);pull(3,s.down*on,33,.62);
        pull(4,s.axes[0].q,18,.65);pull(5,s.axes[4].q,18,.65);
        if(on)s.speed+=((s.b.id==='home'?4.7:3.8)+s.x*1.55-s.speed)*ds*5.7;
        else s.speed+=ds*(119*(s.rest-s.angle)-14.7*s.speed);
        s.angle+=s.speed*ds;
      }
      const settle=!on&&s.axes.every(p=>Math.abs(p.q)<.001&&Math.abs(p.v)<.015)&&Math.abs(s.speed)<.012&&Math.abs(s.angle-s.rest)<.003;
      if(settle||reduced.matches){
        active.delete(s);s.angle=s.speed=s.rest=0;s.axes.forEach(p=>p.v=p.q=0);s.draw(true);
      }else s.draw(false);
    }
    if(active.size)frameId=requestAnimationFrame(animate);
  }
  function wake(o){
    if(reduced.matches)return;
    active.add(o);if(!frameId){last=performance.now();frameId=requestAnimationFrame(animate)}
  }
  function bind(b){
    const icon=b.querySelector('svg'),thumb=b.querySelector('img');
    const axes=Array.from({length:6},()=>({q:0,v:0}));
    const s={b,axes,angle:0,speed:0,x:0,y:0,target:0,down:0,rest:0};
    const planet=icon===logo||icon===dial?bearing(icon,icon===logo):null;
    const id=b.id,parts=Array.from((icon||b).children);
    s.draw=(stop)=>{
      const [h,x,y,press,late,echo]=axes.map(o=>o.q),a=s.angle;
      const force=h*.155-press*.24;
      if(icon){
        const sx=(id==='go'||id==='enter'?h*2.15:0)+(id==='home'?x*3.6:x*2.65);
        const sy=(id==='explore'?h*(2.8+2*Math.sin(a*1.93)):0)+y*2.3;
        icon.style.translate=stop?'':fmt(sx)+'px '+fmt(sy)+'px';
        icon.style.scale=stop?'':fmt(1+force);
        icon.style.rotate=stop?'':fmt(b.classList.contains('close')?90*h:(id==='go'||id==='run'?7*y:5*x))+'deg';
        icon.style.filter=stop?'':'drop-shadow(0 0 '+fmt(Math.max(0,5.6*h))+'px rgba(52,224,255,'+fmt(Math.max(0,h*.81))+'))';
      }
      if(planet)planet(h,x,y,a,s.speed);
      if(icon===wide){
        parts.forEach((p,i)=>{const lift=[h,late,late,echo][i]*2.69;
          p.setAttribute('transform','translate('+fmt(i%2?lift:-lift)+' '+fmt(i>=2?lift:-lift)+')')});
      }else if(icon===chap){
        parts.forEach((p,i)=>{
          const z=[h,late,echo][i];
          p.setAttribute('transform','translate('+fmt([1.18,2.76,-1.27][i]*z+Math.sin(a+i)*z)+','+fmt((i-1)*z*1.48)+')');
        });
      }else if(id==='mix'){
        parts.forEach((bar,i)=>{
          bar.style.scale=stop?'':'1 '+fmt(1+(.24+.46*Math.sin(a*2.4-i*1.29))*[echo,late,h,late,echo][i]-.33*press);
          bar.style.translate=stop?'':fmt((i-2)*h*.72)+'px '+fmt(1.5*y)+'px';
          bar.style.boxShadow=stop?'':'0 0 8px #33ddff99';
        });
      }else if(id==='capt'){
        b.style.letterSpacing=stop?'':fmt(.03+.14*h)+'em';b.style.boxShadow=stop?'':'0 0 13px #51eaff4d';
      }else if(id==='section'){
        const line=b.querySelector('b');if(line)line.style.scale=stop?'':fmt(1+.46*h-.28*press)+' 1';
      }else if(thumb){
        thumb.style.transform=stop?'':'perspective(550px) rotateX('+fmt(-y*5)+'deg) rotateY('+fmt(x*6)+'deg) translateY('+fmt(h*-3)+'px)';
      }
    };
    s.draw(true);
    function point(e){
      const r=b.getBoundingClientRect();
      if(!r.width)return;
      const x=clip(2*(e.clientX-r.left)/r.width-1),y=clip(2*(e.clientY-r.top)/r.height-1);
      if(planet)s.speed+=clip(x-s.x,.28)*1.28;
      s.x=x;s.y=y;
    }
    function enter(e){
      if(e.pointerType)point(e);else s.x=s.y=0;
      if(!s.target){s.target=1;axes[0].v+=2.22;s.speed+=.81}
      wake(s);
    }
    function exit(){
      s.target=0;s.down=0;s.rest=TAU*Math.round((s.angle+.13*s.speed)/TAU);wake(s)
    }
    b.addEventListener('pointerenter',enter);b.addEventListener('pointermove',point,{passive:true});
    b.addEventListener('pointerleave',exit);b.addEventListener('pointercancel',exit);
    b.addEventListener('pointerdown',e=>{enter(e);s.down=1;axes[3].v+=13;wake(s)});
    b.addEventListener('pointerup',e=>{s.down=0;s.speed+=1.38;wake(s);if(e.pointerType==='touch')exit()});
    b.addEventListener('focus',e=>{if(b.matches(':focus-visible'))enter(e)});
    b.addEventListener('blur',()=>{if(!b.matches(':hover'))exit()});
    stars.push(s);
  }
  $$('button').filter(b=>b.querySelector('svg,img')||['mix','section','capt'].includes(b.id)).forEach(bind);
  addEventListener('blur',()=>{for(const s of active){s.target=s.down=0;s.rest=Math.round(s.angle/TAU)*TAU}});
});
