#version 330
uniform int point,part;
uniform vec4 state;
uniform float t,breath;
in vec3 position;
in vec3 rest;
in vec2 uv;
in vec3 displacement;
in float seed,fade;
out vec4 color;
const float PI=3.1415926536;
const vec3 blue=vec3(.057,.286,1.);
const vec3 mint=vec3(.14,.97,.99);
const vec3 ice=vec3(.83,.98,1.);
float stripe(float x,float w){
    float d=abs(fract(x+.5)-.5);
    float aa=max(.001,fwidth(x));
    return (1.-smoothstep(.09*w,.12*w+aa*.88,d))*(1.-smoothstep(.33,1.26,aa));
}
float hash(vec2 a){
    vec3 p=fract(a.xyx*vec3(.41631,.43252,.43412));
    p+=dot(p,p.zyx+33.33);return fract((p.x+p.y)*p.z);
}
void main(){
    if(point!=0){
        float mask=1.-smoothstep(.04,.516,length(gl_PointCoord-.5));
        if(mask<.035)discard;
        vec3 C=mix(blue,ice,.07+.63*seed);
        color=vec4(C*fade,.6*fade)*mask;return;
    }
    vec2 v=uv;
    vec3 N=normalize(cross(dFdx(position),dFdy(position)));
    if(N.z<0.)N=-N;
    float rim=pow(1.-abs(N.z),1.9);
    float ndl=clamp(dot(N,normalize(vec3(-.54,-.76,.41))),0.,1.);
    float caustic=pow(.5+.5*cos(17.*v.x+.8*sin(14.*v.y+.17*t)-t*.75),7.);
    float pulse=pow(.5+.5*cos(50.*v.x-5.*t+7.*v.y),36.);
    vec3 c=vec3(.0048,.038,.211)+vec3(.045,.21,.529)*(ndl*ndl+.42*rim);
    float a=.939;
    vec3 ink=mix(blue,mint,.5+.48*cos(v.x*7.61+v.y*2.+1.05*t));
    if(part==0){
        float belly=smoothstep(.266,.342,v.y)*(1.-smoothstep(.57,.74,v.y));
        float head=1.-smoothstep(.19,.42,v.x);
        float g=stripe((v.y+.025*sin(2.*v.x+1.6))*82.,.37);
        float k=stripe((v.x-.036*cos(6.*v.y+.12))*47.,.36);
        float d=stripe(31.*v.y,.32)*stripe(v.x*77.-t*.81,1.);
        c+=ink*(.12*g+.23*k+.43*d);
        c+=blue*(.086*caustic+.17*pulse+.099*breath);
        c+=mix(vec3(.012,.179,.39),vec3(.048,.749,.87),g)*belly*(.32+.43*head);
        c+=vec3(.098,.277,.64)*belly*stripe(v.y*109.-v.x*2.,.46);
        c+=mint*rim*.91;
        float lines=stripe(59.*(v.y+.03*sin(v.x*3.6)),.35)*(.43+.57*caustic);
        c+=mix(ice,mint,.6)*lines*.49;
        c+=blue*stripe(153.*v.x+22.*v.y+.73*t,.35)*lines*.59;
        // Pleats and the narrow dark corner of the mouth.
        float jaw=.25+.027*sin(10.*v.x-1.27);
        float mouth=1.-smoothstep(.165,.226,v.x);
        float offset=v.y-jaw;
        c=mix(c,vec3(.002,.033,.128),mouth*(1.-smoothstep(.003,.009,abs(offset))));
        c+=mouth*ice*(1.-smoothstep(.0007,.0034,abs(offset-.002)));
        vec2 toEye=(v-vec2(.244,.246))*vec2(1120.,820.);
        float e=length(toEye);
        c+=mint*exp(-.063*e)+blue*exp(-.021*e)*.88;
        c=mix(c,vec3(.005,.027,.121),1.-smoothstep(7.,8.3,e));
        c+=ice*(1.-smoothstep(2.5,4.,length(toEye+vec2(1.,1.))));
        c+=ice*exp(-.31*abs(e-8.7))*.45;
        c+=ice*exp(-.041*abs(toEye.x*toEye.y)-.113*e);
    }else{
        float flank=abs(2.*v.y-1.);
        float trim=pow(flank,13.);
        float veins=stripe(16.*v.y+sin(v.x*2.06)*1.06,.35);
        float rays=stripe(v.x*39.+v.y,.51)*(.5+.5*caustic);
        c=c*.85+ink*(.29*veins+.11*rays+.38*rim);
        c+=mint*trim*.79+ice*(.19*pow(v.x,4.)+.18*pulse);
        if(part<3)c*=.59;
        if(part==6)c*=.58;
    }
    if(state.x>0.5){
        float stipple=stripe(position.y*.21,.56);
        float micro=stripe(121.*v.x+sin(9.*v.y),.76);
        c*=.59+.31*stipple+.47*micro;
        c+=mint*(.13*stipple+.094*micro);
    }
    float breakup=state.y*1.26+state.z*1.27;
    float width=1.-smoothstep(.0,.22,breakup-.67*(.51+.48*sin(4.*v.x+v.y*1.48))-.27*hash(floor(v*vec2(77,104))));
    float dim=1.-smoothstep(.025,1.,breakup);
    float visible=width*dim;
    if(visible<.033)discard;
    color=vec4(c,a)*visible;
}
