#version 330
in vec3 xyz,nrm;
in float cid;
uniform vec3 eye,forward,rightward,down,place;
uniform vec4 rot;
uniform int part,particles;
uniform vec2 shift;
uniform float scatter;
flat out float spark;
float noise(float n){return fract(sin(n)*31879.423);}
uniform float t,drive,back;
out vec3 world,normal,bary;
flat out int mat;
flat out int item;
vec3 turn(vec3 a) {
 vec2 m=mat2(rot.x,rot.y,-rot.y,rot.x)*a.yz;
 return vec3(mat2(rot.z,rot.w,-rot.w,rot.z)*vec2(a.x,m.x),m.y);
}
void main(){
 world=turn(xyz)+place;
 if(part>=10){
    float s=float(part-10)+xyz.y/2.69;
    world.xy-=vec2(rot.z,rot.w)*.65*sin(.64*s);
    world.z+=.1*s;
 }
 normal=turn(nrm);
 item=part;mat=int(cid+.5);
 bary=vec3(float(gl_VertexID%3==0),float(gl_VertexID%3==1),float(gl_VertexID%3==2));
 spark=0.;
 if(particles==1){
    float k=float(gl_VertexID),u=noise(k+274.),v=noise(k*.783),m=noise(.374*k);
    float phi=6.2831853*v+scatter*(2.+m);
    vec3 dir=vec3(cos(phi),sin(phi),2.*u-1.);
    world+=dir*scatter*(1.+3.*m*m)+vec3(.7,-.35,1.)*scatter;
    spark=(.13+.57*m)*(.24+.37*v)*smoothstep(.01,.53,scatter);
    gl_PointSize=.8+1.82*u;
 }else gl_PointSize=1.;
 vec3 rel=world-eye;
 float z=dot(forward,rel);
 gl_Position=vec4(dot(rightward,rel)/.7822222222,dot(down,rel)/.44,z*1.004-.2004,z);
 gl_Position.xy+=z*shift*vec2(1.125,2.);
}
