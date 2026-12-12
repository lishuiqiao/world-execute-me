#version 330
in vec2 uv;
out vec4 outColor;
uniform sampler2D lines,overprint;
uniform vec3 paper, frost,pearl,flame;
uniform float t,vignette,hue,level,cut,damage,ghost,grain;
uniform int invert,relief;
uniform sampler2D field,sprite;
uniform int live,secondary;
uniform sampler2D memory;
uniform vec2 optics;
uniform vec2 texel;
float H(vec2 p){vec3 v=fract(vec3(p.xyx)*vec3(.1031,.1030,.0973));v+=dot(v,v.yzx+33.33);return fract((v.x+v.y)*v.z);}
float noise(vec2 p){
 vec2 a=floor(p),b=fract(p);b=b*b*(3.-2.*b);
 return mix(mix(H(a),H(a+vec2(1,0)),b.x),mix(H(a+vec2(0,1)),H(a+1.),b.x),b.y);}
// Angle LUT is the escape branch of u'' = 3 u² - u. Log spacing keeps
// high-order images near the critical radius, independently of the camera zoom.
uniform sampler2D rays;
vec3 skyMap(vec3 ray){
    vec3 dir=normalize(vec3(.866*ray.x+.50*ray.y,-.50*ray.x+.866*ray.y,ray.z));
    vec2 sky=vec2(atan(dir.x,dir.z),asin(clamp(dir.y,-1.,1.)));
    vec2 pitch=vec2(.021*t-.011*t,.042*cos(.08*t));
    vec2 h=sky+pitch;
    float neb=0.,scale=.78;
    vec2 p=h*vec2(6.,21.);
    for(int j=0;j<4;j++){
        neb+=scale*noise(p+float(j)*3.);
        p=mat2(1.72,-1.12,1.12,1.72)*p;scale*=.51;
    }
    float swath=.41*exp(-9.*abs(sky.y+.095*sin(4.2*sky.x)+.11))
               +.59*exp(-12.*abs(sky.y-.19*cos(2.16*sky.x+.51)-.29));
    float imageScale=length(fwidth(dir));
    vec3 light=vec3(.017,.054,.19)*swath*neb*(.27+.85*neb);
    for(int j=0;j<3;j++){
        float k=float(j);
        vec2 coord=sky*vec2(1.,1.)*(14.+k*13.);
        vec2 cell=floor(coord);
        float l=H(cell+k*47.3);
        vec2 s=fract(coord)-.117-.766*vec2(H(cell+.34),H(cell+3.76));
        float b=.018+.028*pow(l,5.);
        vec2 footprint=clamp(fwidth(coord),vec2(.0001),vec2(.35));
        vec2 radius=vec2(b)+.51*footprint;
        vec2 dp=s/radius;
        float coverage=b*b/(radius.x*radius.y);
        float core=exp(-1.65*dot(dp,dp))*coverage;
        float bloom=exp(-16.*length(s))*(.055+.19*pow(l,11.));
        float v=smoothstep(.33,.79,l);
        light+=mix(vec3(.091,.48,1.),vec3(.79,.98,1.),l)*(core*1.31+bloom)*v*(.51+.49*l);
    }
    return light*(1.-smoothstep(.029,.124,imageScale));
}
vec3 skyLens(float r,vec2 xy,float angle,float mass){
   // Unlensed field, apparent optical roll and the bent far sky. Use a
   // time-independent star seed. Only the observer and ray direction change.
   float ratio=r/max(.001,mass);
   float u=(log(max(.0000454,ratio-1.))+10.)/15.;
   float deflect=textureLod(rays,vec2(clamp(u,.0,1.)*(8191./8192.)+.5/8192.,.5),0.).r;
   float turn=angle+.12;
   vec2 dir=mat2(cos(turn),-sin(turn),sin(turn),cos(turn))*normalize(xy+vec2(.001));
   float tilt=atan(length(xy)*.00141);
   float theta=tilt-deflect;
   vec3 outgoing=vec3(sin(theta)*dir,cos(theta));
   return skyMap(outgoing)*smoothstep(1.001,1.037,ratio);
}
void main(){
 vec2 p=uv*vec2(1920.,1080.);
 vec2 v=uv;
 float rip=H(vec2(floor(p.y/9.),floor(t*14.)));
 v.x+=damage*step(.71,rip)*.038*(rip-.773);
 float N=H(gl_FragCoord.xy+floor(t*9.))* .38+.62*H(floor(p*1.12));
 float fibre=noise(p*vec2(.12,.63));
 float blot=.6*noise(p*.004)+.4*noise(p*.028);
 vec3 col=paper+(N-.5)*.049*grain+.029*(fibre-.5)+.037*(blot-.5);
 vec3 l=textureLod(lines,v,0.).rgb;
 vec3 soft=textureLod(lines,v,3.33).rgb;
 vec3 wide=textureLod(lines,v,6.2).rgb;
 vec3 cr=(.27*soft+.32*wide);
 col+=cr.r*(frost-paper)+cr.g*(pearl-paper)+cr.b*(flame-paper);
 float dots=sin(.74*p.x+.43*p.y)*sin(.74*p.y-.43*p.x);
 vec3 ink=clamp(l+.14*soft-.085*vec3(N-.45)*step(.05,l),0.,1.);
 col=mix(col,frost,ink.r);
 col=mix(col,pearl,ink.g);
 col=mix(col,flame,ink.b);
 if(relief==7){
    float f=smoothstep(113.40,115.45,t);
    float r=length(p-vec2(960.,540.))/optics.x;
    float theta=atan(p.y-540.,p.x-960.);
    vec3 hot=textureLod(field,v,0.).rgb;
    vec3 haze=textureLod(field,v,3.55).rgb*.28+textureLod(field,v,6.35).rgb*.38;
    vec3 fieldLight=(hot*.844+haze*.92)*vec3(.847,.965,1.);
    vec3 corona=skyLens(r,p-vec2(960.,540.),optics.y,f);
    float occult=1.-smoothstep(.015,.192,hot.b);
    float ringlet=exp(-127.*abs(r-.993))*(.71+.29*sin(12.*theta+1.6*t));
    fieldLight+=vec3(.034,.441,.93)*ringlet;
    fieldLight+=corona*(.86*occult)*(.83+.27*exp(-1.8*abs(r-1.)));
    // Thin atmospheric spill at the critical curve. The actual arc is Cycles geometry.
    float rim=exp(-16.*abs(r-1.));
    float twirl=sin(31.*(theta-optics.y)+sqrt(r)*123.+t*6.);
    float trace=pow(max(0.,twirl),15.)*exp(-4.*abs(r-1.16));
    fieldLight+=vec3(.09,.69,1.)*(.23*rim+.041*trace);
    vec3 hole=mix(vec3(.0,.0,.009),vec3(.008,.027,.096),smoothstep(.72,1.48,r));
    hole+=(N-.5)*.022;
    col=mix(col,hole,f)+fieldLight*f;
 }else if(relief==8){
    vec3 c=textureLod(field,v,0.).rgb;
    vec3 tight=textureLod(field,v,2.47).rgb;
    vec3 halo=textureLod(field,v,5.26).rgb;
    vec3 fog=textureLod(field,v,7.).rgb;
    vec3 inkLight=col-paper;
    col=.86*c+.138*tight+.27*halo+.23*fog+inkLight;
    col+=vec3(0.,.15,.23)*max(.0,tight.g-.25);
    if(secondary==1){
        vec4 mm=textureLod(memory,v,0.);
        col=col*(1.-mm.a)+mm.rgb+.15*textureLod(memory,v,4.).rgb;
    }
 }else if(relief==10){
    vec4 c=textureLod(field,v,0.);
    vec4 aa=textureLod(field,v,1.18);
    vec4 tint=textureLod(field,v,4.23);
    vec4 volume=mix(c,aa,.16);
    col=col*(1.-volume.a)+volume.rgb;
    if(invert==0){
       col+=.21*tint.rgb+.24*textureLod(field,v,5.91).rgb;
       col+=(l.r*frost+l.g*pearl+l.b*flame)*volume.a*.68;
    }else col-=vec3(.14,.051,.011)*tint.a;
 }else if(relief==9){
    vec4 c=textureLod(field,v,0.);
    vec4 aa=textureLod(field,v,.96);
    vec4 tint=textureLod(field,v,4.65);
    vec4 volume=mix(c,aa,.23);
    if(invert==1){
       col=mix(col,vec3(.28,.56,.92),.38*textureLod(field,v-vec2(.006,.031),5.78).a);
       col=col*(1.-volume.a)+volume.rgb;
    }else col=col*(1.-volume.a)+volume.rgb+.22*tint.rgb;
 }else if(relief>0){
    vec4 exposure=textureLod(field,v,0.);
    vec3 glow=textureLod(field,v,3.24).rgb*.136+textureLod(field,v,5.86).rgb*.167;
    col=col*(1.-exposure.a)+exposure.rgb+glow;
 }
 if(live==1){
    vec4 person=textureLod(sprite,v,0.);
    vec4 ink=textureLod(sprite,v,2.05);
    vec4 glow=textureLod(sprite,v,3.94);
    float visible=1.;
    if(relief==7){
        vec2 offset=p-vec2(960.,540.);
        float y=offset.y*cos(optics.y)-offset.x*sin(optics.y);
        float body=1.-smoothstep(.78,1.06,length(offset)/optics.x);
        visible=1.-body*smoothstep(.097,.132,y/optics.x);
        float kino=textureLod(sprite,v,4.).a+.51*textureLod(sprite,v,2.).a;
        col*=1.-smoothstep(.013,.37,kino)*.69*visible;
        col+=vec3(.016,.14,.32)*visible*clamp(kino,0.,.25);
    }
    // Diffuse spill through tiny character gaps, hold the ink density near the eyes.
    col=mix(col,col*max(0.,1.-person.a-.46*ink.a-.44*glow.a)+person.rgb+.18*ink.rgb+.115*glow.rgb+(relief==7?.34:0.)*ink.rgb,visible);
 }
 vec4 g=texture(overprint,v).bgra;
 if(g.a>.002) {
    vec3 raw=g.rgb/g.a;
    // Vector art is printed with a selective two-tone screen.
    if(ghost>.001 && raw.g-raw.r<.55 && raw.r-raw.b<.052 && (raw.b-raw.r>.05 || min(raw.r,raw.g)>.63)){
       float lum=dot(raw,vec3(.28,.55,.17));
       vec3 tone=mix(paper,frost,smoothstep(.11,.57,lum+.14*dots));
       tone=mix(tone,pearl,smoothstep(.55,.88,lum+.063*dots));
       raw=mix(raw,tone,ghost);
    }
    float cover=g.a;
    if(relief==7 && t>115.78){
        // The near disk sits between us and the figure. Occlude her feet first.
        vec2 offset=p-vec2(960.,540.);
        float y=offset.y*cos(optics.y)-offset.x*sin(optics.y);
        float body=1.-smoothstep(.78,1.06,length(offset)/optics.x);
        cover*=1.-body*smoothstep(.097,.132,y/optics.x);
    }
    col=mix(col,raw,cover);
 }
 if(invert==0){
     vec2 pos=uv-vec2(.52,.48);
     col+=vec3(.0,.016,.048)*max(0.,1.-2.4*dot(pos,pos));
     col+=vec3(.0,.07,.09)*min(1.0,cr.b*2.);
 }
 col*=1.036-vignette*dot(uv-.5,uv-.5);
 col+=.019*(N-.5)*grain;
 outColor=vec4(col*cut,1.);
}
