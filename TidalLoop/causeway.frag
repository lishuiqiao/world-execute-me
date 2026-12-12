#version 330
in vec3 pos,nrm;
in vec2 uv;
in float level,depth,dist;
flat in float sect;
out vec4 frag;
uniform sampler2D inscription;
uniform vec3 eye;
uniform float t,strand,hit,particle,release,accent,tilt,impact,override;
uniform int kind,mirror;
const vec3 pearl=vec3(.84,.985,1.),ice=vec3(.07,.9,1.),blue=vec3(.088,.317,.98),dark=vec3(.013,.058,.221);
float sat(float a){return clamp(a,0.,1.);}
float gr(float x,float w){
 float k=fwidth(x);return (1.-smoothstep(w,w+max(.001,k),abs(fract(x)-.5)))*(1.-smoothstep(.31,.89,k));
}
float band(float x,float w){return 1.-smoothstep(w,w+max(fwidth(x),.0003),abs(x));}
float letters(float u,float v){
 return texture(inscription,vec2(clamp(u,.0,1.),(sect+clamp(v,.002,.998))/12.)).r;
}
void main(){
 float progress=strand-sect,run=6.*strand-dist;
 if(run<-.015&&kind!=7&&kind!=2)discard;
 float alpha=1.;
 float fadeFar=exp(-.021*max(depth-20.,0.));
 // At a grazing angle the pixel centre can be outside a subpixel triangle
 // even when a covered MSAA sample is inside. Keep bevels on the plate.
 float a=sat(uv.x),b=sat(uv.y);
 float glow=(.86+.58*impact)*exp(-.84*abs(particle-dist));
 float gold=(1.0+.9*impact+.25*override)*exp(-1.59*abs(run));
 float beat=(.61+.94*impact)*exp(-.85*abs(mod(dist-particle+10.,19.)-10.));
 vec3 col=dark;
 vec3 N=normalize(nrm),V=normalize(eye-pos);
 float spec=pow(max(0.,dot(normalize(V+normalize(vec3(-.54,1.,.79))),N)),48.);
 float rim=sat(1.-abs(dot(V,N)));
 if(kind==12){
    float grid=gr(b*18.+.5,.006)+gr(a*51.+.5,.009);
    float joint=gr(7.*a+.5,.015)+band(a-.991,.006);
    float edge=band(abs(b-.5)-.446,.004);
    float trace=band(b-.5,.005)+band(abs(b-.5)-.34,.002);
    float text=letters(a,b);
    col=mix(dark,blue,.24+.18*rim)+ice*(.08*grid+.44*edge+.24*joint+.26*trace+.52*text);
    col+=pearl*(.31*pow(abs(2.*b-1.),21.)+.14*text)+ice*.14*glow;
 }else if(kind==13){
    float cable=level==0.?.64:level==1.?.45:.21;
    col=.63*blue+ice*(cable+.19*gr(56.*a,.061)+.22*rim)+pearl*(.57*spec+.27*glow);
 }else if(kind==14){
    col=dark+blue*(.55+.36*rim)+ice*(.5*letters(a,b)+.45*gr(7.*a+.5,.018));
 }else if(kind==15){
    col=blue*(.24+.4*a)+ice*(.22*rim+.22*gr(8.*a,.06)+.67*smoothstep(.88,.98,a));
 }else if(kind==16){
    float rimLight=pow(max(0.,cos(6.2831853*(a-t*.41)+level*.37)),8.);
    col=blue+ice*(.21+.94*rimLight+.28*gr(a*48.,.051))+pearl*.42*tilt;
 }else if(kind==9){
    float dotp=length(gl_PointCoord-.5);
    col=mix(blue,pearl,level);
    alpha=(1.-smoothstep(.08,.5,dotp))*(.45+.41*glow+.51*level)*(.76+.24*cos(18.*t+115.*a));
 }else if(kind==1){
    float grid=gr(b*18.+.5,.006)+gr(a*36.+.5,.009);
    float spine=band(b-.5,.004)*(.4+.69*mod(floor(a*21.),2.));
    float edge=band(abs(b-.5)-.446,.004);
    float plate=gr(6.*a+.5,.008);
    float txt=letters(a,b);
    float q=gr(2.41*a-t*.88,.025)*smoothstep(.19,.45,abs(b-.5));
    vec3 c=mix(dark,blue,.16+.09*sin(a*24.+b*12.-t)+.14*rim)+ice*(.08*grid+.34*edge+.17*plate+.15*q);
    c+=ice*(.38*spine+.83*txt)+pearl*(.14*txt+pow(abs(b-.5)*2.,21.)*.43);
    c+=ice*(.19*glow+.24*gold+.05*hit)+vec3(.0,.15,.3)*beat;
    col=c;alpha=.955;
 }else if(kind==4){
    float gate=pow(abs(cos(a*3.14159)),16.);
    float chain=gr(36.*a+.5,.01);
    float diagonal=gr(6.*a+4.*b,.029)*gr(6.*a-4.*b,.13);
    float strands=gr(12.*a+.5,.02)*pow(.6+.4*sin(2.3*t+41.*a+6.*b),3.);
    float archive=letters(a,fract(b*5.+t*.16));
    col=mix(blue,ice,.3+gate)+ice*archive;
    alpha=(.14*chain+.35*strands+.49*diagonal+.22*archive+gate*.33)*(1.-smoothstep(.45,.94,b));
 }else if(kind==5||kind==8){
    float glyph=letters(a,b);
    float rail=band(abs(b-.5)-.475,.023);
    if(kind==5){
      col=dark+ice*glyph+blue*rail+blue*vec3(.37,.53,.92)*rim;
      alpha=.975;
    }else{
      col=mix(ice,pearl,glyph);
      alpha=(.89*glyph+.21*rail)*(.84+.15*cos(t*1.8+dist));
    }
 }else{
    float rib=gr(a*(kind==7?108.:64.)+.5,.056);
    float l=.5+.5*dot(N,normalize(vec3(-.6,1.,.36)));
    float spin=kind==7?1.:0.;
    float sweep=exp(-17.*abs(fract(a+.24*sect-.14*t)-.5));
    float flare=kind==2?.78*pow(max(.0,sin(3.14159*a)),12.):.0;
    float crest=kind==3?.34*beat:.0;
    col=blue*(.17+.43*l)+ice*(.19*l+.31*rim*rim+.33*rib+.63*glow+.32*hit*glow);
    col+=pearl*(.47*spec+.21*pow(rim,4.)+.24*sweep+flare+crest);
    if(kind==3)col+=ice*(level==0.?.44:.13)+.43*blue;
    if(kind==2&&level>.5)col*=.55;
    if(kind==7)col=col*(.45+.3*level)+ice*release*.61+ice*.3;
    if(kind==6)col*=.67;
    if(kind==10)col*=.71;
    if(kind==11){
       col+=ice*(.11+.59*gr(a*9.+.5,.11)*a);
       alpha=.31+.23*hit;
    }
    if(kind==2)alpha=smoothstep(.18,.69,progress);
    if(kind==7)alpha=smoothstep(-.18,.71,progress);
 }
 col+=ice*gold*(.51+.33*accent);
 // One continuous wave from the base of the clock, then a light just
 // ahead of the visitor. Its phase does not restart at the glass seam.
 if(kind==12||kind==13||kind==1||kind==3||kind==2){
    float train=mod(dist+8.5-(t-147.42)*6.85+5.5,12.)-5.5;
    float lead=dist-particle-3.1;
    float pulse=mix(exp(-abs(train)*(train<0.?1.45:5.6)),exp(-abs(lead)*(lead<0.?1.45:5.6)),smoothstep(158.1,159.3,t));
    float lines=band(abs(b-.5)-.446,.012)+.46*band(b-.5,.02);
    float weight=(kind==12||kind==1)?.14+.88*lines:(kind==2?.46:.84);
    col+=weight*pulse*(ice+pearl*.58);
 }
 if(mirror==1){
    float d=gl_FragCoord.y;
    float stripe=.49+.29*sin(d*1.71+6.*t)+.28*cos(4.15*d+t*4.1);
    col=mix(vec3(.013,.061,.164),col.bgr*vec3(.05,.38,.52)+.21*col,.6);
    alpha*=max(.0,stripe)*.58;
 }
 float fade=smoothstep(.4,3.3,depth);
 col=mix(vec3(.025,.114,.36),col,.34+.66*fadeFar);
 alpha*=fade*(.55+.45*fadeFar);
 if(alpha<.014)discard;
 frag=vec4(col,clamp(alpha,0.,1.));
}
