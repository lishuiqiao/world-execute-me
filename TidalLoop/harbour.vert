#version 330
// Place the Blender movement in the same camera and depth buffer as the glass.
in vec3 xyz,nrm;
in float cid;
uniform vec3 eyeWorld,front,rightV,downV,frame,hub,side,outward,place;
uniform float size,t;
uniform vec4 rot;
uniform int part,mirror;
out vec3 world,normal,bary;
flat out int mat;
flat out int item;
flat out float spark;
vec3 turn(vec3 a){
    vec2 m=mat2(rot.x,rot.y,-rot.y,rot.x)*a.yz;
    return vec3(mat2(rot.z,rot.w,-rot.w,rot.z)*vec2(a.x,m.x),m.y);
}
void main(){
    item=part; mat=int(cid+.5); spark=0.;
    world=turn(xyz)+place;
    normal=turn(nrm);
    bary=vec3(float(gl_VertexID%3==0),float(gl_VertexID%3==1),float(gl_VertexID%3==2));
    vec3 P=hub+size*(world.x*side+world.y*outward+vec3(0.,world.z,0.));
    if(mirror==1)P.y=-7.6-P.y;
    vec3 q=P-eyeWorld;
    float z=dot(front,q);
    vec2 ab=vec2(dot(q,rightV),dot(q,downV))*frame.z;
    if(mirror==1){
        ab.x+=z*(sin(102.*P.y+2.*t)+.4*cos(51.*P.x+3.31*t)+.4*sin(P.z*162.31+5.67*t))*4.1;
        ab.y+=z*1.7*sin(67.*P.y+2.17*t);
    }
    gl_Position=vec4((ab+frame.xy*z)/vec2(960.,540.)-z,z*1.0012-.264,z);
}
