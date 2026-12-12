#version 330
in vec3 pos,nrm;
in vec4 props;
out vec3 P,N,world;
out vec2 uv;
out float fade,anim;
flat out int mat;
uniform vec3 proj,pose;
uniform float loss,growth,hit,t,pixel;
uniform int mode,item,light;
float hash(float p){return fract(sin(p*347.898)*43818.7);}
mat2 R(float a){float c=cos(a),s=sin(a);return mat2(c,s,-s,c);}
vec3 turn(vec3 p){p.xz=R(pose.x)*p.xz;p.yz=R(pose.y)*p.yz;p.xy=R(pose.z)*p.xy;return p;}
void main(){
 mat=int(props.z+.1);
 P=pos;uv=props.xy;
 vec3 q=pos,n=nrm;float part=props.w;
 if(item==2){
    // Purring, nod, ear flick and tail travel are independent analytic
    // motions. Every attachment is transformed about its actual root.
    float breathe=sin(17.*t)*(.002+.003*hit)+.011*sin(4.91*t);
    if(part==1.||part==4.||part==5.){
      if(part==4.||part==5.){
         float j=part==4.?-1.:1.;
         vec2 root=vec2(-.21+j*.35,.49);
         float phase=t*4.51+j*1.78;
         float flick=j*(.037*sin(2.5*t)+.123*pow(.5+.5*cos(phase),18.)*sin(phase*4.));
         q.xy=root+R(flick)*(q.xy-root);n.xy=R(flick)*n.xy;
      }
      if(mat==10)q.y+=.015*uv.y*uv.y*sin(t*12.+P.x*2.3);
      vec3 root=vec3(-.21,.257,.138);
      q-=root;
      float a=.037*sin(5.1*t);
      float b=.049*cos(3.31*t);
      q.xy=R(a)*q.xy;n.xy=R(a)*n.xy;
      q.yz=R(b)*q.yz;n.yz=R(b)*n.yz;
      q+=root+vec3(0.,.019*cos(3.37*t)+breathe,0.);
    }else if(part==8.){
      float weight=smoothstep(-.782,-.24,q.y);
      q.y+=weight*breathe;
      q.z+=weight*breathe*.59;
    }else if(part==2.){
      float v=uv.y;
      float w=2.74*t+1.97*v;
      q.x+=v*v*.137*sin(w);
      q.y+=v*v*.153*cos(w);
      q.z+=.138*v*v*sin(2.1*t-1.2*v);
      n.xy=R(.13*v*v*sin(w))*n.xy;
    }
 }
 q=turn(q);N=turn(n);
 float r=hash(float(gl_VertexID)+.037);
 float w=hash(float(gl_VertexID)+.98);
 anim=max(1.-growth,loss);
 if(mode==1){
   float f=max(0.,(anim-.27*w)/.73);
   q+=vec3(.65*(r-.5)+.41*sin(12.*w+3.*t),1.6*w-1.2*f,.2+r)*f*1.92;
   q.z+=.026;
   fade=(1.-smoothstep(.65,1.,anim))*smoothstep(.01,.32,anim);
   gl_PointSize=(1.+2.14*r)*pixel;
 }else fade=1.;
 world=q;
 float frac=1.-.165*q.z;
 vec2 p=proj.xy*frac+vec2(q.x,-q.y)*proj.z;
 gl_Position=vec4(p/vec2(960.,540.)-frac,-q.z*.307,frac);
}
