/* At speed the atlas crosses 8 s in one request. Inside the current second it
   resolves to 125 ms slices. Each consumer owns one cancellable demand. */
(() => {
 'use strict';
 const version=new URL(document.currentScript.src).search;
 const cache=new Map(), queue=new Map(), slots=new Map();
 let serial=0, busy=0;
 const constrained=(navigator.deviceMemory||8)<=4||navigator.connection?.saveData;
 const limit=constrained?4:6;
 let reel='';
 // A full reel of low-resolution fast frames costs 1.3 MB on disk and
 // about 34 MiB decoded. Only arm it after the first gesture. A coarse reel
 // belongs to one print at a time; details always use the smaller LRU.
 const local=location.protocol==='file:'||['localhost','127.0.0.1','[::1]'].includes(location.hostname);
 // effectiveType is an estimate for the WAN. It doesn't describe a loopback disk.
 const economical=constrained||(!local&&/^(slow-)?2g$|^3g$/.test(navigator.connection?.effectiveType||''));
 function pin(key){return reel&&key[0]===reel&&key[1]==='5'}
 function prune(){
   let extra=0;
   for(const [key,record] of cache)if(!record.active&&!pin(key))extra++;
   for(const [key,record] of cache){
     if(extra<=limit)break;
     if(!record.active&&!pin(key)){cache.delete(key);extra--}
   }
 }
 function release(){
   reel='';
   for(const [k,v] of queue)if(!v.requests.size)queue.delete(k);
   prune();
 }
 function arm(words,time){
   const letter=words?'a':'b';
   if(economical||reel===letter||document.hidden)return;
   release();reel=letter;
   const start=Math.max(0,Math.min(26,Math.floor(time/8)));
   // Alternate both directions from the active time. Demand always wins.
   const order=Array.from({length:27},(_,j)=>j).sort((a,b)=>Math.abs(a-start)-Math.abs(b-start));
   for(const i of order){
     const key=letter+(500+i);
     if(cache.has(key)||queue.has(key))continue;
     queue.set(key,{key,w:192,requests:new Set(),prio:-10-Math.abs(i-start)});
   }
   pump();
 }
 document.addEventListener('visibilitychange',()=>{if(document.hidden)release()});
 function address(t,words,fast){
   const n=Math.max(0,Math.min(fast?424:1698,Math.round(t*(fast?2:8))));
   const count=fast?16:8;
   const id=(fast?500:0)+Math.floor(n/count);
   const key=(words?'a':'b')+String(id).padStart(3,'0');
   return {key,n:n%count,tm:n/(fast?2:8),w:fast?192:480,h:fast?108:270};
 }
 function offer(img,stamp,view){
   if(!img||slots.get(view.el)!==view)return false;
   // Never let a later, coarse response overwrite a finer frame.
   if(view.shown>=stamp.w)return false;
   view.shown=stamp.w;
   const {el,cb}=view,{n,w,h}=stamp;
   const g=el.getContext('2d',{alpha:false});
   g.drawImage(img,(n%4)*w,(n>>2)*h,w,h,0,0,el.width,el.height);
   cb?.(stamp.tm,stamp.key+':'+n);
   return true;
 }
 function pump(){
   while(busy<3&&queue.size){
     let item;
     for(const job of queue.values()){
       for(const v of job.requests)if(slots.get(v.el)!==v||v.shown>=job.w)job.requests.delete(v);
       if(!job.requests.size){
         if(!pin(job.key)){queue.delete(job.key);continue}
         if(busy>=2)continue;
         job.prio=Math.min(-1,job.prio);
       }
       if(!item||item.prio<job.prio)item=job;
     }
     if(!item)return;
     queue.delete(item.key);
     const key=item.key, record={active:true,requests:item.requests};
     cache.set(key,record);busy++;
     const img=new Image();
     img.decoding='async';img.fetchPriority=item.requests.size?'high':'low';
     img.src='strips/'+key+'.webp'+version;
     img.decode().then(()=>{
       record.image=img;
       for(const view of record.requests)offer(img,item.w===192?view.fast:view.fine,view);
     }).catch(()=>{cache.delete(key)}).finally(()=>{
       busy--;record.active=false;record.requests.clear();
       prune();
       pump();
     });
   }
 }
 function enqueue(stamp,v,p){
   const {key,w}=stamp;
   const c=cache.get(key);
   if(c){
     cache.delete(key);cache.set(key,c);
     if(c.active)c.requests.add(v);else offer(c.image,stamp,v);
     return;
   }
   let j=queue.get(key);
   if(!j){j={key,w,requests:new Set()};queue.set(key,j)}
   j.requests.add(v);j.prio=p;
 }
 window.strips={
   arm,release,
   cancel(el){slots.delete(el)},
   paint(el,t,words,fast,cb){
     const fine=address(t,words,false),coarse=address(t,words,true);
     const old=slots.get(el);
     if(old&&old.fine.key===fine.key&&old.fine.n===fine.n&&old.fast.key===coarse.key&&old.fast.n===coarse.n&&(old.shown>=480||old.detail||fast)){
       old.cb=cb;
       return;
     }
     const v={el,cb,fine,fast:coarse,shown:0,detail:!fast};
     slots.set(el,v);
     if(cache.has(fine.key))enqueue(fine,v,++serial);
     if(v.shown<480&&(fast||cache.has(coarse.key)||pin(coarse.key)))enqueue(coarse,v,++serial);
     if(!fast&&!cache.has(fine.key))enqueue(fine,v,++serial);
     pump();
   }
 };
})();
