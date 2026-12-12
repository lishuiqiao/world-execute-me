#version 330
// A swimming surface. Independent time lags propagate to the shoulder,
// caudal peduncle and swept flukes. All dimensions in drawing units.
uniform vec3 pose,spin;
uniform vec4 state;
uniform ivec2 dims;
uniform int point,part;
uniform float t,breath,px;
out vec3 position;
out vec3 rest;
out vec2 uv;
out vec3 displacement;
out float seed,fade;
const float PI=3.14159265359;
const float T=6.28318530718;
float random(float p){vec3 q=fract(vec3(p)*vec3(.11329,.11403,.13797));q+=dot(q,q.zxy+33.33);return fract((q.x+q.y)*q.z);}
mat2 rot(float a){float c=cos(a),s=sin(a);return mat2(c,s,-s,c);}
vec3 b3(vec3 a,vec3 b,vec3 c,vec3 d,float u){
    float v=1.-u;return (a*v+3.*b*u)*v*v+(3.*c*v+d*u)*u*u;
}
vec3 body(float u,float v){
    vec3 A,B;
    float a=min(2.999999,u*3.);
    float s=fract(a);
    if(a<1.){
        A=b3(vec3(-407,-119,0),vec3(-394,-212,0),vec3(-172,-211,0),vec3(-49,-153,0),s);
        B=b3(vec3(-407,-119,0),vec3(-417,-24,0),vec3(-304,83,0),vec3(-123,120,0),s);
    }else if(a<2.){
        A=b3(vec3(-49,-153,0),vec3(69,-100,0),vec3(150,-24,0),vec3(218,-33,0),s);
        B=b3(vec3(-123,120,0),vec3(15,152,0),vec3(187,121,0),vec3(285,50,0),s);
    }else{
        A=b3(vec3(218,-33,0),vec3(277,-36,0),vec3(316,-79,0),vec3(339,-135,0),s);
        B=b3(vec3(285,50,0),vec3(327,14,0),vec3(363,-43,0),vec3(366,-133,0),s);
    }
    float angle=T*v;
    vec3 p=mix(A,B,.5-.5*cos(angle));
    float depth=length(B-A)*.474;
    p.z+=depth*sin(angle);
    return p;
}
vec3 fin(int k,float u,float v){
    vec3 A,B;
    float b=sin(PI*u);
    float ff=sin(t*.98-1.03);
    if(k==1){
        A=b3(vec3(40,-88,0),vec3(121,-72,0),vec3(138,-104,9),vec3(173,-93,2),u);
        B=b3(vec3(59,-59,0),vec3(295,12,0),vec3(114,-75,5),vec3(173,-93,2),u);
    }else if(k==2){
        A=b3(vec3(-164,35,-91),vec3(-175,161,-139),vec3(-155,224,-149),vec3(-19,260,-134),u);
        B=b3(vec3(-81,31,-91),vec3(-72,146,-123),vec3(-127,145,-169),vec3(-19,260,-134),u);
        A.y+=u*ff*32.;B.y+=u*ff*32.;
    }else if(k==3){
        if(u<.5){
            A=b3(vec3(-104,14,115),vec3(-45,12,152),vec3(-11,118,168),vec3(66,155,180),u*2.);
            B=b3(vec3(-118,42,122),vec3(-89,96,143),vec3(-104,174,165),vec3(15,231,197),u*2.);
        }else{
            A=b3(vec3(66,155,180),vec3(118,180,192),vec3(138,255,157),vec3(219,252,117),u*2.-1.);
            B=b3(vec3(15,231,197),vec3(74,260,199),vec3(174,290,152),vec3(219,252,117),u*2.-1.);
        }
        vec3 delta=vec3(23.*ff,31.*sin(.96*t-.24),31.*cos(t))*(u*u);
        A+=delta;B+=delta;
    }else if(k==4){
        A=b3(vec3(339,-115,3),vec3(311,-166,38),vec3(202,-190,107),vec3(192,-308,136),u);
        B=b3(vec3(368,-210,6),vec3(328,-313,58),vec3(280,-257,82),vec3(192,-308,136),u);
    }else if(k==5){
        A=b3(vec3(360,-121,0),vec3(405,-151,-21),vec3(506,-145,-98),vec3(535,-249,-106),u);
        B=b3(vec3(367,-210,8),vec3(414,-286,-55),vec3(495,-234,-98),vec3(535,-249,-106),u);
    }else{
        A=b3(vec3(334,-108,14),vec3(322,-151,0),vec3(266,-222,98),vec3(196,-300,135),u);
        B=b3(vec3(365,-122,9),vec3(430,-152,4),vec3(478,-166,-104),vec3(534,-248,-106),u);
        vec3 C=b3(vec3(350,-118,11),vec3(349,-179,21),vec3(359,-189,12),vec3(368,-210,15),u);
        A=mix(A,C,min(2.*v,1.));B=mix(C,B,max(0.,2.*v-1.));
    }
    vec3 p=mix(A,B,v);p.z+=b*sin(v*PI)*(k==3?19.:7.);
    return p;
}
vec3 swim(vec3 P){
    float q=smoothstep(-335.,341.,P.x);
    float ped=smoothstep(201.,340.,P.x);
    if(part>3&&point==0)ped=1.;
    if(part>3&&point==0)q=1.;
    vec3 p=P;
    p.y+=(8.+3.*breath)*q*sin(1.38*t-1.8*q);
    p.y+=ped*38.*sin(1.38*t-2.26);
    p.z+=ped*64.*cos(t*1.23-1.32);
    if(part==4||part==5||part==6){
        p.y+=P.z*.33*sin(t*1.38-3.14);
        p.z+=(P.y+135.)*.35*cos(t*1.47-2.38);
    }
    p.x+=ped*11.*sin(1.38*t-1.68);
    return p;
}
void main(){
    int i=gl_VertexID;
    seed=random(float(i)+132.);
    float h=random(float(i)+82.137);
    float l=random(float(i)*1.76+718.319);
    if(point==0)uv=vec2(i%(dims.x+1),i/(dims.x+1))/vec2(dims);
    else uv=vec2(seed,h);
    vec3 P=vec3(0);fade=1.;
    if(point==2){
        float r=395.+38.*sin(T*l+t*.21)+62.*h;
        float a=T*seed+.103*t*(l<.33?-1.:1.);
        vec3 q=vec3(r*cos(a),r*sin(a),-297.);
        q.y*=i<3100?.44:.98;
        q.xy=rot(i<3100?-.511+.081*sin(t*.864):.38)*q.xy;
        P=q;
        fade=(i<3100?.88:.58)*(.56+.44*cos(l*17.+t))*(1.-state.z);
    }else{
        rest=part==0?body(uv.x,uv.y):fin(part,uv.x,uv.y);
        P=swim(rest);
        P.xz=rot(spin.y)*P.xz;P.yz=rot(spin.z)*P.yz;P.xy=rot(spin.x)*P.xy;
        if(point==1){
            // Samples condense from a torus knot, then stream onto the road.
            float f=seed*T;float g=t*.74;float R=235.+129.*cos(3.*f+g);
            vec3 knot=vec3(R*cos(2.*f),R*sin(2.*f),148.*sin(3.*f+g));
            float s=smoothstep(.0,.95,state.y*1.47-.51*h);
            P=mix(P,knot+126.*(vec3(h,l,random(float(i)+21.35))-.5),s);
            P*=1.006;
            float a=smoothstep(.0,1.,state.z*1.63-.63*(.5+.5*sin(4.*uv.x+uv.y*1.48)));
            float j=floor(h*17.);
            vec3 wave=vec3(-552.+1180.*seed,144.+j*14.-368.*seed+67.*sin(6.23*seed+1.03*t),-151.+370.*l);
            P=mix(P,wave,a);
            P.y-=325.*a*a*a;
            fade=(.61+1.36*state.y+1.16*state.z)*(.35+.65*l)*(1.-.71*a);
        }
    }
    position=P;
    displacement=vec3(P.x,P.y,P.z)/530.;
    float depth=1./(1.-.00039*P.z);
    vec2 screen=pose.xy+(P.xy-vec2(34.,-11.))*pose.z*depth;
    gl_Position=vec4(screen/vec2(960.,540.)-1.,-P.z*.00134,1.);
    gl_PointSize=max(.96,px*depth*(point==1?1.24+1.61*l:1.+1.69*l));
}
