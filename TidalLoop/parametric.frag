#version 330
in vec3 P,W;
in vec2 uv;
in float intensity,aux;
flat in float instance;
out vec4 frag;
uniform vec4 clock;
uniform float t,hit,beat,voice,stroke;
uniform int layer,kind,cloud,light;
const float PI=3.14159265358979,T=6.28318530718;
const vec3 white=vec3(.83,.96,1.),ice=vec3(.061,.938,1.),blue=vec3(.135,.41,1.);
const vec3 voidInk=vec3(.009,.063,.184);
float H(vec2 p){vec3 q=fract(p.xyx*vec3(.1031,.11369,.13787));q+=dot(q,q.yzx+19.19);return fract((q.x+q.y)*q.z);}
float noise(vec2 p){
 vec2 a=floor(p),b=fract(p);b=b*b*(3.-2.*b);
 return mix(mix(H(a),H(a+vec2(1,0)),b.x),mix(H(a+vec2(0,1)),H(a+1.),b.x),b.y);
}
float grid(float a,float s){
  float v=fwidth(a);
  return (1.-smoothstep(s,s+max(.0001,.89*v),abs(fract(a)-.5)))*(1.-smoothstep(.27,.88,v));
}
float band(float x,float w){return 1.-smoothstep(w,w+max(fwidth(x),.0003),abs(x));}
float sat(float x){return clamp(x,0.,1.);}
void main(){
 float u=uv.x,v=uv.y,n=instance,x=clock.x,q=clock.z,f=clock.y;
 vec3 V=normalize(vec3(.0,.0,5.128)-W);
 vec3 N=normalize(cross(dFdx(W),dFdy(W)));
 if(dot(N,V)<0.)N=-N;
 float rim=pow(max(0.,1.-abs(dot(N,V))),2.1);
 vec3 L=normalize(vec3(-.47,.71,.52));
 float diff=max(.0,dot(N,L));
 float spec=pow(max(0.,dot(normalize(V+L),N)),42.);
 float g=grid(u*36.+.5,.009),h=grid(v*19.+.5,.012);
 float sweep=exp(-27.*abs(fract(1.71*u+.73*v-.66*t)-.5));
 float shine=spec*.34+rim*.41+.13*diff;
 vec3 c=voidInk+.12*blue;
 float A=.92;
 if(cloud==1){
    float a=length(gl_PointCoord-.5);
    if(a>.5||intensity<.015)discard;
    c=light==1?mix(vec3(.027,.13,.42),vec3(0.,.62,.79),1.-a):mix(blue,white,1.-a);
    A=(1.-smoothstep(.22,.51,a))*intensity;
    if(kind==2&&a<.18)c=ice;
 }else if(kind==1||kind==10){
    float coarse=grid(u*5.+.5,.002)+grid(v*5.+.5,.002);
    float fine=grid(u*20.+.5,.012)+grid(v*20.+.5,.012);
    float edge=max(abs(u-.5),abs(v-.5));
    float rimEdge=band(edge-.5,.0039);
    vec2 tile=floor(uv*18.);
    float sample0=H(tile+7.4*n);
    float data=step(.72,sample0)*(.56+.45*cos(sample0*11.+3.*q));
    c+=blue*(.12*diff+.24*coarse+.094*fine)+ice*(.17*data+.14*sweep+.42*rimEdge);
    A=.46+.41*sat(fine+data*.14+rimEdge);
    if(kind==10){
      c+=ice*(.3*band(v-.5,.002)+.3*band(u-.5,.002));
      if(layer==1){c=mix(ice,white,diff)*(.61+.43*sweep);A=1.;}
      if(layer==2){c=ice*.61+white*(.65*diff+spec);A=1.;}
    }
 }else if(kind==2){
    float orbit=.32+.52*band(v-.5,.012);
    c=voidInk+blue*(.09+.27*rim+.21*g+.21*h)+ice*(.14*diff+.21*g*h+orbit*.26);
    A=clamp(.33+.13*diff+.41*sweep+.13*rim,.0,1.);
    if(layer==2){c=mix(ice,white,sweep);A=.54+.38*sweep;}
 }else if(kind==3){
    float line=grid(11.*v+.5,.031);
    float tracks=grid(144.*u+2.7*v-.46*t,.10);
    float travel=exp(-3.6*abs(u-f));
    float metal=.19+.58*v;
    c=mix(blue*.54,ice*.55,metal)*(.31+.75*diff)+blue*spec+ice*(line*.41+.14*g);
    c+=white*(.38*pow(rim,2.)+.31*spec+.24*tracks+.29*travel*line);
    if(layer==1)c=(n>.5?ice:white)*(.73+.35*sweep);
    A=.84+.16*rim;
 }else if(kind==4){
    float contour=grid(14.*v+.5,.014),cage=grid(70.*u+.5,.017);
    float pulse=grid(u*7.-.39*q,.074)*(.32+.28*hit);
    float across=grid(log(max(.02,length(P.xy)))*5.1-.54*t,.014);
    float radius=length(W.xy);
    float fall=exp(-.97*radius);
    float flash=pow(.5+.5*cos(13.*v+T*u*7.-3.7*t),4.);
    float stem=grid(17.*(u+.005*sin(17.*v))-.57*t,.025);
    float steps=grid(104.*u+7.*v+t*.35,.063);
    c=voidInk+blue*(.04+.16*diff+.25*rim+.12*cage)+mix(ice,white,n)*(.34*contour+.11*across+pulse*contour+.15*sweep);
    A=.48+.43*sat(.53*rim+.18*across+contour+.48*cage);
    c+=ice*fall*(.21+.27*flash+.41*stem+.092*steps);
    c+=white*(.71*fall*(steps+flash)*stem+.32*pulse*across);
    c+=blue*(.15*flash+.071*steps);
    if(v<.008||v>.992){c=.94*ice;A=.86;}
 }else if(kind==5){
    float panel=grid(48.*u+.5,.022);
    float thread=grid(7.*v+.5,.074);
    float lightWave=pow(.5+.5*cos(13.*u-5.8*t),4.);
    c=mix(blue,ice,n*.5)*(.19+.53*diff+.24*thread+.13*lightWave);
    c+=white*(.18*panel+.81*spec+.33*rim+.21*lightWave*thread);A=.87;
 }else if(kind==6){
    float r=length(P.xy);
    float rip=grid(.5/max(.112,r)-q*.84,.049);
    float spiral=grid(51.*u+2.3*log(r+.11),.029);
    float poles=exp(-3.75*abs(r-.214));
    float negative=step(.5,u);
    float code=H(floor(uv*vec2(37.,31.)));
    if(x>.024&&code<.71*x)discard;
    c=voidInk+mix(blue,ice,.5+.5*sin(T*u))*(.17*diff+.36*rip+.46*spiral+.18*h+.25*poles);
    c+=white*(.15*shine+.31*sweep+.24*rim)+x*ice*(.28+.51*code);
    A=.48+.34*sat(g+h+spiral+poles);
 }else if(kind==7){
    float b=abs(v-.5);
    float crossline=grid(v*28.+.5,.019),stitch=grid(69.*u+.5,.025);
    float pulse=grid(P.y*4.81-q*.93,.014);
    float ripple=.43+.6*cos(9.*P.y+2.*t);
    float trace=grid(u*6.+.37*q,.033);
    float plane=band(aux,.005);
    if(x==1.){
       float limit=.49*cos(q*1.59);
       if(aux>limit+.018)discard;
       plane=band(aux-limit,.009);
    }
    if(x==2.&&aux>.81*(1.-f)+.013)discard;
    float glow=.25*crossline+.19*stitch+.22*rim+.15*pulse+.28*trace*crossline;
    if(light==1){
       c=mix(vec3(.61,.872,1.),vec3(.097,.525,.88),.46*diff+.17);
       c=mix(c,voidInk,sat(.86*stitch+.81*crossline+.52*pulse+.64*rim));
       c=mix(c,vec3(.02,.29,.59),sat(plane));
       A=.39+.49*sat(.54*rim+.9*crossline+.89*stitch+plane);
    }else{
       c=voidInk+blue*(.12+.24*diff)+ice*(glow+.11*ripple)+white*(.31*spec+.11*rim+.6*plane);
       A=(.4+.47*sat(glow*2.+plane))*(x==3.?.69:1.);
    }
    if(layer==1){c=light==1?vec3(.012,.114,.46):ice*.78+white*.27;A=.99;}
 }else if(kind==8){
    if(layer==0){
       vec3 star=normalize(vec3(-cos(T*x),.43*sin(T*x),.03));
       float day=dot(star,normalize(W)),terminator=smoothstep(-.08,.03,day);
       float basalt=noise(P.xy*9.+P.z*3.)*.43+noise(P.xy*21.+P.z*5.)*.21+noise(P.xy*52.)*.18+.16*noise(P.zx*95.);
       vec3 regolith=mix(vec3(.127,.41,.71),vec3(.864,.974,1.),smoothstep(.27,.66,basalt));
       c=mix(voidInk+blue*(.023+.061*basalt),regolith*(.26+.67*max(.0,day)),terminator);
       c+=ice*(.081*(g+h)+.36*rim)+vec3(.3,.74,.98)*band(day,.007);
       A=1.;
    }else if(layer==1){
       float dotp=grid(120.*u+.5,.12);
       c=mix(blue,ice,mod(n,2.))*(.54+.77*dotp)+white*(.19*diff+.35*rim);A=.98;
    }else{
       c=n<.5?mix(ice,white,diff):blue*(.43+.75*diff)+ice*.23;
       c+=rim*ice*.44;A=1.;
    }
 }else if(kind==9){
    float node=exp(-55.*abs(aux));
    float iso=grid(aux*3.5+.5,.019);
    c=voidInk+blue*(.051+.22*diff+.23*(g+h)+.24*iso)+ice*(.61*node+.12*rim+.24*spec);
    A=.69+.25*sat(iso+node);
 }else{
    if(layer==1){c=mix(ice,white,sweep)*(.48+.22*rim+.28*diff);A=.9;}
    else{c=voidInk+.15*blue+.24*ice*rim+.51*blue*(g+h)+.14*ice*diff;A=.74;}
 }
 if(kind==7&&light==0&&layer==0&&cloud==0)A*=.78;
 if(kind==6)A*=intensity;
 A=clamp(A,0.,1.);
 frag=vec4(c*A,A);
}
