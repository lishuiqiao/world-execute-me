#version 330
// Camera-space compositing: the projection matrix is shared by mesh, sky, and light.
in vec2 uv;
uniform sampler2D picture,body,alphabet;
uniform float t,drive,amount,ph,sector,angle,cut,sgn,tag;
uniform vec3 eye,forward,rightward,down;
uniform int flight,into;
uniform vec2 shift;
uniform float exposure;
out vec4 pixel;
const float T=6.28318530718;
const vec2 ar=vec2(1.77777778,1.);
const vec3 cyan=vec3(.08,.96,1.);
const vec3 lapis=vec3(.143,.37,.87);
const vec3 silver=vec3(.85,.962,1.);
const vec3 ink=vec3(.009,.035,.119);
float hash(vec2 p){
 vec3 v=fract(vec3(p.xyx)*vec3(.1031,.1030,.0973));v+=dot(v,v.yzx+33.33);return fract((v.x+v.y)*v.z);
}
mat2 rot(float a){return mat2(cos(a),sin(a),-sin(a),cos(a));}
float line(float x,float w){return 1.-smoothstep(0.,w,abs(x));}
float ring(vec2 p,float r,float w){return line(length(p)-r,w);}
float grad(float a,float n){return abs(fract(a*n+.5)-.5);}
float clock(vec2 p,float r,float scale){
 float rad=length(p),a=atan(p.y,p.x)/T;
 float q=(rad-r)/scale;
 float h=line(grad(a,120.),.11)*line(q,.013)+line(grad(a,12.),.024)*line(q,.036);
 return (h+.63*line(q,.0023)+.39*line(q+.041,.002));
}

vec3 heavens(vec3 ray,vec2 p){
 float yaw=atan(ray.y,ray.x);
 vec2 sky=vec2(yaw,asin(clamp(ray.z,-1.,1.)));
 vec3 col=ink+vec3(.014,.046,.148)*max(0.,1.-.66*length(p));
 float lat=sky.y;
 float horizon=exp(-10.*abs(lat));
 col+=vec3(.021,.121,.32)*horizon+.141*cyan*exp(-286.*abs(lat));
 float longitudes=line(grad(yaw/T,48.),.018);
 float parallels=line(grad(lat/T,48.),.011);
 col+=lapis*(.12*longitudes+.067*parallels)*(.31+.69*horizon);
 float notch=line(grad(yaw/T,480.),.073)*line(lat,.021);
 col+=mix(cyan,silver,.46)*notch*.38;
 float ribbon=sin(3.*yaw+t*.074)*.25+.071*sin(yaw*9.-t*.19);
 col+=lapis*.13*exp(-4.*abs(lat+ribbon));
 for(int j=0;j<3;j++){
    vec2 s=sky*(54.+float(j)*72.)+float(j)+vec2(.057*t,.021*t);
    float b=hash(floor(s));
    float v=smoothstep(.947,1.,b)*exp(-159.*dot(fract(s)-.5,fract(s)-.5));
    col+=mix(lapis,silver,b)*v;
 }
 // The base remains in world space. The observer below it sees a reflected ephemeris.
 float plane=flight==3?1.6:-2.12;
 float h=(plane-eye.z)/ray.z;
 if(h>.0&&h<84.){
   vec2 pos=eye.xy+h*ray.xy;
   float a=atan(pos.y,pos.x)/T;
   vec2 tide=pos+vec2(.4*sin(a*22.+.95*t),.3*cos(1.37*t-8.*a));
   float rad=length(tide);
   float sea=.051*sin(1.622*pos.x+1.381*pos.y-.83*t)
          +.039*cos(1.557*pos.y-.883*pos.x-1.65*t)
          +.018*sin(7.411*pos.x+1.08*t);
   float wave=rad*.51+sea-.36*t;
   float ripple=(1.-smoothstep(.021,.021+fwidth(wave),grad(wave,1.)))*(1.-smoothstep(.09,.79,fwidth(wave)));
   float splash=exp(-.41*abs(rad-3.997))+.57*exp(-.5*abs(rad-9.));
   float spark=.5+.5*sin(t*.9+18.*a+2.*rad);
   col+=lapis*(.043+.45*ripple)*splash*(.58+.42*spark);
   col+=cyan*.16*exp(-6.*abs(rad-3.151))*(.62+.38*drive);
   float chain=hash(floor(pos*6.));
   float glint=smoothstep(.963,.998,chain)*exp(-32.*dot(fract(pos*6.)-.5,fract(pos*6.)-.5));
   col+=cyan*(.38+.21*sin(8.*chain+t*2.19))*glint*(1.-smoothstep(9.,24.,rad));
   float r=length(pos);
   float g=clock(pos,7.64,8.)+.58*clock(rot(.046*t)*pos,8.62,7.);
   g+=.34*line(grad(r,1.),.024)+.29*line(grad(a,12.),.011);
   g+=.48*ring(pos,5.2,.038);
   col+=g*mix(lapis,cyan,.43)*.81*(1.-smoothstep(7.,14.,r));
   col+=.21*lapis*ring(pos,12.,.034);
   float u=fract(a*2.+t*.003);
   if(r>8.78&&r<9.58){
      vec2 tex=vec2(u,(floor(sector)+clamp((9.58-r)/.8,0.,1.))/12.);
      col+=silver*.81*textureLod(alphabet,tex,.75).a;
   }
   if(flight==3){
     float x=pos.x,y=pos.y;
     col+=cyan*.093*exp(-2.6*abs(sin(1.81*x+.74*t+sin(y))+.94*cos(y*2.07+.92*t+sin(x))))*(1.-smoothstep(7.,24.,r));
   }
 }
 return col;
}
// Evaluate an oblique scanning light through the mist at the height of the lantern.
// The beam rotates with the beacon; no overlay fixed to the centre of the image.
vec3 mist(vec3 ray,vec2 p){
 vec3 lamp=vec3(0.,0.,5.05)-eye;
 vec2 beacon=vec2(dot(lamp,rightward),dot(lamp,down))/.88/max(1.,dot(lamp,forward));
 vec2 q=p-beacon;
 float phi=t*.96+.83;
 vec2 v=vec2(cos(phi),sin(phi));
 float fog=0.;
 float depth=length(lamp);
 for(int j=0;j<13;j++){
    float h=depth-7.+1.11*float(j);
    vec3 a=h*ray-lamp;
    float r=length(a);
    float axis=dot(a.xy,v);
    float spread=.19+.18*abs(axis);
    float off=(abs(a.x*v.y-a.y*v.x)+2.05*abs(a.z))/spread;
    float lit=axis>.0?1.:.36;
    fog+=lit*exp(-2.7*off-.147*r);
 }
 float core=exp(-52.*length(q));
 float halo=exp(-16.*length(q))*(.7+.25*drive);
 float horizontal=.57*exp(-6.*abs(q.x)-292.*abs(q.y));
 float rayStar=exp(-73.*abs(q.x)-25.*abs(q.y));
 float night=exp(-7.*length(q));
 return cyan*(.32*fog+.58*halo+.31*night)+silver*(.37*core+.61*horizontal+.16*rayStar);
}
float stage(vec2 p,vec4 obj,out vec3 light,out vec2 bend){
 // The amount curve is constant through the entire edit. Each reveal is directed
 // by a physical feature shared by the two drawings.
 float f=amount;
 float a=4.*f*(1.-f);
 light=vec3(0.);bend=vec2(0.);
 float d=0.,soft=.21;
 float x=uv.x,y=uv.y;
 int side=into;
 if(flight==0){ // faceting, then track the mast to the title
    float edge=side==1?1.-y+.11*(x-.5):1.-x+.13*y;
    d=1.62*f-.31-edge;
    light+=cyan*.22*line(d,.015)*(.22+.78*obj.a);
    bend=vec2(side==1?.0:-.027,.012)*a;
    soft=.29;
 }else if(flight==1){ // lattice dissolves into the first set of points
    float mass=hash(floor(uv*vec2(180.,105.)));
    float k=side==1?.23+.54*x+.136*y:.32+.39*x+.22*(1.-y);
    d=1.6*f-.30-k+(mass-.5)*.37;
    soft=.25;
    vec2 grid=fract(uv*vec2(180.,105.));
    light+=line(d,.14)*cyan*.51*line(length(grid-.5),.35);
    bend=vec2(.016,-.023)*a;
 }else if(flight==2){ // parallax between the two orbiting meridians
    float chord=x+.21*(y-.5)-.036*sin(y*6.28);
    d=1.67*f-.33-(side==1?chord:1.-chord);
    bend=vec2(-.095,.014)*a;
    light+=lapis*.27*line(d,.076);
 }else if(flight==3){
    if(side==1){
       float bit=hash(vec2(floor(y*87.),23.));
       d=1.65*f-.31-(.73*y+.27*bit);
       bend=vec2((bit-.5)*.09*a,0.);
       light+=lapis*line(d,.04)*.46;
    }else{
       float wave=.057*sin(11.*x+t*2.4)+.027*sin(27.*x-1.47*t);
       d=1.7*f-.35-y-wave;
       bend=vec2(.015*cos(8.*y+2.*t),.063*sin(21.*d+6.*wave))*a;
       light+=cyan*(.39*line(d,.009)+.12*line(d-.029,.017));
    }
 }else if(flight==4){ // rows of memory become the exploded axles
    float cell=hash(floor(uv*vec2(120.,48.)));
    float row=hash(vec2(floor(uv.y*48.),4.));
    d=1.54*f-.26-(side==1?.5*(1.-x)+.3*row+.2*cell:.72*y+.28*row);
    bend=vec2((row-.5)*.09,-.029)*a;
    light+=cyan*line(d,.09)*.38*line(fract(y*96.)-.5,.19);
 }else if(flight==5){
    float lane=side==1?.2+.75*(1.-y)+.11*(x-.5):x+.08*(y-.5);
    d=1.67*f-.34-lane;
    bend=vec2(side==1?.0:.087,side==1?-.052:.014)*a;
    light+=cyan*.48*line(d,.017)*(.8+.2*cos(187.*x));
 }else{
    // The pearl escapes towards the upper right; the final stars travel with her.
    float stop=.72*x+.28*(1.-y);
    d=1.8*f-.4-(side==1?1.-stop:stop);
    bend=vec2(-.045,.017)*a;
    soft=.36;
    light+=mix(cyan,silver,.73)*line(d,.108)*.22;
 }
 light*=a;
 return mix(f,smoothstep(-soft,soft,d),smoothstep(.0,.21,f)*(1.-smoothstep(.79,1.,f)));
}
void main(){
 vec2 p=(uv-.5)*ar-shift;
 vec3 ray=normalize(forward+.88*(rightward*p.x+down*p.y));
 vec3 col=heavens(ray,p);
 vec4 obj=textureLod(body,uv,0.);
 col=col*(1.-obj.a)+obj.rgb;
 col+=.131*textureLod(body,uv,3.1).rgb+.168*textureLod(body,uv,5.8).rgb;
 if(flight!=3)col+=mist(ray,p)*(.97-.41*obj.a);
 float grain=hash(gl_FragCoord.xy+floor(t*11.))-.5;
 col*=1.-.19*dot(uv-.5,uv-.5);
 col+=.026*grain;
 vec2 bend;vec3 gleam;
 float k=stage(p,obj,gleam,bend);
 vec2 pos=uv+bend*.65;
 vec3 page=texture(picture,pos).rgb*.60+texture(picture,pos+bend*.019).rgb*.20+texture(picture,pos-bend*.019).rgb*.20;
 pixel=vec4(mix(page,col,k)+gleam,1.)*exposure;
}
