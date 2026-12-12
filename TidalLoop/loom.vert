#version 330
// Two surface parameters are sampled as line families or woven into a field of dots.
uniform int mode,rows,cols,cloud,ink;
uniform float t,u,q,beat,level,energy,kick,scale,twist,phase,opacity,px,mixIn,scatter;
uniform vec2 center;
uniform sampler2D tex;
uniform int plate;
out vec3 strength;
const float T=6.28318530718;
const float PI=T/2.;
mat2 rot(float a){float c=cos(a),s=sin(a);return mat2(c,s,-s,c);}
float h(float n){return fract(sin(n)*45183.338);}
vec3 loop(float a,float f,float k){
 float r=.61+.27*cos(k*a+f);
 return vec3(r*cos(2.*a+f*.3),r*sin(2.*a+f*.3),.41*sin(k*a+f));
}
void main(){
 int idx=gl_VertexID;
 int i=idx%cols,j=idx/cols;
 float x=float(i)/float(cols-1),y=float(j)/float(rows-1);
 float a=x*T,b=y*T,r=y*2.-1.,v=x*2.-1.;
 float rnd=h(float(idx)+78.),rnd2=h(float(idx)*.187641+6.);
 float f=phase;
 float intensity=1.,mask=1.;
 float depth=.2;
 vec3 p=vec3(0.);
 float c=0.;
 if(mode==0){  // Line -> real Fourier spectrum
    float e=mix(.015,1.,mixIn);
    float s=sin(3.*a-t*4.+r*1.9)*.32+cos(a*6.+1.4*t+r*1.5)*.105+sin(11.*a-f+r)*level*.154;
    s+=.075*sin(18.*a+t*3.2)*energy;
    p=vec3(v*1.94,(s*e*(.9+.29*r)+r*.38*e)*pow(sin(PI*clamp(x,.001,.999)),.62),r*.76);
    p.yz=rot(twist)*p.yz;intensity=.57+.34*cos(b+f);
 }else if(mode==1){ // cycloids: signal expands into a polypetalous dial
    float az=a+f*.14+.2*r;
    float rho=.63+.16*r+.14*cos(9.*az+f+1.25*b)+.07*sin(17.*az-f+.36*b);
    rho*=1.+.05*level;
    p=vec3(rho*cos(az),rho*sin(az),sin(az*7.+b+f)*.38);
    p.yz=rot(twist)*p.yz;
 }else if(mode==2){ // sphere and its stereographic projection
    float z=clamp(r,-.999,.999);float theta=a+f*.32;
    p=vec3(sqrt(1.-z*z)*cos(theta),sqrt(1.-z*z)*sin(theta),z);
    p.xz=rot(.56+f*.26)*p.xz;
    p*=.81+.09*cos(5.*a+f)*sin(b*7.)+.035*level;
    vec3 pla=vec3(v*1.19,r*.87,0.);
    p=mix(pla,p,mixIn);
    p.xy=rot(twist)*p.xy;
 }else if(mode==3){ // curve bundle on a torus knot
    p=loop(a,r*.62+f,3.);
    p+=.052*vec3(cos(b)*sin(a*17.+f),sin(b),cos(a*13.+b));
    p.xz=rot(.34*f)*p.xz;p.yz=rot(twist)*p.yz;
 }else if(mode==4){ // Möbius strip
    float an=.5*a+f*.55;
    float rad=.73+.33*r*cos(an);
    p=vec3(rad*cos(a),rad*sin(a),.42*r*sin(an));
    p.yz=rot(1.12+twist)*p.yz;p.xy=rot(.39*sin(.26*f))*p.xy;
 }else if(mode==5){ // AC, DC
    float s=sin(2.5*a-f*1.5+.6*r);
    float w=mix(s,tanh(15.*s),mixIn);
    p=vec3(v*1.76,.47*w+r*.16,.5*cos(2.5*a-f*1.5+.6*r));
    p.yz=rot(twist)*p.yz;
 }else if(mode==6){ // phase portrait
    float m=1.+round(mixIn*4.);
    p=vec3(sin(3.*a+f*.37+r*.29),.68*sin((2.+m)*a+r*.36),.42*sin(a*7.+r*.5+f));
    p.xz=rot(twist)*p.xz;
 }else if(mode==7){ // crossed waves and a field of standing modes
    vec2 w=vec2(v,r)*1.24;
    float j1=length(w+vec2(.49,0.)),j2=length(w-vec2(.49,0.));
    float g=.14*cos(j1*14.-f)+.14*cos(j2*14.-f*.97);
    p=vec3(w*.93,g*(1.+kick));
    p.xy=rot(f*.08)*p.xy;p.yz=rot(.86+.32*twist)*p.yz;
 }else if(mode==8){ // logarithmic shells
    float az=8.*a+r*.71+f*.48;
    float s=exp((x-1.)*3.7);
    p=vec3(s*cos(az),s*sin(az),(1.-x)*1.5-.5);
    p.xy+=.135*s*vec2(cos(b),sin(b));
    p.yz=rot(twist)*p.yz;intensity=.29+.85*x;
 }else if(mode==9){ // braiding
    float theta=a*2.5+r*1.2+f;
    float w=.37+.14*sin(4.*a+f+r*3.);
    p=vec3(v*1.83,w*cos(theta),w*sin(theta));
    p.xy=rot(twist)*p.xy;
 }else if(mode==10){ // analytic ECG / finger print
    float ad=a+f*.13;float rad=.09+.88*y;
    float w=rad*(.94-.18*sin(3.*ad+.23*r)+.065*cos(12.*ad-f+3.*b))+.029*cos(a*13.+f*1.1+8.*b)*level;
    p=vec3(.86*w*cos(ad),w*sin(ad),sin(ad*3.+b)*.15);
    p.xy=rot(twist)*p.xy;
 }else if(mode==11){ // propagation across a spectral lattice
    float l=length(vec2(v,r));
    float g=.41*sin(l*13.2-f*2.2)*exp(-l*1.76);
    p=vec3(v*1.66,r*1.55,g+.18*sin(a*2.5+f+b)+.13*cos(1.8*b-f));
    p.yz=rot(1.02+twist*.22)*p.yz;p.xy=rot(.12*sin(f*.3))*p.xy;
 }else if(mode==12){ // memoria: ribbon bridge with an actual central seam
    float c=1.08*sin(v*2.5+f*.35);
    p=vec3(.21*r+.38*c,v*2.8,.23*cos(v*4.+f*.35)+.17*sin(21.*v+f)*(.26+r*r));
    p.xy=rot(twist)*p.xy;p.yz=rot(1.04)*p.yz;
    if(x>mixIn)mask=0.;
    intensity=.69+.29*cos(b*5.);
 }else if(mode==13){ // Abelian heart traced by successive harmonics
    vec2 w=vec2(sin(a)*sin(a)*sin(a),-(13.*cos(a)-5.*cos(2.*a)-2.*cos(3.*a)-cos(4.*a))/16.);
    w.y-=.125;
    float s=.74+.25*cos(b+f*.6)+.038*kick;
    p=vec3(mix(vec2(cos(a),sin(a)),w,mixIn)*s,.53*sin(b+f*.6));
    p.xz=rot(twist)*p.xz;p.xy=rot(-.088)*p.xy;
 }else if(mode==14){ // vortex into the white interval
    float th=b+t*.034+sin(x*5.+f*.4)*.82;
    float R=.16+2.74*x*x;
    p=vec3(R*cos(th)+.12*sin(f*.7+x*3.),R*sin(th),0.);
    intensity=.39+.55*pow(.5+.5*sin(25.*x-f*2.),4.);
 }else if(mode==15){ // the complex plane is conformally folded
    vec2 z=vec2(v*1.29,r);
    float g=dot(z,z)+.12;
    vec2 m=vec2(z.x/g,-z.y/g)*.55;
    vec2 v2=mix(z,m+z*.4,smoothstep(0.,1.,mixIn));
    p=vec3(v2,.22*sin(a*2.+b*2.+f));p.xz=rot(twist)*p.xz;
 }else if(mode==16){ // sampled Blender assembly, projected onto the page
    vec4 val=texelFetch(tex,ivec2(idx%512,idx/512),0);
    p=val.xyz; mask=val.w;
    p.xy=rot(f*.27)*p.xy;
    p.yz=rot(twist)*p.yz;
    intensity=.45+.8*rnd;
 }else if(mode==17){ // contours harvested from our own programmatic SVG paths
    vec4 val=texelFetch(tex,ivec2(idx%512,idx/512),0);
    p=val.xyz;mask=val.w;
    if(plate==1){
       float t0=clamp(1.65*mixIn-.32*(1.-p.y),0.,1.);
       float a0=rnd*.83+rnd2*.17;
       vec3 dest=vec3(2.84*a0,.23+.26*sin(a0*8.+f*.92)+.083*sin(a0*57.+f)+.22*(h(float(idx)*.53)-.5),rnd2*.15);
       p=mix(p,dest,smoothstep(0.,1.,t0));
       p.y-=sin(3.1415926*t0)*(.2+.68*rnd);
       mask*=1.-.64*t0;
    }
    p.z+=.046*sin(f+p.x*8.);
    p.xz=rot(twist)*p.xz;
    intensity=.48+rnd*.63;
 }else if(mode==18){ // numerical ODE integration; adjacent streamlines
    vec4 val=texelFetch(tex,ivec2(i%512,i/512),0);
    p=val.xyz+vec3(r*.009,.012*sin(f+x*17.+b),r*.009);
    p.xz=rot(twist)*p.xz;
    p.xy=rot(.28*sin(.3*f))*p.xy;
    intensity=(.09+.92*pow(.5+.5*cos(a-f),8.))*.38;
 }else if(mode==19){ // lost signal
    p=vec3(v*1.64,.06*r+sin(a*3.+f+.22*r)*.45*exp(-3.*abs(v)),.19*cos(a+f));
    p.y*=1.-mixIn;p.x+=sign(p.x)*.49*mixIn;
    intensity=.34;
 }else if(mode==20){ // Archimedean spirograph
    float fn=mixIn;
    float az=a+f*.38+r*.05;
    p=vec3(.71*cos(az)+.305*cos(az*fn+r*.57+f),.71*sin(az)+.305*sin(az*fn+r*.57+f),.18*r);
    p.xy=rot(twist)*p.xy;
 }else if(mode==22){ // Tracks of the space-time grid before the connection fails.
    float u0=mixIn;
    float zMax=.018+.94*u0;
    float theta=(twist<0.?b:a)+.097*f;
    float rad=twist<0.?mix(.025,2.8,x*x):.025+2.81*pow(y,1.63);
    theta+=1.63*u0*exp(-1.34*rad);
    float on=clamp(1.-.43*rad,0.,1.);
    float flex=sin(31.*rad-8.*f)*on;
    float sag=-zMax/sqrt(rad*rad+.09);
    vec3 m=vec3(rad*cos(theta),rad*sin(theta),.45*sag+.027*flex);
    m.yz=rot(abs(twist))*m.yz;
    m.xy=rot(-.093-.15*u0)*m.xy;
    p=m;
    float cur=pow(.5+.5*cos(5.1*theta-7.*rad+3.*t),12.);
    intensity=on*(.27+.33*cur+.19*cos(21.*rad+6.*f)+.066*flex);
    if(cloud==1)intensity=on*(.78+.56*cur);
 }else if(mode==23){ // Confocal circles through two hands. All curves share both poles.
    float d=.55*r;
    float aa=atan(d);
    float swept=(PI-2.*aa)*x+aa;
    float R=sqrt(1.+d*d);
    p=vec3(R*cos(swept),R*sin(swept)-d,0.);
    p.y*=twist;
    p.yz=rot(.41+.56*sin(f*.96)+.35*r)*p.yz;
    p.xy=rot(-.13+.1*sin(f))*p.xy;
    float fire=pow(.5+.5*cos(19.*x+3.7*f-5.*r),19.);
    intensity=.13+.6*fire+.39*pow(abs(v),2.);
    if(cloud==1)intensity=.16+.97*fire;
 }else{ // A square plate with three pairs of degenerate standing modes.
    vec2 cell=vec2(x,y)+.0031*(vec2(rnd,rnd2)-.5);
    vec2 u=cell*PI;
    float d1=sin(2.*u.x)*sin(3.*u.y)-sin(3.*u.x)*sin(2.*u.y);
    float d2=sin(3.*u.x)*sin(5.*u.y)-sin(5.*u.x)*sin(3.*u.y);
    float d3=sin(4.*u.x)*sin(7.*u.y)-sin(7.*u.x)*sin(4.*u.y);
    float d=mix(mix(d1,d2,min(mixIn,1.)),d3,max(0.,mixIn-1.));
    float node=1.-smoothstep(.0,ink==0?.265:.149,abs(d));
    float z=.132*d*cos(f*17.6)+(.012+.049*kick)*sin(float(idx)+f*8.);
    p=vec3(cell*2.-1.,z);
    p.xy=rot(.65+.22*f)*p.xy;
    p.yz=rot(twist)*p.yz;
    intensity=(ink==0?.134:0.)+node*(ink==0?.45:.92);
    if(ink==2)intensity*=.2+.8*pow(.5+.5*cos(3.*a-2.*b-t*4.7),3.);
 }
 if(scatter!=0.){
     vec3 noise=vec3(rnd-.5,rnd2-.5,h(float(idx)*.925)-.5);
     float g=clamp(1.6*scatter-.35*p.y-.22,0.,1.);
     p+=noise*g*(.2+2.*g);
     p.xy=rot(g*(1.+rnd2)*.42)*p.xy;
     mask*=1.-.81*g;
 }
 float z=clamp(1./(1.-.245*p.z),.5,2.8);
 vec2 at=center+p.xy*scale*z;
 gl_Position=vec4(at/vec2(960.,540.)-1.,0.,1.);
 gl_PointSize=clamp(px*mix(.57,1.46,rnd)*z,.75,7.);
 if(cloud==1)intensity*=.36+rnd*.88;
 if(cloud==2)intensity*=.41;
 float value=clamp(intensity*mask*opacity*(.81+.26*z),.0,1.);
 strength=(ink==0?vec3(1,0,0):(ink==1?vec3(0,1,0):vec3(0,0,1)))*value;
}
