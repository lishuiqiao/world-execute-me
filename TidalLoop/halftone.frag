#version 330
uniform sampler2D letters;
flat in vec4 ink;
flat in float code,style,extent,spread;
out vec4 pigment;
void main(){
   vec2 p=vec2(gl_PointCoord.x,1.-gl_PointCoord.y)-.5;
   float cover=1.;
   if(style<.5){
      vec2 index=vec2(mod(code-32.,16.),floor((code-32.)/16.));
      vec2 uv=(index+.5+p*vec2(.795,.723))/vec2(16.,6.);
      float lod=clamp(log2(51./max(1.,extent))-.56,0.,3.);
      float alpha=textureLod(letters,uv,lod).r;
      cover=clamp(alpha*spread,0.,1.);
   }else{
      float edge=style==1.?max(abs(p.x),abs(p.y)):length(p);
      cover=smoothstep(-.56,.56,(.48-edge)*extent);
   }
   float a=cover*ink.a;
   pigment=vec4(ink.rgb*a,a);
}
