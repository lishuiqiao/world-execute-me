#version 330
uniform int kind;
uniform vec4 cam;
uniform vec4 state;
in vec3 world;
in vec2 st;
in float distanceToEye;
in float pulse;
out vec4 plate;
float ruling(float v,float w){
    float dx=max(.000001,fwidth(v));
    return (1.-smoothstep(dx*max(0.,w-.48),dx*(w+.48),abs(fract(v+.5)-.5)))*(1.-smoothstep(.34,.96,dx));
}
float stroke(float v,float w){
    float dx=max(.000001,fwidth(v));
    return 1.-smoothstep(dx*max(0.,w-.49),dx*(w+.49),abs(v));
}
void main(){
    vec3 normal=normalize(cross(dFdx(world),dFdy(world)));
    float el=cam.y;
    vec3 eye=vec3(sin(cam.x)*cos(el),cos(cam.x)*cos(el),sin(el));
    float glass=pow(max(0.,1.-abs(dot(eye,normal))),2.2);
    float sheen=pow(abs(dot(normal,normalize(vec3(.65,-.38,.96)))),4.);
    float near=clamp(.5+3.*(1.-distanceToEye),.0,1.);
    float v=state.x;
    float thread=kind==2?143.:52.;
    float count=kind==2?26.:38.;
    float weft=ruling(st.y*count,.57),warp=ruling(st.x*thread,.39);
    float loom=ruling(st.y*count*.25,.91),crosses=ruling(st.x*thread*.25,.63);
    float contour=ruling(world.z*13.,.48);
    float height=clamp(.5+.78*world.z,0.,1.);
    float glint=pow(.5+.5*cos(14.*st.x-8.*v+st.y*2.),8.);
    float spine=(kind==6?stroke(1.-abs(st.y),1.58):stroke(st.y,1.48));
    float rim=stroke(1.-max(abs(st.x),abs(st.y)),1.25);
    float dots=max(ruling(st.x*thread,.95)*loom,ruling(st.y*count,.76)*crosses);
    vec3 cobalt=vec3(.045,.19,.76),blue=vec3(.09,.54,1.),ice=vec3(.13,1.,1.);
    vec3 ink=mix(cobalt,blue,height)*(.31+.5*height);
    vec3 dye=vec3(.012,.044,.16)+ink*(.24+.5*glass+.46*sheen);
    dye+=mix(ink,ice,clamp(.31*sheen+.25*pulse+.3*height,0.,1.))*(weft*.54+warp*.25+loom*.51+crosses*.31);
    dye+=vec3(.78,.96,1.)*(.51*dots+glass*.18+(.16+.5*glint)*contour+sheen*.13);
    dye=mix(dye,ice+.62*glint,clamp(rim*.88+spine+.36*exp(-abs(st.y)*60.),0.,1.));
    float fog=.68+.4*near;
    vec3 c=dye*fog;
    float alpha=1.;
    if(kind==1){
        c*=mix(.23,1.,state.z);
        c+=spine*vec3(.7,1.,1.);
    }
    if(kind==4||kind==5){
        float fade=1.-smoothstep(.74,1.02,max(abs(st.x),abs(st.y)));
        alpha*=fade;
        c*=.64+.36*pulse;
    }
    if(kind==6){alpha*=state.w;c+=pulse*spine*.6;}
    plate=vec4(c*alpha,alpha);
}
