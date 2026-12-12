#version 330
in vec2 uv;
out vec4 frag;
uniform float t,strand,particle,hit,release,tilt;
uniform vec3 eye,front,rightV,downV,frame;
uniform vec3 hub,lamp,guide;
const vec3 ice=vec3(.024,.777,1.),sea=vec3(.019,.092,.28),sky=vec3(.11,.35,1.);
const float PI=3.14159265;
float H(vec2 p){vec3 q=fract(p.xyx*vec3(.1031,.11369,.13787));q+=dot(q,q.yzx+19.19);return fract((q.x+q.y)*q.z);}
float n(vec2 x){
 vec2 a=floor(x),b=fract(x);b=b*b*(3.-2.*b);
 return mix(mix(H(a),H(a+vec2(1,0)),b.x),mix(H(a+vec2(0,1)),H(a+1.),b.x),b.y);
}
float shimmer(vec2 st){
 float k=0.,w=.5;
 for(int i=0;i<4;i++){
   k+=w*n(st);
   st=mat2(1.66,-1.24,1.24,1.66)*st+.57;
   w*=.54;
 }
 return k;
}
float marks(float d,float w){
  float f=fwidth(d);return (1.-smoothstep(w,w+max(.0001,f),abs(fract(d)-.5)))*(1.-smoothstep(.23,.7,f));
}
void main(){
 vec2 p=uv*vec2(1920.,1080.);
 vec2 xy=(p-frame.xy)/frame.z;
 vec3 D=normalize(front+rightV*xy.x+downV*xy.y);
 float hz=D.y;
 float a=atan(D.x,-D.z);
 float phi=asin(clamp(hz,-1.,1.));
 float horizon=exp(-9.8*abs(hz));
 vec3 c=vec3(.005,.019,.082)+sky*(.27*horizon);
 vec2 s=vec2(a*3.8,phi*3.4);
 float nebula=shimmer(vec2(s.x+.024*t,s.y*.62+.4*sin(a*5.8)));
 float curtain=shimmer(vec2(s.x*7.2-.12*t,2.4*s.y));
 c+=mix(sky,ice,curtain)*(.084+.12*horizon)*pow(max(nebula,0.),2.3);
 c+=.23*ice*exp(-160.*abs(hz))*(.3+.7*curtain);
 vec3 target=vec3(-.75308,2.384147,-72.0);
 vec3 B=normalize(target-eye);
 float r=length(D-B);
 float door=smoothstep(10.85,12.,strand);
 c+=ice*(door*.28+release*.46)*exp(-9.45*r);
 c+=ice*exp(-220.*r)*door;
 float flare=exp(-1400.*abs(D.y-B.y))*exp(-5.87*r)+exp(-1679.*abs(D.x-B.x))*exp(-17.*r);
 c+=mix(ice,vec3(.9,1.,1.),release)*flare*door*(.34+.44*release);
 float lat=marks(phi*8.+.5,.0011);
 float lon=marks(a*8.+.5,.0011);
 c+=sky*.092*(lat+lon);
 if(hz>=-.015){
   for(int j=0;j<3;j++){
     float i=float(j),scale=26.+i*24.;
     vec2 g=vec2(a+.00051*t,phi)*scale;
     vec2 lo=floor(g);float seed=H(lo);
     if(seed<.68)continue;
     vec2 z=fract(g)-.22-.56*vec2(H(lo+3.4),H(lo+8.1));
     float flicker=.8+.2*cos(64.*seed+2.*t);
     float l=1.-smoothstep(.0,.016+scale*.0017,length(z));
     c+=mix(sky,vec3(.68,.92,1.),seed)*(l*.89+.075*exp(-17.*length(z)))*flicker;
   }
   float ring=marks(r*8.+.52,.0022);
   c+=sky*.15*door*ring*exp(-2.3*r);
 }else{
   float L=-(3.8+eye.y)/hz;
   vec2 q=eye.xz+D.xz*L;
   float fade=1.-smoothstep(34.,180.,L);
   float w1=.026*sin(dot(q,vec2(1.91,1.19))-1.94*t);
   float w2=.071*cos(dot(q,vec2(-.54,.91))-1.3*t);
   float w3=.044*sin(dot(q,vec2(1.23,-.21))-.89*t);
   float w=w1+w2+w3;
   float wobble=n(q*vec2(1.,5.)-.46*t);
   float cont=marks(7.45*w+.16*wobble+.5,.017);
   float grid=marks(q.x*.1667+w,.002)+marks(q.y*.1667+w,.002);
   float x=2.65*sin(-.152*q.y-1.37)+.67*sin(-.39*q.y+.76);
   float corridor=exp(-abs(x-q.x)*.28)*smoothstep(-5.,2.,-q.y)*smoothstep(-4.,.0,strand*6.+q.y);
   float l=length(q-vec2(x,-particle));
   float wave=marks(.77*l-.74*t+w,.018);
   c+=fade*sky*(.078*grid+.094*cont+.048*wobble+.18*wave*exp(-.105*l));
   c+=ice*fade*corridor*(.1+.28*cont+.12*wobble*hit);
   vec2 shore=q-hub.xz;
   float radius=length(shore);
   float crest=marks(.52*radius-.87*t+.61*w,.017);
   float arc=marks(radius*.31+.5,.012);
   float dial=marks(atan(shore.y,shore.x)*15.2789,.045)*exp(-1.6*abs(radius-8.1));
   c+=fade*ice*(.09+.34*crest+.17*arc+.34*dial)*exp(-.2*abs(radius-6.3));
   float moon=exp(-68.*abs(a-atan(B.x,-B.z)));
   c+=ice*door*moon*(.15+.92*pow(wobble,3.))*exp(-abs(hz)*3.);
 }
 vec3 beacon=normalize(lamp-eye);
 float d=length(D-beacon);
 float blink=.6+.32*hit+.18*cos(3.8*t);
 float halo=.36*exp(-19.*d)+.57*exp(-103.*d);
 float beam=.39*exp(-784.*abs(dot(D-beacon,downV))-10.*d);
 c+=ice*blink*(halo+beam);
 float arrival=length(D-normalize(guide-eye));
 c+=ice*.26*exp(-34.*arrival)*(1.-smoothstep(11.8,12.,strand));
 c+=.013*(H(p+floor(t*13.))-.5);
 c+=vec3(.15,.55,1.)*release*exp(-2.96*r);
 c*=1.-.29*dot(uv-.5,uv-.5);
 frag=vec4(c,1.);
}
