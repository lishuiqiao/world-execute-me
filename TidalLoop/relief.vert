#version 330
uniform int kind;
uniform ivec2 dims;
uniform vec4 cam; // yaw, elevation, scale, perspective
uniform vec2 pivot;
uniform vec4 state; // seconds, primary motion, secondary, envelope
out vec3 world;
out vec2 st;
out float distanceToEye;
out float pulse;
const float PI=3.14159265;
void main(){
    ivec2 ij=ivec2(gl_VertexID%dims.x,gl_VertexID/dims.x);
    st=2.*vec2(ij)/vec2(dims-1)-1.;
    float t=state.x, a=state.y, b=state.z;
    float x=st.x*1.82,y=st.y*.95,z=0.;
    pulse=1.;
    if(kind==1){
        y*=a;
        z=.4*sin(4.8*x-3.6*t+.84)*cos(3.1*y);
    } else if(kind==2){
        // Spiral approach to a finite limit. Both strip width and pitch vanish.
        float theta=(st.x+1.)*PI*4.5;
        float v=exp(-theta*.116), ang=theta+t*1.65;
        float r=v*(1.05+.365*st.y);
        x=r*cos(ang);y=r*sin(ang);
        z=.89-1.69*v+v*.21*st.y;
        pulse=.65+.32*cos(theta*.55-4.*t);
    } else if(kind==3){
        float s=5.65*x-t*4.45;
        y*=.68;
        float i=sin(s+1.3*y);
        z=.49*mix(mix(i,abs(i),a),2./PI,b);
        pulse=.48+.48*cos(3.2*s);
    } else if(kind==4){
        // Synchronized moves: a pair of displaced sources on a reduced water table.
        vec2 q=vec2(x,y);
        float r=length(q-vec2(a,0.)),l=length(q+vec2(a,0.));
        z=.192*(cos(15.*r-7.4*t)/sqrt(1.+r)+cos(15.*l-7.4*t)/sqrt(1.+l));
        pulse=abs(z)*3.1;
    } else if(kind==5){
        // Coordinates of one decaying radial wave packet with a delayed reflection.
        float r=length(vec2(x,y));
        float h=r-.39*t;
        z=.32*exp(-2.4*h*h)*cos(h*19.)-.14*exp(-1.1*pow(abs(h+.86),2.))*cos(h*11.);
        pulse=exp(-1.7*h*h);
    } else {
        float phase=6.7*x-4.0*t;
        float packet=exp(-1.84*(x-b)*(x-b));
        float amp=(.17+.37*packet)*a;
        y=amp*st.y*cos(phase); z=amp*st.y*sin(phase);
        pulse=packet;
    }
    world=vec3(x,y,z);
    float h=x*cos(cam.x)-y*sin(cam.x),forward=x*sin(cam.x)+y*cos(cam.x);
    float v=forward*sin(cam.y)-z*cos(cam.y);
    float depth=forward*cos(cam.y)+z*sin(cam.y);
    distanceToEye=1.-cam.w*depth;
    gl_Position=vec4((pivot/vec2(960.,540.)-1.)*distanceToEye+cam.z*vec2(h,v)/vec2(960.,540.),-.12*depth,distanceToEye);
}
