#version 330
uniform vec3 layout0,spin;
uniform vec4 clock;
uniform float t,hit,beat,voice,stroke,px;
uniform int total,cloud,kind,layer;
uniform ivec2 dims;
out vec3 P,W;
out vec2 uv;
out float intensity,aux;
flat out float instance;
const float PI=3.14159265358979,T=6.28318530717959;
float H(float n){return fract(sin(19.368*n+.357)*38575.11);}
mat2 R(float a){float c=cos(a),s=sin(a);return mat2(c,s,-s,c);}
vec3 sphere(float a,float b){return vec3(cos(a)*cos(b),sin(a)*cos(b),sin(b));}
vec3 cube(float j,vec2 v,float delta){
  vec3 point=vec3(v,mod(j,2.)*2.-1.);
  if(j>=4.)point=point.zxy;else if(j>=2.)point=point.yzx;
  vec3 folded=point*.78;
  vec3 plane0=vec3(v*.96,0.);
  return mix(plane0,folded,delta);
}
vec3 strip(float a,float v){
  float r=.882+v*cos(.5*a);
  return vec3(r*cos(a),r*sin(a),v*sin(.5*a));
}
vec3 lissa(float a,float n){
 return vec3(.93*sin(3.*a),.74*sin(2.*a+.8+n),.51*cos(5.*a));
}
vec3 heart(float a,float b){
 vec3 p=vec3(sin(a)*cos(b),cos(a)*cos(b),sin(b));
 float k=pow(max(0.,p.x*p.x+.05*p.z*p.z),1./3.)*p.y;
 float lo=.40,hi=1.94;
 for(int j=0;j<14;j++){
    float m=.5*(lo+hi);
    if(m*m-1.<k*pow(m,5./3.))lo=m;else hi=m;
 }
 p*=.5*(lo+hi);
 p.y-=.145;p.z*=.6666667;
 return p;
}
vec3 field(float u,float v){
 vec2 p=vec2(u,v)*PI;
 float a=sin(2.*p.x)*sin(3.*p.y)-sin(3.*p.x)*sin(2.*p.y);
 float b=sin(3.*p.x)*sin(5.*p.y)-sin(5.*p.x)*sin(3.*p.y);
 float c=sin(4.*p.x)*sin(7.*p.y)-sin(7.*p.x)*sin(4.*p.y);
 float amp=mix(mix(a,b,min(clock.x,1.)),c,max(0.,clock.x-1.));
 aux=amp;
 return vec3(2.*u-1.,1.-2.*v,.132*amp*cos(clock.z*17.6));
}
void main(){
 int id=gl_VertexID;
 float q=clock.z,f=clock.y,x=clock.x,r=clock.w;
 float i=float(id),k=float(gl_InstanceID),seed=H(i),w=H(1.71*i+5.731);
 float u=cloud==1?i/float(total):float(id%(dims.x+1))/float(dims.x);
 float v=cloud==1?w:float(id/(dims.x+1))/float(dims.y);
 intensity=1.;aux=0.;instance=k;
 vec3 p=vec3(0.);
 float a=u*T,b=v*T;
 vec2 base=vec2(u,v)*2.-1.;
 if(kind==1){
    if(cloud==1){
       k=mod(i,6.);base=vec2(seed,w)*2.-1.;
    }
    p=cube(k,base,x);
    if(cloud==1)p+=normalize(p)*(.01+.12*seed);
    p.z+=.138*sin(4.2*p.x+2.8*p.y+t*2.6)*(1.-f);
 }else if(kind==2){
    // Equal-area golden-angle sampling of a sphere from a planar point set.
    if(cloud==1){
       float z=1.-2.*(i+.5)/float(total);
       a=2.39996323*i;
       p=vec3(sqrt(max(0.,1.-z*z))*vec2(cos(a),sin(a)),z);
       float reveal=smoothstep(u*.87-.08,u*.87+.03,x);
       float rz=length(p.xy);
       p=mix(vec3((1.84+.24*w)*cos(a),sin(a)*(1.78+.3*seed),-.1),p*1.024,reveal);
       intensity=reveal*(.3+.7*seed);
       aux=rz;
    }else if(layer==0){
       p=sphere(a,PI*(v-.5))*.986;
       p.z*=.084+.916*x;
    }else{
       float rad=1.09+.086*k+.0065*cos(b);
       p=vec3(rad*cos(a),rad*sin(a),.0065*sin(b));
       if(k==1.)p.yz=R(.87+.2*sin(q))*p.yz;
       if(k==2.)p.xz=R(1.42)*p.xz;
    }
 }else if(kind==3){
    if(layer==0)p=strip(a,.344*base.y);
    else if(layer==1)p=strip(a,(.348+.008*cos(b))*(k*2.-1.))+vec3(0.,0.,.009*sin(b));
    else {p=strip(a+.81*t,.293*(mod(i,2.)*2.-1.))+vec3(0.,0.,.029*seed);intensity=.25+.73*w;}
 }else if(kind==4){
    float turn=3.5*a+1.31*t;
    float z=(u-.48)*4.65;
    float rad=.13+(.42+1.02*v)*exp(.112*z);
    if(cloud==1){rad*=.28+1.26*seed;k=mod(i,2.);turn+=.13*sin(t*2.8+k)+.053*w;}
    float phase=turn+PI*k;
    p=vec3(rad*cos(phase),rad*sin(phase),z+.23*sin(phase*2.+2.31*t+.6*v));
    intensity=.38+.63*u;
    if(cloud==1)intensity*=.42+.58*w;
 }else if(kind==5){
    float shift=(k-1.)*(1.-x)*.91;
    if(cloud==1){shift=0.;a=t*2.25-u*1.15;}
    vec3 center=lissa(a,shift);
    vec3 axis=normalize(lissa(a+.002,shift)-center);
    vec3 A=normalize(cross(axis,vec3(0.,0.,1.)));
    vec3 B=normalize(cross(axis,A));
    float rad=cloud==1?.12*seed:.064+.019*hit;
    p=center+rad*(A*cos(b)+B*sin(b));
    if(cloud==1)intensity=1.-u;
 }else if(kind==6){
    float radius=.124+.027*stroke+1.365*pow(v,1.34);
    float phi=a+.23*log(radius);
    p=vec3(radius*cos(phi),radius*sin(phi),.28/radius-.51);
    if(cloud==1){p.z+=.065+.022*sin(64.*phi+t);intensity=.22+.72*seed;}
    float crack=H(floor(u*37.)+46.8*floor(v*31.));
    float scatter=smoothstep(.0,.95,x*1.3-crack*.38);
    p.xy+=scatter*scatter*vec2(sin(43.*phi+7.*crack+q),cos(36.*radius+9.8*crack))*1.45;
    p.z+=scatter*scatter*1.7*sin(61.*u-2.43*q);
    intensity*=1.-.85*scatter;
 }else if(kind==7){
    float lat=PI*(v-.5);
    if(layer==0)p=heart(a,lat);
    else if(layer==1)p=heart(a,0.)*(1.013+.009*cos(b))+vec3(.0,.0,.014*sin(b));
    else{
       p=heart(a+.25*t,lat)*(.39+.73*seed);
       intensity=.13+.62*w;
    }
    aux=p.z;

    if(x==2.)p.z*=.038+.96*(1.-f);
 }else if(kind==8){
    if(layer==0){
       p=sphere(a,PI*(v-.5))*.721;
       p.yz=R(PI*.5)*p.yz;
       p.xz=R(t*.61)*p.xz;
    }else if(layer==1){
       float rad=.83+k*.076+.013*cos(b);
       p=vec3(rad*cos(a),rad*sin(a),.012*sin(b));p.yz=R(.29*k+.084*q)*p.yz;
       p.xy=R((k-1.)*.42+t*.52)*p.xy;
    }else if(layer==2){
       float u0=T*x+k*PI;
       p=sphere(a,PI*(v-.5))*mix(.167,.112,k)+vec3(sin(u0)*1.046,cos(u0)*1.046,.24*sin(u0));
    }else{
       float u0=a+q*.89;
       float D=1.03+.32*seed;
       p=vec3(sin(u0)*D,cos(u0)*D,.325*(w-.5));intensity=seed*.69;
    }
 }else if(kind==9){
    p=field(u,v);
 }else if(kind==10){
    if(layer==0){
       p=cube(k,base,1.);
    }else if(layer==1){
       float which=mod(k,4.);
       p=vec3(.78*base.x,.78*(mod(which,2.)*2.-1.)+.012*cos(b),.78*(floor(which/2.)*2.-1.)+.012*sin(b));
       if(k>=8.)p=p.zxy;else if(k>=4.)p=p.yzx;
    }else if(layer==2){
       vec3 z=vec3(mod(k,2.),mod(floor(k/2.),2.),floor(k/4.));
       p=sphere(a,PI*(v-.5))*.064+(z*2.-1.)*.78;
    }else{
       p=sphere(a,asin(2.*w-1.))*(1.3+.116*seed);intensity=.37*seed;
    }
 }else if(kind==11){
    if(layer==0)p=sphere(a,PI*(v-.5))*.89;
    else if(layer==1){
       p=vec3(1.11*cos(a),1.11*sin(a),.015*sin(b));p.xz=R(PI*k/17.+.29*q)*p.xz;
       p.xz*=1.+.019*cos(b);
    }else{
       p=sphere(a+t,asin(2.*w-1.))*(.93+seed*.23);intensity=.42*seed;
    }
 }
 P=p;uv=vec2(u,v);
 if(kind==9)p.xy=R(spin.z)*p.xy;
 p.xz=R(spin.x)*p.xz;p.yz=R(spin.y)*p.yz;
 if(kind!=9)p.xy=R(spin.z)*p.xy;
 W=p;
 float D=1.-(kind==9?.245:.195)*p.z;
 vec2 ndc=(layout0.xy*D+vec2(p.x,-p.y)*layout0.z)/vec2(960.,540.)-D;
 gl_Position=vec4(ndc,-p.z*.241,D);
 gl_PointSize=clamp(px*(1.28+2.28*seed)/D,.8,6.5);
 if(kind==2&&cloud==1)gl_PointSize=clamp(px*(3.+3.3*seed)/D,1.,11.);
}
