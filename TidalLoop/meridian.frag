#version 330
// Orthographic depth of a tilted circle, in the whale's camera coordinates.
// The geometry and the plane share the z scale in sounding.vert. A dissolving
// surface may still have depth even while transmitting most of the light.
in vec2 uv;
uniform sampler2D paint,whale,surfaceZ;
uniform vec2 axis,slope;
out vec4 color;
void main(){
    ivec2 xy=ivec2(gl_FragCoord.xy);
    vec4 ink=texelFetch(paint,xy,0).bgra;
    vec4 body=texelFetch(whale,xy,0);
    if(ink.a<.001){color=body;return;}
    vec2 d=uv*vec2(1920.,1080.)-axis;
    float z=dot(d,slope);
    float surface=(.5-texelFetch(surfaceZ,xy,0).r)/.00067;
    float nearer=smoothstep(-1.5,1.5,surface-z);
    float density=smoothstep(.04,.82,body.a);
    ink*=1.-nearer*density;
    color=ink+body*(1.-ink.a);
}
