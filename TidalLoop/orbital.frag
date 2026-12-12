#version 330
in vec3 world,normal,bary;
flat in int mat;
flat in int item;
uniform vec3 eye;
uniform float t,drive,back,ph;
uniform int particles,trip;
#ifdef PIER
uniform int mirror;
uniform float strand;
#endif
flat in float spark;
out vec4 pixel;
const vec3 cyan=vec3(.085,.933,1.);
const vec3 sky=vec3(.186,.481,1.);
const vec3 snow=vec3(.85,.97,1.);
const float PI=3.14159265;
float sat(float x){return clamp(x,0.,1.);}
float line(float x,float w){return 1.-smoothstep(w,w+max(.0001,fwidth(x)),abs(x));}
float hash(vec2 p){vec3 v=fract(p.xyx*vec3(.1031,.11369,.13787));v+=dot(v,v.yzx+19.19);return fract((v.x+v.y)*v.z);}
vec3 brdf(vec3 L,vec3 N,vec3 V,vec3 base,float a,float metal){
 vec3 H=normalize(V+L);
 float nH=max(0.,dot(N,H)),vH=max(0.,dot(V,H));
 float nL=max(0.,dot(N,L)),nV=max(.003,dot(N,V));
 float a2=a*a;
 float den=nH*nH*(a2-1.)+1.;
 float D=a2/(PI*max(.00003,den*den));
 vec3 F0=mix(vec3(.046),base,metal);
 vec3 F=F0+(1.-F0)*pow(1.-min(1.,vH),5.);
 float G=.5/max(.001,nL*sqrt(nV*nV*(1.-a2)+a2)+nV*sqrt(nL*nL*(1.-a2)+a2));
 return nL*((1.-F)*base*(1.-metal)/PI+F*(G*D));
}
float caustic(vec3 a){
 float k=sin(a.y+sin(.74*a.x+1.7*t)+1.38*t)+.86*cos(a.x+.83*cos(a.y-t)-t);
 return exp(-5.*abs(k));
}
void main(){
 if(particles==1){
    float a=spark*(1.-smoothstep(.07,.52,length(gl_PointCoord-.5)));
    pixel=vec4(mix(sky,cyan,spark)*a,a);return;
 }
 vec3 N=normalize(normal),V=normalize(eye-world);
 if(dot(N,V)<0.)N=-N;
 vec3 L=normalize(vec3(sin(t*.59),-1.22,1.68-3.7*back));
 float lit=max(0.,dot(N,L));
 float rim=pow(1.-min(1.,abs(dot(N,V))),2.85);
 float r=length(world.xy),angle=atan(world.y,world.x);
 bool ceramic=mat==4||mat==13;
 bool tint=mat==1||mat==5||mat==8;
 bool frame=mat==3||mat==6;
 bool window=mat==10||mat==11||mat==7;
 float metal=frame?.74:(tint?.48:.17);
 float rough=frame?.186:(ceramic?.33:.27);
 vec3 base=mat==0||mat==9?vec3(.016,.06,.17):
           ceramic?vec3(.58,.84,.97):tint?vec3(.035,.137,.649):
           frame?vec3(.15,.66,.92):vec3(.084,.36,.9);
 if(item==1&&r<1.12&&world.z>.65&&world.z<4.22){
    float row=world.z*9.;
    float joint=line(fract(row+.5)-.5,.019);
    float vertical=line(fract(angle*3.8197+.5*mod(floor(row),2.))-.5,.016);
    float grain=hash(vec2(floor(angle*38.+.5*mod(floor(row),2.)),floor(row)));
    base*=1.-.18*joint-.135*vertical+.084*(grain-.5);
 }
 vec3 reflected=reflect(-V,N);
 float skyLine=.11+.63*exp(-4.81*abs(reflected.z-.17))+.13*max(0.,reflected.z);
 float fres=pow(1.-min(1.,dot(N,V)),4.);
 float gloss=metal*(.38+.67*skyLine)*(.61+.38*fres);
 vec3 col=.144*base+gloss*mix(base*sky,cyan,.15+.2*fres)+cyan*(.177*rim);
 col+=brdf(L,N,V,base,rough,metal)*vec3(2.2,2.48,2.71);
 col+=brdf(normalize(vec3(-.854,.53,1.439)),N,V,base,rough,metal)*vec3(.27,1.01,1.45);
 col+=brdf(normalize(vec3(.64,.16,-1.)),N,V,base,rough,metal)*vec3(.17,.47,1.04);
 vec3 lamp=vec3(0.,0.,5.05)-world;
 float nearLamp=1./(.44+.28*dot(lamp,lamp));
 col+=cyan*(.06+.61*max(.0,dot(normalize(lamp),N)))*nearLamp;
 if(trip==3||world.z<.47){
    float rip=caustic(world*vec3(3.09,3.42,4.57));
    col+=cyan*.176*rip+.041*sky;
 }
 float q=exp(-max(.0,1.-cos(angle+1.91*t))*44.);
 if(window){
    float intensity=.56+.14*cos(2.1*t+4.*world.z)+.29*drive;
    col=mix(cyan*.81,snow,sat(intensity*lit+rim+.18*q));
    if(item==1)col+=.23*vec3(.24,.91,1.);
 }
 // Fine die-engraving. Suppress the coplanar diagonals on ceramic.
 vec3 g=smoothstep(vec3(0.),fwidth(bary)*.74,bary);
 float edge=1.-min(g.x,min(g.y,g.z));
 col+=edge*(item>=3?.192:.046)*mix(cyan,snow,lit);
 float band=.5+.5*sin(32.*world.z+12.*r+3.6*t);
 col+=cyan*q*(.046+.33*band)*(.6+.32*drive);
 if(item>=10){
    float crossing=exp(-.68*abs(float(item)-18.+ph*8.));
    col+=sky*.12+cyan*crossing*.69;
 }
 if(trip==4)col=mix(col,col*.38+edge*cyan*.92,smoothstep(.36,.98,ph));
 float ao=1.-.22*exp(-8.*abs(world.z-.45))*(1.-smoothstep(1.,3.32,r));
 float fog=1.-exp(-.00105*pow(max(.0,distance(eye,world)-7.),2.));
 col*=ao*(.85+.15*smoothstep(-1.6,.7,world.z)+.11*back);
 col=mix(col,vec3(.026,.134,.343),fog*.45);
 col=col*(1.08/(1.+.15*col));
 col.r=min(col.r,col.g);
#ifdef PIER
 // A small ring of charge moves from the lamp down to the guide rails.
 if(world.z < -1.046)discard;
 float wake=exp(-7.7*abs(world.z-5.05+5.32*fract(strand+.25)));
 float lampGlow=exp(-3.8*length(world-vec3(0.,0.,5.05)));
 col*=item==9?.57:(item>=3?.86:1.);
 col+=mix(cyan,snow,.6)*lampGlow*(1.7+drive);
 if(item==1)col+=cyan*wake*.34;
 if(item==6)col+=cyan*pow(max(.0,cos(angle-1.571)),28.)*.77;
 if(item>=3&&item<=5)col+=cyan*.19*rim;
 col=mix(vec3(.016,.079,.24),col,.96);
 if(mirror==1){
    float d=gl_FragCoord.y;
    float bands=.49+.29*sin(d*1.71+6.*t)+.28*cos(4.15*d+t*4.1);
    col=mix(vec3(.013,.061,.164),col.bgr*vec3(.05,.38,.52)+.21*col,.6);
    pixel=vec4(col,.54*max(bands,.01));return;
 }
#endif
 pixel=vec4(col,1.);
}
