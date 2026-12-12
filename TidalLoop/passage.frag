#version 330
// Two independent animated plates. Every mapping is the identity at its outside endpoint.
in vec2 uv;
uniform sampler2D A,B;
uniform int method;
uniform float signum,phase,t,strike;
out vec4 pixel;
const vec2 ar=vec2(1.7777778,1.);
const float PI=3.14159265359;
const vec3 cyan=vec3(.076,.92,1.);
const vec3 pearl=vec3(.74,.94,1.);
const vec3 blue=vec3(.116,.35,1.);
float hash(vec2 p){
 vec3 v=fract(vec3(p.xyx)*vec3(.1031,.1030,.0973));v+=dot(v,v.yzx+33.33);return fract((v.x+v.y)*v.z);
}
float ink(float d,float w){return 1.-smoothstep(.0,w,abs(d));}
vec3 sampleAt(sampler2D s,vec2 p,vec2 motion){
 p=1.-abs(mod(p,2.)-1.);
 return .44*texture(s,p).rgb+.23*texture(s,p-motion*.33).rgb+
        .20*texture(s,p-motion*.67).rgb+.13*texture(s,p-motion).rgb;
}
void main(){
 float f=smoothstep(0.,1.,phase);
 float v=4.*f*(1.-f),x=signum>0.?uv.x:1.-uv.x,y=signum>0.?uv.y:1.-uv.y;
 vec2 q=(uv-.5)*ar,prev=uv,next=uv,motion=vec2(0.);
 vec3 glow=vec3(0.);
 float m=f,light=1.;
 if(method==1){ // The typecase rekeys by row, then by individual cell.
    vec2 grid=uv*vec2(192.,72.),cell=floor(grid);
    vec2 s=fract(grid);
    float L=hash(vec2(cell.y,5.2)),r=hash(cell);
    float d=f-(x*.59+.24*L+.17*r);
    m=smoothstep(-.067,.067,d);
    float active=ink(d,.157);
    prev.x+=.059*signum*v*active*L;
    next.x-=.053*signum*v*active*(1.-L);
    light=1.-.47*active;
    float b=step(.66,r);
    float bit=mix(ink(length((s-.5)*vec2(1.,.72))-.198,.105),ink(s.x-.5,.091),b)*(1.-step(.29,abs(s.y-.5)));
    glow=active*(mix(blue,cyan,L)*bit*(.4+.6*r)+.12*cyan*step(.73,r));
 }else if(method==2){ // Light falls across the cylindrical curl of a sheet.
    float r=x+.14*(y-.5)+.038*sin(y*3.14159);
    float d=1.54*f-.27-r;
    float u=clamp(.5+d*3.,0.,1.);
    float k=sin(u*PI);
    m=smoothstep(-.014,.018,d);
    float curl=.087*k;
    prev.x+=signum*curl;
    next.x-=signum*.31*curl;
    prev.y-=(uv.y-.5)*k*.093;
    light=1.-.39*ink(d-.072,.11)-.21*ink(d+.036,.08);
    glow=(.24*k+.7*ink(d,.007))*pearl+.43*blue*ink(d+.025,.003);
    motion=vec2(v*.007*signum,0.);
 }else if(method==3){ // The horizontal line turns into a travelling refractive surface.
    float fx=uv.x*6.283185;
    float wave=sin(fx*1.67-4.*f)*.051+.016*sin(fx*4.+7.*f);
    float d=1.41*f-.2-y-wave;
    float r=ink(d,.177);
    m=smoothstep(-.056,.068,d);
    float offset=signum*r*sin(67.*d+wave*11.)*.031;
    prev.y+=offset; next.y-=offset;
    prev.x+=.035*r;next.x-=.035*r;
    glow=cyan*(.42*ink(d,.007)+.18*ink(d-.021,.004)+.09*r);
    motion=vec2(0.,signum*v*.007);
 }else if(method==4){ // Staggered rolling strips transport a memory across the page.
    float j=floor(uv.y*13.);
    float w=smoothstep(.025*j,.69+.025*j,f);
    float pos=x+w;
    prev.x+=signum*w;next.x-=signum*(1.-w);
    m=smoothstep(.98,1.02,pos);
    motion=vec2(.018*signum*sin(PI*w),0.);
    light=.99-.16*sin(PI*w);
    glow=cyan*(.13*ink(fract(uv.y*13.)-.5,.014)+.61*ink(pos-1.,.009));
 }else if(method==5){ // Shear about the tangent. The distance vanishes at the hinge.
    float z=x+.23*y+.052*sin(y*6.+3.*f);
    float d=1.66*f-z-.218;
    m=smoothstep(-.085,.085,d);
    float u=ink(d,.33),k=signum*clamp(d*8.,-1.,1.);
    prev+=vec2(.093,.215)*u*k;
    next-=vec2(.042,.12)*u*k;
    light=1.-.32*u;
    glow=cyan*(.6*ink(d,.004)+.24*ink(d-.027,.003)+.16*ink(d+.056,.003));
    glow+=blue*ink(d,.117)*(.4+.39*cos(632.*d));
    motion=vec2(.002,.008)*signum*u;
 }else if(method==6){ // Torsion about an off-frame pivot carries both layers through.
    vec2 base=vec2(.14*signum,.91);
    float rad=length(q-base);
    float theta=atan(q.x-base.x,base.y-q.y);
    float d=f*2.78-1.39-signum*(theta+.31*(rad-1.));
    float a=signum*v*.225;
    vec2 tangent=vec2((q-base).y,-(q-base).x)/ar;
    prev-=a*tangent*clamp(f*1.9,0.,1.);
    next+=a*tangent*clamp((1.-f)*1.9,0.,1.);
    motion=signum*v*.011*tangent;
    m=smoothstep(-.24,.24,d);
    glow=ink(d,.22)*(.42*cyan*ink(fract(rad*96.)-.5,.13)+.22*blue);
 }else if(method==7){ // The minute hand wipes along an arc, hinged outside the page.
    vec2 rel=vec2(x-.5,y+1.39);
    float r=length(rel);
    float d=.997*(f-.5)-atan(rel.x,rel.y);
    float ticks=ink(fract(r*39.)-.5,.13);
    m=smoothstep(-.034,.034,d);
    light=1.-.46*ink(d-.023,.048);
    glow=cyan*(.61*ink(d,.003)+ticks*ink(d+.011,.015))+.32*pearl*ink(d-.012,.002);
    vec2 tangent=vec2(rel.y,-rel.x)*.046*signum*v/ar;
    prev+=tangent;next-=tangent;
    motion=tangent*.13;
 }else if(method==8){ // Constellation exchange, no global zoom.
    vec2 cell=floor(uv*vec2(210.,118.));
    float b=hash(cell);
    float a=hash(floor(cell/5.));
    float d=f-.46*b-.29*a-.25*y;
    m=smoothstep(-.086,.086,d);
    float r=ink(d,.233);
    prev.y-=r*v*.085*signum*a;next.y+=r*v*.065*signum*b;
    glow=ink(d,.079)*mix(blue,pearl,b)*.84*ink(length(fract(uv*vec2(210.,118.))-.5),.41);
 }else if(method==9){ // The moving beacon skims across the lens, no exposure pop.
    float d=x+.17*(.5-y)-1.6*f+.3;
    m=1.-smoothstep(-.21,.21,d);
    float w=exp(-10.*abs(d));
    prev.x+=w*signum*.038;next.x-=w*signum*.027;
    glow=w*(.27*cyan+.37*pearl*exp(-6.*abs(y-.35-.3*f)));
    motion=vec2(.012*signum*v,0.);
 }else if(method==10){ // Interchange the left and right half-planes in opposite directions.
    float s=smoothstep(.49,.51,x);
    float travel=mix(1.-y,y,s);
    float d=f-travel;
    m=smoothstep(-.055,.055,d);
    prev.y+=(s*2.-1.)*.13*v*signum;
    next.y-=(s*2.-1.)*.13*v*signum;
    motion=vec2(0.,.012*v*(s*2.-1.)*signum);
    glow=cyan*(.44*ink(d,.012)+.21*ink(x-.5,.0016));
 }else if(method==11){ // Time-base dropout. Part of each row goes missing before the next arrives.
    float n=hash(vec2(floor(uv.y*82.),42.));
    float j=hash(floor(uv*vec2(26.,24.)));
    float d=f-.43*n-.26*j-.31*x;
    m=smoothstep(-.041,.041,d);
    float slip=(n-.5)*(.12+.21*j)*v;
    prev.x+=slip*f;next.x-=slip*(1.-f);
    light=1.-.83*ink(d,.18);
    glow=step(.67,j)*ink(d,.13)*blue*ink(fract(uv.y*114.)-.5,.23);
 }
 // Identical start and end pixels even when the direction, palette or grid changes.
 float hold=smoothstep(0.,.117,f)*(1.-smoothstep(.883,1.,f));
 m=mix(f,m,hold);
 vec3 a=sampleAt(A,mix(uv,prev,hold),motion);
 vec3 b=sampleAt(B,mix(uv,next,hold),motion);
 vec3 col=mix(a,b,m)*mix(1.,light,hold)+glow*hold;
 pixel=vec4(col,1.);
}
