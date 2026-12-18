"""Instanced cel pass for Blender meshes, then depth-aware grading and wet pavement."""
from pathlib import Path
from math import sin, cos, radians
from functools import lru_cache
import numpy as np
import moderngl as gl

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
    if(v.z < -9.3 && v.z > -11.0) v.y += min(.94,.012*v.x*v.x);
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
void main(){
    vec3 q=normalize(N);
    float f=dot(q,vec3(-.59,.53,.61));
    vec3 stepColor=f<.04?color*vec3(.56,.55,.70):f>.88?color*1.065:color;
    if(q.z<.29 && q.x<-.20 && f>.02)stepColor=mix(color,vec3(1.,.72,.43),.64);
    vec3 col=mix(color,stepColor,toon);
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
    if(texture(depth,v).r>.606 && texture(depth,v).r<.641){
        float beam=pow(abs(sin(v.x*16.+sin(t)*.47+v.y*.83)),25.);
        col+=vec3(.12,.17,.29)*beam;
        col+=.05*hash(floor(v*vec2(740.,410.)));
    }
    if(blur>.01 && layer.a>.99 && texture(depth,v).r>.55){
        vec2 k=blur*vec2(.0024,.004);
        vec3 sum=col*2.;
        for(int i=0;i<8;i++){
            float a=float(i)*2.4;
            vec4 hit=texture(img,v+k*vec2(cos(a),sin(a))*sqrt(float(i)));
            sum+=mix(col,hit.rgb,hit.a);
        }
        col=sum*.1;
    }
    if(v.y<water){
        float ly=water-v.y;
        vec2 q=vec2(v.x,water+ly);
        q.x+=.012*sin(ly*240.+t*1.9)*ly+hash(vec2(floor(v.y*620.),1.))*.007;
        q.y+=.004*sin(v.y*510.);
        vec3 r=texture(img,q).rgb;
        col=mix(col,r*vec3(.78,.67,.91),.78-ly);
        col+=.042*hash(vec2(floor(v.x*45.),floor(v.y*570.)));
    }
    float d=length((v-glow.xy)*vec2(1.78,1.));
    col+=vec3(1.,.47,.079)*glow.z*exp(-d*15.);
    col+=vec3(1.,.93,.63)*glow.z*exp(-d*67.);
    if(fx>0.){
        float streak=pow(hash(vec2(floor(atan(p.y,p.x)*210.),floor(t*20.))),14.);
        col+=fx*pow(length(p),3.)*streak;
    }
    col=col*(1.075-.35*dot(p,p))+.016*(hash(uv*281.)-.5);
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
                self.add(key,geo)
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
