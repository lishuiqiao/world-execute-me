#version 330
in vec3 P,N,world;
in vec2 uv;
in float fade,anim;
flat in int mat;
out vec4 frag;
uniform int mode,item,light;
uniform float hit,t,trans;
const vec3 ink=vec3(.008,.046,.189), sea=vec3(.027,.217,.64);
const vec3 sky=vec3(.035,.546,.983), cyan=vec3(.03,.897,1.);
const vec3 chalk=vec3(.84,.971,1.), indigo=vec3(.033,.071,.368);
float noise(vec2 p){
    vec3 q=fract(p.xyx*vec3(.1031,.11369,.13787));
    q+=dot(q,q.yzx+19.19);
    return fract((q.x+q.y)*q.z);
}
float grid(float x,float k){
    float s=fwidth(x);
    return (1.-smoothstep(k,k+max(.0001,.76*s),abs(fract(x)-.5)))*(1.-smoothstep(.29,.98,s));
}
float bell(float x,float k){return exp(-x*x*k);}
float film(float a,float b,float f){
    float w=max(.001,.54*fwidth(f));
    return smoothstep(a-w,b+w,f);
}
vec3 diffuse(vec3 base,vec3 n,float key){
    float fill=clamp(.51+.46*dot(n,normalize(vec3(.72,-.42,-.18))),.0,1.);
    return mix(ink*.83,base,.23+.8*key)+sky*.16*fill;
}
float panel(vec3 n,vec3 V,vec3 lightPos,vec2 widths){
    // The long rectangular source reflects along the actual lobe curvature.
    vec3 h=normalize(lightPos+V);
    vec3 x=normalize(cross(h,vec3(0.,1.,.14)));
    vec3 y=cross(h,x);
    vec2 delta=abs(vec2(dot(n,x),dot(n,y)))/widths;
    return exp(-dot(delta*delta,delta*delta))*smoothstep(.49,.91,dot(n,h));
}
vec3 produce(vec3 n,vec3 V,float rim,float key,float grain){
    bool fruit=mat==2;
    float a=uv.x*6.283185307;
    vec3 base=fruit?mix(sea,sky,.76):mix(indigo,sea,.31+.22*sin(4.*a+P.y));
    float shoulder=smoothstep(fruit?.51:.57,fruit?.79:.86,P.y);
    vec3 c=diffuse(base,n,key);
    float diffuseCloud=bell(n.y-.47,5.)*max(.0,-n.x*.57+n.z*.32);
    c+=mix(sky,cyan,.48)*(.052+.15*diffuseCloud)+.027*grain;
    vec3 L=normalize(vec3(-.61,.62,.64));
    vec3 H=normalize(V+L);
    float shin=max(0.,dot(n,H));
    vec2 wh=fruit?vec2(.19,.107):vec2(.069,.206);
    float gloss=panel(n,V,L,wh);
    float strip=panel(n,V,normalize(vec3(-.91,.41,.30)),wh*vec2(.27,.94));
    float flank=pow(max(0.,dot(n,normalize(V+vec3(.96,.42,-.13)))),fruit?26.:45.);
    c+=pow(shin,fruit?17.:28.)*vec3(.08,.267,.31)+.39*flank*sky;
    c+=chalk*(.36*gloss+.43*strip+.21*pow(shin,148.))*(.92+.14*grain);
    float glint=1.-smoothstep(.11,.46,gloss);
    c*=1.-.24*shoulder-.25*bell(length(P.xz),9.)*smoothstep(.32,.64,P.y);
    c+=pow(rim,2.5)*mix(sky,cyan,.49+.37*n.y)*.83;
    // Coarser meridians on the fruit, finer axial tracing on the eggplant.
    float cuts=fruit?36.:32.;
    float lon=grid(uv.x*cuts+.5,.008);
    float lat=grid(uv.y*(fruit?29.:33.)+.5,.0085);
    float sub=grid(uv.x*cuts*3.+.5,.007)*grid(uv.y*93.+.5,.075);
    float threads=grid(uv.y*133.-uv.x*4.+.35*sin(a*4.),.021);
    float scan=pow(.5+.5*cos(P.y*8.9+t*3.1),22.);
    c+=mix(sky,cyan,.61)*(.17*lat+.151*lon+.097*threads+.19*sub+.24*lat*scan)*(.31+.69*glint);
    c+=chalk*grid(uv.x*cuts+.5,.027)*grid(uv.y*29.+.5,.045)*.4;
    if(!fruit)c+=vec3(.05,.108,.15)*bell(sin(a*5.+P.y),12.)*(.28+.56*key);
    return c;
}
vec3 leaf(vec3 n,vec3 V,float rim,float key,float grain){
    vec3 c=diffuse(mix(sky,cyan,.57),n,key);
    if(mat==3){
        float rib=abs(cos(uv.x*6.283185));
        float ridge=grid(7.*uv.y-rib*1.34+.23*sin(uv.y*4.),.023);
        c=mix(c,sea,.30*ridge);
        c+=.32*cyan*pow(1.-rib,5.);
        c+=.22*chalk*smoothstep(.86,.98,rib);
        c+=.18*cyan*grid(uv.y*22.,.032);
        c*=.7+.28*smoothstep(.0,.3,uv.y);
        c+=.05*grain+.19*rim*sky;
    }else if(mat==12){
        c=mix(sky,vec3(.56,1.,1.),.54+.41*key);
    }else if(mat==13){
        float vein=pow(.5+.5*cos(uv.x*6.283185*float(item==1?7:6)),3.);
        c=diffuse(mix(sea,cyan,.48),n,key);
        c+=.14*cyan*vein+.23*sky*grid(uv.y*24.,.04)+.043*grain;
        c*=.6+.41*smoothstep(.01,.43,uv.y);
    }else if(mat==14){
        c=mix(sky,chalk,.54+.29*uv.y)+.19*cyan*grid(uv.y*3.2,.05);
        c=mix(c,sea,.65*smoothstep(.88,.99,uv.y));
    }else if(mat==15){
        float sparkle=pow(max(0.,dot(n,normalize(V+vec3(-.78,.59,.1)))),29.);
        float caustic=pow(max(0.,dot(n,normalize(vec3(.19,-.7,.77)))),6.);
        c=mix(indigo,sky,.37+.35*key)+1.17*chalk*sparkle+.86*cyan*caustic;
        c+=chalk*(.31*smoothstep(.61,.96,rim)+.36*smoothstep(.78,.99,uv.y));
    }
    return c;
}

// Hair markings are functions of undeformed 3D coordinates, not floating
// strips. All fine strokes survive the head joints, scattering and recall.
vec3 feline(vec3 n,vec3 V,float rim,float key,float grain){
    float x=abs(P.x+.21),y=P.y,z=P.z;
    vec3 coat=mix(vec3(.103,.357,.80),vec3(.212,.652,1.),smoothstep(-.38,.61,y+.35*z));
    vec3 tux=vec3(.079,.215,.515);
    float white=0.,band=0.,occlusion=1.;
    float front=smoothstep(.025,.313,z);
    float cheek=1.-smoothstep(.33,.407,x);
    float phase=60.*P.x+34.*y+27.*z;
    float hair=sin(phase)+.53*sin(1.57*phase+.61);
    float fuzz=hair*.003+.012*(grain-.5);
    // The bridge and whisker pads join below the nose. A light fur cap on
    // each lower cheek preserves the silhouette against the pale paper.
    if(mat==5){
        float high=.037+.191*exp(-5.2*x*x)+.06*bell(x,61.)-.28*max(0.,x-.23);
        white=(1.-film(high-.009,high+.01,y+fuzz))*front;
        float a=.137+.411*x*x;
        float stripe=abs(x-a+.015*sin(11.*y+2.46));
        float length0=.433+.101*smoothstep(.0,.225,x);
        float fade0=smoothstep(length0,.748,y);
        float s0=1.-film(.016,.029,x-.012*hair*fade0-.021*fade0);
        s0*=film(.492,.594,y);
        float s1=1.-film(.004,.026,stripe+.018-.045*fade0+fuzz);
        s1*=film(length0-.025,length0+.073,y);
        float s2=1.-film(.012,.031,abs(x-.297-.456*(y-.61)+fuzz)-.029*fade0);
        s2*=film(.551,.689,y);
        float brow=max(s0,max(s1,s2));
        // Fine outer forks form the characteristic M across the forehead.
        brow=max(brow, .82*(1.-film(.009,.02,abs(y-.462-1.06*abs(x-.093))))*(1.-film(.148,.172,x)));
        band=brow*front;
        for(int i=0;i<3;i++){
            float k=float(i);
            float u=clamp((x-.321-.016*k)*3.77,0.,1.);
            float v=y-.198-.115*k-u*.055-.023*sin(3.2*u+1.26*k);
            float width=(.031+.009*k)*sin(1.86*u);
            band=max(band,(1.-film(width*.44,width+.006,abs(v+fuzz)))*smoothstep(.08,.35,u));
        }
        band*=.87;
        float sock=bell(y-.21,134.)*bell(x-.308,56.);
        coat=mix(coat,sky,sock*.71);
        occlusion-=.31*bell(y-.141,435.)*bell(x,65.);
        occlusion-=.18*bell(y-.07,138.)*bell(x,158.);
    }else if(mat==4){
        float chest=(1.-film(.309,.34,x+fuzz-(.22+.17*hair*.12)*(y+.39)))*smoothstep(.105,.355,z);
        white=max(chest,.94*(1.-film(-.692,-.64,y+fuzz))*front*(1.-film(.34,.49,x)));
        float slope=2.21*P.x+.58*sin(4.*P.y);
        float wave=cos(24.*y+slope+3.*z+.9*sin(P.x*8.+3.*y));
        band=film(.42,.62,wave)*smoothstep(.348,.682,x)*.74;
        band*=1.-smoothstep(.56,.944,x+.22-.89*z)*.37;
        band=max(band,(1.-film(.0,.027,abs(y+.456+.162*(x-.53))-.023))*front*.79);
        occlusion-=.39*bell(y+.169,18.)*bell(x,2.8)*smoothstep(-.44,.17,z);
        occlusion-=.21*bell(y+.673,110.)*front;
        float leg=smoothstep(.167,.331,z)*(1.-smoothstep(-.54,-.29,y))*(1.-smoothstep(.31,.46,x));
        white=mix(white,.97,leg);
        occlusion-=.23*bell(x,82.)*leg;
        band+=.31*bell(y+.519+.25*(x-.22),1570.)*leg;
        coat=mix(coat,sky,.55);
    }else if(mat==6){
        white=.98;
        occlusion-=.24*smoothstep(.0,.88,1.-z);
        occlusion-=.33*(1.-smoothstep(-.895,-.806,y));
    }else if(mat==7){
        float s=sin(uv.x*6.283185);
        float inset=smoothstep(.6,.68,s)*smoothstep(.12,.32,uv.y)*(1.-film(.79,.88,uv.y));
        coat=mix(coat,vec3(.17,.46,.79),inset);
        coat+=.34*cyan*inset*pow(max(.0,s),6.)*smoothstep(.18,.83,uv.y);
        band=.57*(1.-film(.065,.13,abs(uv.y-.94)));
        white+=.65*bell(s-.62,78.)*smoothstep(.14,.42,uv.y)*(1.-film(.81,.89,uv.y));
        occlusion-=.3*bell(uv.y-.27,21.);
    }else if(mat==11){
        band=.9*film(.03,.23,cos(uv.y*37.699+.32*hair));
        white=film(.895,.915,uv.y+fuzz);
        coat=mix(coat,sky,.58);
    }else if(mat==17){
        white=.6;
    }else if(mat==18){
        white=.94;
    }
    coat=mix(coat,tux,band);
    coat=mix(coat,chalk,white*.98);
    vec3 c=diffuse(coat,n,.17+.83*key);
    float wash=.32*white+.035;
    c=mix(c,vec3(.76,.902,1.),wash);
    c+=.047*grain+.121*key*key*chalk+.31*pow(rim,1.59)*cyan;
    c*=occlusion;
    // A restrained drafting net with cross-stitch points follows the fur.
    float lon=grid(uv.x*(mat==11?14.:26.)+.5,.008);
    float lat=grid(uv.y*(mat==11?29.:16.)+.5,.008);
    float dash=grid(uv.x*107.+.5,.067)*grid(uv.y*48.+.5,.135);
    float sweep=pow(.5+.5*cos(P.y*11.-3.*t),12.);
    if(mat==4 || mat==5 || mat==6 || mat==11 || mat==7)
       c+=vec3(.169,.52,.765)*(.166*lon+.153*lat+.26*dash+.177*sweep*lat)*(1.-.6*white)*(1.-.6*band);
    if(mat==9)c=ink+.031*key*sky;
    if(mat==10)c=mix(ink,sea,.41*key)+.16*rim*sky;
    if(mat==19)c=mix(ink,sky,.27+.18*key);
    if(mat==8){
        c=diffuse(mix(indigo,sky,.36),n,key);
        c+=.74*chalk*pow(max(0.,dot(n,normalize(V+vec3(-.51,.931,.67)))),17.);
    }
    return c;
}

void main(){
    float a=trans*fade;
    if(mode==1){
        if(length(gl_PointCoord.xy-.5)>.51||fade<.025)discard;
        frag=light==1?vec4(.02,.32,.73,1.)*a:vec4(.6,.98,1.,1.)*a;
        return;
    }
    float grain=noise(floor((P.xy+P.z*.425)*96.78));
    float cut=.37*noise(floor((P.xy+P.z*.425)*61.78))+.41*clamp(.5+.43*P.y,0.,1.)+.22*noise(floor(P.zy*24.));
    if(anim>cut)discard;
    vec3 V=normalize(vec3(0.,0.,6.06)-world);
    vec3 n=dot(N,N)>.00001?normalize(N):V;
    if(dot(n,V)<0.)n=-n;
    float key=clamp(.13+.89*dot(normalize(vec3(-.51,.74,.51)),n),0.,1.);
    float rim=clamp(1.-abs(dot(n,V)),0.,1.);
    vec3 c;
    if(mat<=2)c=produce(n,V,rim,key,grain);
    else if(mat==3 || (mat>=12 && mat<=15))c=leaf(n,V,rim,key,grain);
    else c=feline(n,V,rim,key,grain);
    float edge=mat==1||mat==2?.84:.78;
    if(mat!=10&&mat!=12&&mat!=15)c=mix(c,ink,.84*smoothstep(edge,1.01,rim));
    if(anim>.02)c=mix(c,cyan,.92*(1.-smoothstep(.0,.051,cut-anim)));
    if(light==0)c=c*.925+vec3(.029,.111,.167)+.16*cyan*grid(uv.y*28.+.5,.02);
    frag=vec4(min(c,vec3(1.)),1.)*a;
}
