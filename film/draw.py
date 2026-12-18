"""Instanced cel pass for Blender meshes, then depth-aware grading and wet pavement."""
from pathlib import Path
from math import sin, cos, radians
from functools import lru_cache
import numpy as np
import moderngl as gl
from materials import redress

here=Path(__file__).resolve().parent

@lru_cache(None)
def rgb(c):
    return tuple(int(c[i:i+2],16)/255 for i in [0,2,4])

def T(x=0,y=0,z=0):
    return np.array(((1.,0,0,x),(0,1.,0,y),(0,0,1.,z),(0,0,0,1.)))
def S(x,y=None,z=None):
    return np.diag([x,x if y is None else y,x if z is None else z,1.])
def R(a):
    s,c=sin(radians(a)),cos(radians(a))
    return np.array(((c,-s,0,0),(s,c,0,0),(0,0,1.,0),(0,0,0,1.)))
def Y(a):
    s,c=sin(radians(a)),cos(radians(a))
    return np.array(((c,0,s,0),(0,1.,0,0),(-s,0,c,0),(0,0,0,1.)))
def X(a):
    s,c=sin(radians(a)),cos(radians(a))
    return np.array(((1.,0,0,0),(0,c,-s,0),(0,s,c,0),(0,0,0,1.)))
I=T()
class Frame:
    def __init__(self,f):
        self.f=f
        self.items={}
        self.cam=I
        self.sky=('191837','6067A4')
        self.water=0.
        self.flash=0.
        self.blur=0.
        self.glow=(.5,.5,0.)
        self.fx=0.
        self.lens=(0.,14.,0.,0.)
        self.room=(0.,4.,4.,0.)
    def mesh(self,key,m,c='FFFFFF',line=0.,shade=1.):
        self.items.setdefault(key,[]).append((*m[:3].ravel(),*rgb(c),line,shade))
    def shape(self,k,m,x,y,z,w,h,d,c,line=0.,a=0.,shade=1.):
        q=m@T(x,y,z)
        if a: q=q@R(a)
        self.mesh(k,q@S(w,h,d),c,line,shade)
    def box(self,m,x,y,z,w,h,d,c,a=0.,lit=0.):
        self.shape('box',m,x,y,z,w,h,d,c,0.,a,lit)
    def text(self,m,word,x,y,z,w,h,c='FFEDBF',a=0.):
        self.shape('txt'+word,m,x,y,z,w,h,.01,c,0.,a,0.)
    def ball(self,m,x,y,z,w,h,d,c,line=0.,a=0.,lit=1.):
        self.shape('orb',m,x,y,z,w,h,d,c,line,a,lit)

VS="""#version 330
in vec3 p,n,base;
in float pen;
in vec4 r0,r1,r2,style;
in float lit;
uniform mat4 camera;
uniform int outline;
out vec3 N;
out vec3 color;
flat out float toon;
void main(){
    mat4 m=camera*transpose(mat4(r0,r1,r2,vec4(0,0,0,1)));
    vec4 v=m*vec4(p,1);
    if(lit==6.) v.z=-23.;
    N=normalize(mat3(m)*n+vec3(0.00001));
    float line=style.w<0?pen*length(m[0].xyz):style.w*length(m[0].xyz);
    if(outline==1){
        if(line==0.0){gl_Position=vec4(-2,-2,0,1);return;}
        v.xyz+=N*min(.12,line);
        v.z-=.4*line;
    }
    color=base*style.rgb;
    toon=lit;
    gl_Position=vec4(v.x/8.,v.y/4.5,-v.z*.025,1.);
}"""
FS="""#version 330
in vec3 N;
in vec3 color;
flat in float toon;
uniform int outline;
out vec4 frag;
float rand2(vec2 k){return fract(sin(dot(k,vec2(12.9898,78.233)))*43758.5453);}
uniform vec4 lens;
uniform vec4 room;
uniform vec2 pixel;
const float PI=3.141592653;
vec3 dome(vec2 p){
    // Perspective rays, camera yaw and bank. The wall is a cylinder of radius 19.
    vec2 t=p-vec2(0.,lens.x);
    float a=lens.z; vec2 v=mat2(cos(a),-sin(a),sin(a),cos(a))*t;
    float z=sqrt(lens.y*lens.y+v.x*v.x);
    float x=atan(v.x,lens.y)*19.+lens.w;
    float h=v.y*19./z;
    float rect=fract(x*.125);
    float band=(h-.32)/3.38;
    float yy=fract(band);
    float shine=.095*pow(abs(sin(x*.58+1.1)),22.);
    vec3 c=vec3(.082,.084,.19);
    if(h<0.){
        float r=-h;
        float d=1./(.47+r*.204);
        float X=x*d;
        float scuff=rand2(floor(vec2(X*15.,d*1223.)));
        float light=.087*pow(abs(cos(x*.357)),8.);
        c=mix(vec3(.16,.174,.262),vec3(.32,.45,.682),.65+.35*sin(x*.42));
        c+=vec3(.77,.832,1.)*(light+.089*scuff+.071*sin(4.*d));
        float stripe = abs(length(vec2(X,d*13.-13.))-7.3);
        if(stripe<.076)c+=vec3(.346,.386,.425);
        c+=.033*rand2(floor(vec2(x*29.,r*62.)));
        c*=.65+.316*smoothstep(.0,.68,r);
        if(r<.125)c=mod(x*3.+r*4.,2.)<1.?vec3(.86,.755,.715):vec3(.448,.31,.329);
        if(abs(r-.3)<.015)c+=.23;
        if(abs(length(vec2(p.x-room.x,(v.y+room.y)*room.z))-4.2)<.031)c+=vec3(.203,.182,.16);
        return c;
    }
    if(h<.32){
        c=mix(vec3(.101,.084,.147),vec3(.22,.22,.34),sin(h*9.)*.36);
        if(h<.035)c+=vec3(.12,.16,.16);
        return c;
    }
    if(band<3.){
        if(yy<.15){
            c=mix(vec3(.18,.09,.23),vec3(.63,.13,.207),smoothstep(.19,.32,rect));
            if(rect>.49)c=vec3(.12,.212,.46);
            if(abs(rect-.49)<.012 || abs(rect-.04)<.01)c+=vec3(.25,.3,.32);
            if(yy<.013||yy>.136)c=vec3(.57,.586,.706);
            if(rect>.68 && rect<.916 && abs(yy-.075)<.019 && fract(rect*108.)>.2)c+=.393;
        }else if (yy>.88){
            c=vec3(.134,.108,.194);
            if(fract(x*2.27)>.12 && yy<.976 && yy>.898)
                c=mix(vec3(.213,.235,.359),vec3(.72,.468,.308),rand2(vec2(floor(x*2.27),floor(band))));
        }else{
            // Distant seats, spectators, aisles, highlights and reflected floodlights.
            vec2 rows=vec2(x*7.3,h*9.2);
            rows.x+=.37*floor(rows.y);
            vec2 j=floor(rows);
            vec2 p0=fract(rows)-.5;
            float f=rand2(j);
            vec3 shirt=mix(vec3(.152,.145,.308),vec3(.227,.347,.615),fract(f*15.));
            if(f>.825) shirt=vec3(.53,.21,.263);
            if(f<.067) shirt=vec3(.653,.59,.68);
            c=mix(vec3(.119,.108,.22),shirt,smoothstep(.56,.16,length(p0)));
            if(length(p0-vec2(.0,.13))<.149)c+=vec3(.27,.216,.19);
            if(fract(f*163.)>.98)c+=.36;
            if(rect<.021)c*=.48;
        }
        return c+vec3(.8,.97,1.4)*shine;
    }
    float g=band-3.;
    if(g<1.22){
        c=mix(vec3(.088,.098,.227),vec3(.229,.238,.393),g*.47);
        if(abs(fract(x*.266)-.5)<.013)c+=.22;
        if(g>1.117 && fract(x*3.5)>.1)c=vec3(.881,.93,1.);
        c+=vec3(.41,.58,.884)*exp(-abs(g-1.185)*11.);
    }else{
        if(rand2(floor(p*25.))>.998)c+=.452;
        c+=vec3(.12,.192,.27)*exp(-abs(g-1.21)*6.);
    }
    return c;
}
void main(){
    vec2 pt=(gl_FragCoord.xy*pixel-vec2(.5))*vec2(16.,9.);
    if(toon==6.){frag=vec4(dome(pt),1);return;}
    vec3 q=normalize(N);
    float f=dot(q,vec3(-.59,.53,.61));
    vec3 stepColor=f<.015?color*vec3(.591,.594,.71):f>.927?color*1.066:color;
    if(q.z<.18 && q.x<-.20 && f>.02)stepColor=mix(color,vec3(1.,.73,.465),.42);
    vec3 col=mix(color,stepColor,min(toon,1.));
    if(toon==2.){
        float ref=sin(pt.x*7.-pt.y*2.31);
        col=color*(.785+.25*smoothstep(.08,.2,ref)+.198*mod(pt.y,1.));
        col+=.105*vec3(1.,.62,.38)*pow(abs(sin(pt.x*2.+.4*pt.y)),7.);
    }
    if(toon==3.){
        vec2 w=pt*vec2(2.,19.);
        float rain=rand2(floor(w))+.53*rand2(floor(w*3.1));
        col=mix(color,vec3(.089,.078,.147),.24*rain);
    }
    if(outline==1)col=vec3(.087,.055,.146);
    frag=vec4(col,1.);
}"""
QUAD="""#version 330
out vec2 uv;
void main(){
    uv=vec2((gl_VertexID<<1)&2,gl_VertexID&2);
    gl_Position=vec4(uv*2.-1.,0,1);
}"""
POST="""#version 330
uniform sampler2D img;
uniform sampler2D depth;
uniform vec3 top,bot,glow;
uniform float flash,water,blur,t,fx;
in vec2 uv;
out vec4 frag;
float hash(vec2 p){return fract(sin(dot(p,vec2(17.42,74.03)))*43177.41);}
void main(){
    vec2 v=vec2(uv.x,1.-uv.y);
    vec2 p=v-.5;
    vec4 layer=texture(img,v);
    vec3 col=mix(mix(bot,top,v.y),layer.rgb,layer.a);
    if(texture(depth,v).r>.774){
        float beam=pow(abs(sin(v.x*16.+sin(t)*.47+v.y*.83)),25.);
        col+=vec3(.038,.052,.113)*beam;
        col+=.024*hash(floor(v*vec2(740.,410.)));
    }
    if(blur>.01 && layer.a>.99 && texture(depth,v).r>.55 && texture(depth,v).r<.77){
        vec2 k=blur*vec2(.0024,.004);
        vec3 sum=col*2.;
        for(int i=0;i<8;i++){
            float a=float(i)*2.4;
            vec4 hit=texture(img,v+k*vec2(cos(a),sin(a))*sqrt(float(i)));
            sum+=mix(col,hit.rgb,hit.a);
        }
        col=sum*.1;
    }
    if(v.y<water && texture(depth,v).r>.534){
        float ly=water-v.y;
        vec2 q=vec2(v.x,water+ly);
        q.x+=.012*sin(ly*240.+t*1.9)*ly+hash(vec2(floor(v.y*620.),1.))*.007;
        q.y+=.004*sin(v.y*510.);
        vec3 r=texture(img,q).rgb;
        float ripple=hash(floor(v*vec2(97.,356.)));
        col=mix(col,r*vec3(.737,.73,.981),.84-ly-.31*ripple);
        col+=vec3(.136,.11,.107)*pow(ripple,14.);
        col+=.042*hash(vec2(floor(v.x*45.),floor(v.y*570.)));
    }
    float d=length((v-glow.xy)*vec2(1.78,1.));
    col+=(glow.z>0.?vec3(1.,.47,.079):vec3(.263,.587,1.))*abs(glow.z)*exp(-d*15.);
    col+=vec3(1.,.93,.973)*abs(glow.z)*exp(-d*67.);
    if(fx>0.){
        float streak=pow(hash(vec2(floor(atan(p.y,p.x)*210.),floor(t*20.))),14.);
        col+=fx*pow(length(p),3.)*streak;
    }
    vec2 px=1./vec2(textureSize(img,0));
    vec3 aa=vec3(0.);
    for(int i=0;i<4;i++){
        vec2 off=vec2(i%2==0?-.61:.61,i<2?-.61:.61);
        aa+=texture(img,v+px*off).rgb;
    }
    if(v.y>=water && layer.a>.999 && texture(depth,v).r<.774)col=col*.68+aa*.08;
    col=col*(1.034-.278*dot(p,p))+.017*(hash(uv*281.)-.5);
    float frame=floor(t*30.+.5);
    // Light is graded by shot. Keep black line work on characters intact.
    float bg=smoothstep(.495,.575,texture(depth,v).r);
    if(frame<475.)col=(col-.31)*1.08+vec3(.305,.3,.33);
    if(frame>=475.&&frame<676.)col+=vec3(.078,.079,.081)*(.4+.6*bg);
    if(frame>=676.&&frame<840.)col+=vec3(.018,.03,.056)*(.5+.5*bg);
    if(frame>=1122.&&frame<1156.)col+=vec3(.124,.017,.035)*(.4+.6*bg);
    if(frame>=1156.&&frame<1205.)col+=vec3(.045,.01,.032);
    if(frame>=1205.) {
        vec3 warmth=vec3(.139,.094,.066);
        if(frame>=1263.&&frame<1290.)warmth=vec3(.103,.059,.051);
        if(frame>=1377.&&frame<1414.)warmth=vec3(.065,.032,.051);
        if(frame>=1499.&&frame<1599.)warmth=vec3(.071,.056,.072);
        if(frame>=1641.&&frame<1687.)warmth=vec3(.04,.05,.066);
        col+=warmth*(.29+.84*bg)*smoothstep(.04,.22,max(col.r,col.g));
    }
    if(frame==940.){
        vec2 d=(v-vec2(.567,.514))*vec2(1.78,1.);
        float ray=pow(hash(vec2(floor(atan(d.y,d.x)*32.),3.)),6.);
        float value=dot(col,vec3(.23,.64,.13));
        float bgOnly=step(.517,texture(depth,v).r);
        float tone=max(max(step(.416,value),1.-step(.209,v.y))*bgOnly,1.-step(.179+.213*ray,length(d)));
        col=mix(vec3(.043,.024,.101),vec3(1.,.939,.76),tone);
    }
    frag=vec4(mix(col,vec3(1.,.95,.84),flash),1.);
}"""

class Screen:
    def __init__(self,w,h):
        ctx=gl.create_standalone_context(backend='egl')
        self.ctx=ctx
        self.prog=ctx.program(vertex_shader=VS,fragment_shader=FS)
        self.post=ctx.program(vertex_shader=QUAD,fragment_shader=POST)
        self.quad=ctx.vertex_array(self.post,[])
        self.parts={}
        with np.load(here/'meshes.npz') as data:
            for key,geo in data.items():
                self.add(key,redress(key,geo))
        self.prog['pixel']=(1./w,1./h)
        self.t=ctx.texture((w,h),4)
        self.d=ctx.depth_texture((w,h))
        self.d.compare_func=''
        self.fb=ctx.framebuffer([self.t],self.d)
        self.out=ctx.simple_framebuffer((w,h))
        self.post['img']=0
        self.post['depth']=1
    def add(self,key,geo):
        buf=self.ctx.buffer(reserve=68*4096,dynamic=True)
        va=self.ctx.vertex_array(self.prog,[(self.ctx.buffer(geo.astype('f')),'3f 3f 3f 1f','p','n','base','pen'),
                          (buf,'4f 4f 4f 4f 1f /i','r0','r1','r2','style','lit')])
        self.parts[key]=(buf,va)
    def render(self,s):
        self.prog['lens']=s.lens
        self.prog['room']=s.room
        self.fb.use()
        self.ctx.enable(gl.DEPTH_TEST)
        self.fb.clear(0.,0.,0.,0.)
        self.prog['camera'].write(s.cam.T.astype('f').tobytes())
        for key,items in s.items.items():
            buf,va=self.parts[key]
            buf.write(np.asarray(items,dtype='f').tobytes())
            self.prog['outline']=0
            va.render(instances=len(items))
            if any(it[-2] for it in items):
                self.prog['outline']=1
                self.ctx.cull_face='front'
                self.ctx.enable(gl.CULL_FACE)
                va.render(instances=len(items))
                self.ctx.disable(gl.CULL_FACE)
        self.out.use()
        self.ctx.disable(gl.DEPTH_TEST)
        self.t.use(0)
        self.d.use(1)
        for k,v in dict(top=rgb(s.sky[0]),bot=rgb(s.sky[1]),glow=s.glow,
                        flash=s.flash,water=s.water,blur=s.blur,t=s.f/30.,fx=s.fx).items():
            self.post[k]=v
        self.quad.render(vertices=3)
        return self.out.read(components=3)
