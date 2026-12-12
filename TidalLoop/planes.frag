#version 330
uniform sampler2D image;
out float value;
void main(){
    ivec2 pos=ivec2(gl_FragCoord.xy);
    ivec2 size=textureSize(image,0);
    const vec3 weights=vec3(.2126,.7152,.0722);
    if(pos.y<size.y){
        vec3 rgb=texelFetch(image,pos,0).rgb;
        value=(16.+219.*dot(rgb,weights))/255.;
    }else{
        int n=(pos.y-size.y)*size.x+pos.x;
        int plane=size.x*size.y/4;
        int j=n%plane;
        // Four source samples, exactly one bilinear tap at the centre.
        ivec2 block=ivec2(j%(size.x/2),j/(size.x/2))*2;
        vec3 rgb=textureLod(image,vec2(block+ivec2(1))/vec2(size),0.).rgb;
        float y=dot(rgb,weights);
        float chroma=n<plane?(rgb.b-y)/(2.*(1.-weights.b)):(rgb.r-y)/(2.*(1.-weights.r));
        value=(128.+224.*chroma)/255.;
    }
}
