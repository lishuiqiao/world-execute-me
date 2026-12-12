#version 330
uniform vec3 eye,front,rightV,downV,frame;
uniform vec3 joint,side,outward;
uniform float grade,quay;
uniform float strand,t,particle,release,hit,accent;
uniform int kind,mirror;
uniform ivec2 dims;
out vec3 pos,nrm;
out vec2 uv;
out float level,depth,dist;
flat out float sect;
const float PI=3.14159265359;
float H(float k){return fract(sin(k*17.123+11.75)*39111.57);}
vec3 lane(float s,float r,float h){
 float x=2.65*sin(.152*s-1.37)+.67*sin(.39*s+.76);
 float slope=.4028*cos(.152*s-1.37)+.2613*cos(.39*s+.76);
 float y=.31*sin(.24*s)+.65*sin(.112*s-.76);
 float a=r*inversesqrt(1.+slope*slope);
 return vec3(x+a,y+h,-s+a*slope);
}
void main(){
 int id=gl_VertexID;
 float u=float(id%(dims.x+1))/float(dims.x),v=float(id/(dims.x+1))/float(dims.y);
 float k=float(gl_InstanceID),par=mod(k,2.)*2.-1.;
 float j=k,s=6.*(k+u),lateral=0.,h=0.,az=6.2831853*v;
 vec2 N=vec2(cos(az),sin(az));
 level=1.;nrm=vec3(0.,1.,0.);
 if(kind>=12){
    // This approach begins inside the Blender island and lands on span 1.
    // All coordinates here are distances along the horizontal outgoing axis.
    j=0.; s=quay*(u-1.);
    float f=kind==15?1.-(.2+floor(k*.5)*1.22)/quay:u;
    float lip=1.56+.36*(1.-smoothstep(0.,.55,f))+.2*sin(PI*f)*sin(PI*f);
    if(kind==12){
        lateral=(v*2.-1.)*lip;
    }else if(kind==13){
        level=floor(k*.5);
        float r=level==0.?.046:.025;
        lateral=par*(lip+(level==3.?.09:.03+level*.143))+r*N.x;
        h=(level==0.?0.:level==1.?.75-.35*sin(PI*f):level==2.?-1.39+.74*sin(PI*f):-.46)+r*N.y;
        nrm=vec3(N.x,N.y,0.);
    }else if(kind==14){
        lateral=par*(lip+.09);h=mix(-.025,-.46,v);
    }else if(kind==15){
        s=quay*(f-1.)+.048*N.y;
        lateral=par*(lip+.173)+.048*N.x;
        h=mix(-3.64,.79-.35*sin(PI*f),u);
        nrm=vec3(N.x,0.,N.y);
    }else{
        float a=2.*PI*u;
        float r=1.24+.126*k+.021*N.x;
        s=-1.98+r*sin(a); lateral=r*cos(a);
        h=.056+.021*N.y;level=k;
    }
 }else if(kind==1){
    // Twelve linked plates of blue glass.
    s=6.*(k+mix(k==0.?0.:.002,.998,u));lateral=3.12*(v-.5);
    h=.029*sin(s*3.+t*2.)*(1.-(v*2.-1.)*(v*2.-1.))*smoothstep(0.,.92,s);
 }else if(kind==2){
    // The outer ribs split into three threads of different lengths.
    j=floor(k/3.);
    float strip=mod(k,3.);
    float q=smoothstep(.07,.945,strand-j);
    float theta=mix(.0,PI,u);
    float curve=sin(theta);
    float w=1.99+.31*strip+.22*cos(1.3*j);
    float amp=3.92+1.05*cos(2.12*j)+.69*strip;
    float thick=max(strip==0.?.067:.024,length(eye-lane(s,0.,.0))*(strip==0.?.00184:.00076))*(.76+.46*curve);
    float lean=.79*sin(j*1.977+strip*.47);
    s=6.*j+4.+lean*curve+(strip-1.)*.28+thick*N.y;
    lateral=cos(theta)*(w+thick*N.x);
    h=-.09+.45*strip+q*(pow(max(0.,curve),.72)*(amp+thick*N.x));
    nrm=vec3(cos(theta)*N.x,curve*N.x,-N.y);level=strip;
 }else if(kind==3){
    j=floor(k/6.);
    float n=mod(floor(k/2.),3.);
    float r=n==0.?.046:.025;
    float curve=sin(PI*u);
    s=6.*(j+u);
    h=(n==0.?0.:n==1.?.75-.48*curve:-1.39+.99*curve)+N.y*r;
    lateral=(1.59+n*.143)*par+N.x*r;
    nrm=vec3(N.x,N.y,0.);level=n;
 }else if(kind==4){
    s=6.*(k+u);
    lateral=.0;h=-.22-4.9*v;
 }else if(kind==5||kind==8){
    j=floor(k*.5);s=6.*(j+u);
    lateral=par*(kind==5?1.65:1.894);
    h=kind==5?mix(-.025,-.46,v):mix(.23,.66,v)+.21*cos(2.*PI*u);
 }else if(kind==6){
    float theta=u*6.283185;
    float x=cos(theta),y=sin(theta);
    h=-1.69+(1.65+N.x*.034)*y;
    lateral=(1.75+N.x*.034)*x;
    s=k*6.+4.+.034*N.y;
    nrm=vec3(x*N.x,y*N.x,-N.y);
 }else if(kind==7){
    j=11.;float theta=6.283185*u;
    float radius=3.4+.52*k+.06*N.x;
    s=72.+k*.43+N.y*.067;
    lateral=radius*cos(theta);h=2.14+radius*sin(theta);
    nrm=vec3(N.x*cos(theta),N.x*sin(theta),-N.y);level=k;
 }else if(kind==10){
    // Suspension members connect the crowns and parapets of consecutive intervals.
    j=floor(k/4.);
    float band=mod(floor(.5*k),2.);
    float C=sin(u*PI);
    s=6.*(j+u);
    float r=max(.014,.00077*length(eye-lane(s,0.,.0)));
    lateral=par*(2.57+.104*band)+r*N.x;
    h=1.27*band+(1.-C)*(.92+.27*band)-.19+N.y*r;
    nrm=vec3(N.x,N.y,0.);
 }else if(kind==11){
    j=floor(k/8.);
    float c=mod(floor(k*.5),4.);
    s=6.*j+c*.11+.04;
    float r=.011+c*.003;
    lateral=par*(2.31+.157*c)+r*N.x;
    h=mix(-4.1,2.38,u)+.21*cos(j*.78)+N.y*r;
    nrm=vec3(N.x,0.,N.y);
 }else{
    float r=float(id);
    float a=H(r),b=H(r+9.8),c=H(r+19.4);
    s=72.*a;
    if(id<7400){
        h=mix(-3.52,6.,fract(.24*b+.09*t+.76*c));
        lateral=(b>.5?1.:-1.)*(1.9+8.*H(r+7.4))+sin(t*.29+21.*c);
        j=floor(s/6.);
    }else{
        s=mod(a*72.+t*(.36+4.16*b),72.);
        j=floor(s/6.);
        float az=6.2831853*c+t*(b-.5);
        h=.06+abs(sin(az))*(.12+.53*b);
        lateral=cos(az)*1.495;
    }
    level=.2+.8*pow(c,3.);
    uv=vec2(a,c);
 }
 float ramp=1.+s/quay;
 pos=kind>=12 ? joint+s*outward+lateral*side+vec3(0.,grade*s*ramp*ramp+h,0.) : lane(s,lateral,h);
 float w=kind>=12?1.:smoothstep(-.09,.31,strand-j);
 if(kind<12&&j==0.)w=mix(1.,w,smoothstep(0.,1.2,s));
 pos.y-=3.91*pow(1.-w,2.);
 if(mirror==1)pos.y=-7.6-pos.y;
 vec3 q=pos-eye;
 depth=dot(front,q);dist=s;
 if(kind!=9)uv=vec2(u,v);
 sect=j;
 if(kind==9)gl_PointSize=clamp((11.+42.*level)/max(.1,depth),1.,7.);
 vec2 ab=vec2(dot(q,rightV),dot(q,downV))*frame.z;
 if(mirror==1){
    ab.x+=depth*(sin(102.*pos.y+2.*t)+.4*cos(51.*pos.x+3.31*t)+.4*sin(pos.z*162.31+5.67*t))*4.1;
    ab.y+=depth*1.7*sin(67.*pos.y+2.17*t);
 }
 gl_Position=vec4((ab+frame.xy*depth)/vec2(960.,540.)-depth,depth*1.0012-.264,depth);
 if(w<.005)gl_Position=vec4(8.,8.,8.,1.);
}
