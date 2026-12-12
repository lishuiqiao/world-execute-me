#version 330
// The raster is a short-lived sample field for the procedural rig. One invocation = one cell.
// Integer seeds stay attached to the cell. There is no inter-frame feedback.
uniform sampler2D rig;
uniform sampler2D ramp;
uniform vec2 pitch;
uniform ivec2 baseCell;
uniform int cols,scene,fine;
uniform float time,rate,pointScale,fontSize;
uniform vec4 eyeMask;
flat out vec4 ink;
flat out float code;
flat out float style;
flat out float extent;
flat out float spread;
const float PI=3.14159265358979;
float hash(uint n){
 n^=n>>16U;n*=0x7feb352du;n^=n>>15U;n*=0x846ca68bu;n^=n>>16U;
 return float(n&16777215u)*(1./16777216.);
}
void main(){
 // Rejected cells have no fragments. Geometry need not be read back to the CPU.
 gl_Position=vec4(2.,2.,1.,1.);gl_PointSize=1.;
 ivec2 id=baseCell+ivec2(gl_VertexID%cols,gl_VertexID/cols);
 vec2 xy=(vec2(id)+.5)*pitch;
 vec2 a=(fine==1?(vec2(id/2)+.5)*pitch*2.:xy)-eyeMask.xy;
 vec2 rxy=mat2(eyeMask.z,-eyeMask.w,eyeMask.w,eyeMask.z)*a;
 // Resolve the whole crown, including the ribbon. Align BOTH levels
 // to the same parent cell. A tilted head must never generate two letters.
 bool inMask=length((rxy+vec2(0.,32.))/vec2(115.,117.))<1. ||
             length((rxy-vec2(0.,12.))/vec2(70.,64.))<1.;
 if(inMask!=(fine==1))return;
 vec2 px=xy/vec2(1920.,1080.);
 vec2 off=pitch/vec2(1920.,1080.)*.327;
 float r=hash(uint(id.y*4096+id.x+74511*fine));
 float order=(scene>=3?px.x:1.-px.x)*.49+.18*r+.17*(1.+sin(xy.y*.17));
 if(rate<order)return;
 vec4 center=textureLod(rig,px,0.);
 vec4 part=textureLod(rig,px+off,0.)+textureLod(rig,px-off,0.)+
           textureLod(rig,px+vec2(off.x,-off.y),0.)+textureLod(rig,px-vec2(off.x,-off.y),0.);
 if(center.a+part.a<.23)return;
 // N32 is BGRA in the renderer. Preserve fine ink edges using the local gradient.
 vec3 luma=vec3(.14,.56,.30);
 vec4 g=vec4(dot(textureLod(rig,px-vec2(off.x,0.),0.).rgb,luma),
             dot(textureLod(rig,px+vec2(off.x,0.),0.).rgb,luma),
             dot(textureLod(rig,px-vec2(0.,off.y),0.).rgb,luma),
             dot(textureLod(rig,px+vec2(0.,off.y),0.).rgb,luma));
 vec2 grad=g.xz-g.yw;
 float m=dot(center.rgb+part.rgb,luma);
 float lum=(m+dot(g,vec4(1.)))/9.;
 float lo=min(min(g.x,g.y),min(g.z,g.w));
 float hi=max(max(g.x,g.y),max(g.z,g.w));
 float dark=lum-min(dot(center.rgb,luma),lo);
 float value=1.08*lum-.046-.17*dark;
 if (fine==1){
    // Draw the negative spaces of lashes and lips in dark glyphs. A tiny
    // positive highlight inside the cornea gets its own character as well.
    float mouth=(1.-smoothstep(8.,14.,abs(rxy.x)))*(1.-smoothstep(6.,10.,abs(rxy.y-34.)));
    float nearEye=(1.-smoothstep(12.,18.,abs(abs(rxy.x)-27.4)))*(1.-smoothstep(10.,15.,abs(rxy.y)));
    value=.98*lum+.018-.30*dark;
    value+=.34*nearEye*(hi-lum)-.33*mouth*dark;
    value+=.07*smoothstep(.32,.72,lum)*(1.-smoothstep(.84,1.,lum));
 }
 float tone=floor(clamp(value*14.3+.75*r,0.,14.));
 bool edge=length(grad)>.32;
 if(edge && fine==0)tone=max(tone,6.);
 bool bright=fract((xy.y/pitch.y)*.017+xy.x*.00012-time*.69)<.019;
 bool head=rate-order<.06;
 code=round(texelFetch(ramp,ivec2(int(r*4.),int(tone)),0).a*255.);
 if(edge)code=abs(grad.x)>2.25*abs(grad.y)?124.:abs(grad.y)>2.25*abs(grad.x)?61.:grad.x*grad.y<0.?92.:47.;
 if(head||(bright&&r<.53))code=48.+mod(float(id.x+id.y)+floor(time*12.),2.);
 tone=head?11.:min(tone+(bright?2.:0.),14.);
 // The observing light traverses her between cells. A field changes material, never pose.
 float amount;float vanish=1.;
 if(scene==0){
    float arrival=4.47+.49*(xy.x-625.)/1200.+.28*px.y;
    amount=clamp(.71-(time-arrival)*1.33,.018,1.);
 } else if(scene==1){
    float d=(distance(xy,vec2(970.,414.))-(time-67.2)*401.)/198.;
    amount=.026+.93*exp(-d*d);
 } else if(scene==2){
    float due=116.68+.415*clamp((626.-xy.y)/419.,0.,1.)+.25*r;
    float s=smoothstep(due,due+.88,time);
    float angle=2.21+5.12*s+r*.3-.006*xy.y;
    float radius=178.*pow(max(0.,sin(PI*s)),.95);
    xy=mix(xy,vec2(960.,481.),s)+radius*vec2(cos(angle),.46*sin(angle));
    if(s>.965||r>1.24-.54*s)return;
    vanish=1.-smoothstep(.78,.965,s);
    amount=clamp(.26+.34*(time-115.8)+s,.075,1.);
    tone=min(14.,tone+2.+floor(s*5.));
 } else if(scene==3){
    amount=clamp(.57-(time-144.48)*1.08+.00118*distance(xy,vec2(989.,494.)),.026,1.);
 } else {
    float l=(xy.y-428.-410.*(time-189.49))/117.;
    amount=.056+.65*exp(-l*l);
 }
 if(fine==1)amount*=scene==0?.71:.21;
 amount=max(0.,amount-.035);
 style=r<amount?((scene==1||scene==3)?2.:1.):0.;
 extent=style==0.?fontSize:pitch.x*(style==2.?.96:.81)*(.75+.023*tone);
 spread=style==0.?mix(1.18,2.12,smoothstep(3.,13.,tone)):1.;
 vec3 light=texelFetch(ramp,ivec2(0,int(tone)),0).rgb;
 light+=vec3(.018,.041,.04)*smoothstep(5.,11.,tone);
 if (fine==1){
    // Keep the blue mids in the hair and enough dark range for a pupil.
    light*=mix(vec3(.62,.55,.79),vec3(1.),smoothstep(1.,5.,tone));
    light+=vec3(.014,.034,.086)*smoothstep(3.,7.,tone);
 }
 ink=vec4(light,vanish*min(1.,(center.a+part.a)*.85));
 gl_Position=vec4(xy/vec2(960.,540.)-1.,0.,1.);
 gl_PointSize=max(1.,extent*pointScale);
 extent*=pointScale;
}
