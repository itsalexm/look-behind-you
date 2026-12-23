"""Shared by every scene: easing, baked keyframes, fog, glass word tokens, frame loop. Args after --: <name> <first> <last> <step> <scale%> <samples>"""
from lib import *
F0,F1,FS,PCT,SPP=[int(x) for x in ARG[1:6]]; FPS=24/{"b":1.05,"c":1.05,"d":1.15,"e":1.12,"f":1.08,"g":1.10}.get(NAME[0],1.); V=Vector; UPV=V((0,0,1))
def ss(a,b,x): t=max(0.,min(1.,(x-a)/(b-a))) if b!=a else float(x>=b); return t*t*(3-2*t)
def s5(a,b,x): t=max(0.,min(1.,(x-a)/(b-a))); return t*t*t*(t*(6*t-15)+10)
def mixv(a,b,k): return tuple(p+(q-p)*k for p,q in zip(a,b)) if hasattr(a,"__len__") else a+(b-a)*k
class Keys:
    """Smooth curve through (time, value) keys, no overshoot (monotone cubic)."""
    def __init__(s,k):
        s.t=np.array([a for a,_ in k],float); s.v=np.array([np.atleast_1d(np.array(b,float)) for _,b in k]); s.one=not hasattr(k[0][1],"__len__"); h=np.diff(s.t)[:,None]; d=np.diff(s.v,axis=0)/h; m=np.zeros_like(s.v); m[1:-1]=np.where(d[:-1]*d[1:]>0,2*d[:-1]*d[1:]/np.where(d[:-1]+d[1:]==0,1,d[:-1]+d[1:]),0); m[0]=d[0]; m[-1]=d[-1]; s.m=m
    def __call__(s,x):
        i=int(np.clip(np.searchsorted(s.t,x)-1,0,len(s.t)-2)); h=s.t[i+1]-s.t[i]; u=float(np.clip((x-s.t[i])/h,0,1)); r=(2*u**3-3*u*u+1)*s.v[i]+(u**3-2*u*u+u)*h*s.m[i]+(-2*u**3+3*u*u)*s.v[i+1]+(u**3-u*u)*h*s.m[i+1]; return float(r[0]) if s.one else tuple(r)
def nz(t,s=0,f=.3): return math.sin(t*f*6.283+s*1.7)*.5+math.sin(t*f*2.31*6.283+s*4.1)*.3+math.sin(t*f*4.7*6.283+s*2.9)*.2
def frames(): return range(F0,F1+1,FS)
def span(): return range(max(0,F0-1),F1+2)
def linear(ad):
    a=ad.action if ad else None
    if a:
        for l in a.layers:
            for st in l.strips:
                for b in st.channelbags:
                    for f in b.fcurves:
                        for k in f.keyframe_points: k.interpolation="LINEAR"
def move(o,f):
    """f(t)->matrix, baked on every frame so motion blur is right."""
    o.rotation_mode="QUATERNION"; last=None
    for fr in span():
        M=f(fr/FPS); l,q,s=M.decompose()
        if last is not None and q.dot(last)<0: q.negate()
        last=q; o.location,o.rotation_quaternion,o.scale=l,q,s; [o.keyframe_insert(p,frame=fr) for p in("location","rotation_quaternion","scale")]
    linear(o.animation_data)
def vary(owner,path,f,ad=None):
    for fr in span(): setattr(owner,path,f(fr/FPS)); owner.keyframe_insert(path,frame=fr)
    linear((ad or owner.id_data).animation_data)
def look(p,to,roll=0.,up=UPV):
    p,to=V(p),V(to); z=(p-to).normalized(); x=up.cross(z); x=x.normalized() if x.length>1e-5 else V((1,0,0)); y=z.cross(x); return T_(p)@Matrix((x,y,z)).transposed().to_4x4()@rot(roll,"Z")
def shootcam(f,lens=24,focus=None,stop=None,clip=(.01,4000)):
    ca=bpy.data.cameras.new("cam"); o=link(bpy.data.objects.new("cam",ca)); bpy.context.scene.camera=o; ca.clip_start,ca.clip_end=clip; move(o,f)
    if callable(lens): vary(ca,"lens",lens)
    else: ca.lens=lens
    if focus is not None:
        ca.dof.use_dof=True; ca.dof.aperture_fstop=stop or 2.8
        vary(ca.dof,"focus_distance",focus,ca) if callable(focus) else setattr(ca.dof,"focus_distance",focus)
    return o
def val(m,f,name="v"):
    """An animated number inside a material."""
    n=m.n("Value"); vary(n.outputs[0],"default_value",f,m.t); return n.outputs[0]
def fogall(k,lo,hi,skip=(),only=None,power=1.,z0=-.2,z1=.6,start=0.):
    """Distance haze done in the shaders: no volume noise, and it matches the sky exactly. lo and hi are the haze colors looking down and up."""
    def haze(t):
        N=t.nodes.new; L=t.links.new; g=N("ShaderNodeNewGeometry"); sp=N("ShaderNodeSeparateXYZ"); L(g.outputs["Incoming"],sp.inputs[0]); mr=N("ShaderNodeMapRange"); mr.interpolation_type="SMOOTHSTEP"; L(sp.outputs[2],mr.inputs[0]); mr.inputs[1].default_value=-z0; mr.inputs[2].default_value=-z1; mx=N("ShaderNodeMix"); mx.data_type="RGBA"; L(mr.outputs[0],mx.inputs[0]); mx.inputs[6].default_value=lin(lo); mx.inputs[7].default_value=lin(hi); return mx.outputs[2]
    for m in bpy.data.materials:
        if not m.use_nodes or m.name.split(".")[0] in skip or (only and m.name.split(".")[0] not in only): continue
        t=m.node_tree; ou=next((n for n in t.nodes if n.type=="OUTPUT_MATERIAL"),None)
        if not ou or not ou.inputs[0].links: continue
        src=ou.inputs[0].links[0].from_socket; N=t.nodes.new; L=t.links.new; cd=N("ShaderNodeCameraData"); lp=N("ShaderNodeLightPath"); a=N("ShaderNodeMath"); a.operation="MULTIPLY_ADD"; L(cd.outputs["View Distance"],a.inputs[0]); a.inputs[1].default_value=-k; a.inputs[2].default_value=k*start; mn=N("ShaderNodeMath"); mn.operation="MINIMUM"; L(a.outputs[0],mn.inputs[0]); mn.inputs[1].default_value=0; e=N("ShaderNodeMath"); e.operation="EXPONENT"; L(mn.outputs[0],e.inputs[0]); o=N("ShaderNodeMath"); o.operation="SUBTRACT"; o.inputs[0].default_value=1; L(e.outputs[0],o.inputs[1]); q=N("ShaderNodeMath"); q.operation="MULTIPLY"; L(o.outputs[0],q.inputs[0]); L(lp.outputs["Is Camera Ray"],q.inputs[1]); em=N("ShaderNodeEmission"); L(haze(t),em.inputs[0]); mx=N("ShaderNodeMixShader"); L(q.outputs[0],mx.inputs[0]); L(src,mx.inputs[1]); L(em.outputs[0],mx.inputs[2]); L(mx.outputs[0],ou.inputs[0])
    W=bpy.context.scene.world.node_tree; bg=next(n for n in W.nodes if n.type=="BACKGROUND"); tc=W.nodes.new("ShaderNodeTexCoord"); sp=W.nodes.new("ShaderNodeSeparateXYZ"); W.links.new(tc.outputs["Generated"],sp.inputs[0]); mr=W.nodes.new("ShaderNodeMapRange"); mr.interpolation_type="SMOOTHSTEP"; W.links.new(sp.outputs[2],mr.inputs[0]); mr.inputs[1].default_value=z0; mr.inputs[2].default_value=z1; mx=W.nodes.new("ShaderNodeMix"); mx.data_type="RGBA"; W.links.new(mr.outputs[0],mx.inputs[0]); mx.inputs[6].default_value=lin(lo); mx.inputs[7].default_value=lin(hi); W.links.new(mx.outputs[2],bg.inputs[0]); bg.inputs[1].default_value=1.
FONTS={}
def words(body,size,m,font="serif",depth=0.,align="CENTER",bev=0.,res=6):
    """Text as a mesh in the xz plane, facing -y, centered on the origin (letters sit on z=0 minus half the x-height)."""
    if font not in FONTS: FONTS[font]=bpy.data.fonts.load(os.path.join(HERE,"fonts",font+".ttf"))
    c=bpy.data.curves.new("t","FONT"); c.body=body; c.font=FONTS[font]; c.size=size; c.align_x=align; c.extrude=depth; c.bevel_depth=bev; c.resolution_u=res; o=link(bpy.data.objects.new("t",c)); bpy.context.view_layer.update(); me=bpy.data.meshes.new_from_object(o.evaluated_get(bpy.context.evaluated_depsgraph_get())); bpy.data.objects.remove(o); me.transform(rot(90,"X")@T_((0,-size*.24,0))); me.materials.clear(); me.materials.append(m); return me
def join(objs,name):
    bpy.ops.object.select_all(action="DESELECT"); [o.select_set(True) for o in objs]; bpy.context.view_layer.objects.active=objs[0]; bpy.ops.object.join(); objs[0].name=name; return objs[0]
TOK=["what","happens","when","I","press","send"]; WARM="ffe2c4"; CLAY="d97757"
def glass(name="glass",col="fff3e6",rough=.03,ior=1.45,glow=0.,gc=CLAY):
    """Clear block glass whose rim lights up."""
    m=Mat(name,col,rough,Transmission_Weight=1.,IOR=ior); lw=m.n("LayerWeight",Blend=.35).outputs["Facing"]; m.set(Emission_Color=gc,Emission_Strength=m.math("MULTIPLY",m.math("POWER",lw,3.),glow)); return m
def token(word,h=1.,gl=None,ink=None,strength=7.):
    """A glass brick with its word glowing inside. Returns (brick, text, width)."""
    ink=ink or glow_("ink",WARM,strength); me=words(word,h*.62,ink,"serif",h*.02); xs=[v.co.x for v in me.vertices]; w=max(xs)-min(xs)+h*.55; w=max(w,h*.9); b=box((0,0,0),(w,h*.42,h),h*.10,gl or glass(glow=1.2).m,None,6); t=link(bpy.data.objects.new("word",me)); return b,t,w
def glow_(n,c,k): return glow(n,c,k)
def reel(N):
    sc=bpy.context.scene; r=sc.render; r.fps=24; r.use_motion_blur=True; r.motion_blur_shutter=.5; r.use_persistent_data=True; r.image_settings.file_format="JPEG"; r.image_settings.quality=97; d=os.path.join(OUT,NAME); os.makedirs(d,exist_ok=True); sc.frame_start,sc.frame_end=0,N
    for f in frames():
        p=os.path.join(d,f"{f:05d}.jpg")
        if os.path.exists(p): continue
        t=time.time(); sc.frame_set(f); r.filepath=p; bpy.ops.render.render(write_still=True); say("frame",f,round(time.time()-t,1),"s")
# ---------- landscape helpers ----------
def vnoise(x,y,seed=0):
    r=np.random.default_rng(seed).random((256,256)); xi,yi=np.floor(x).astype(int),np.floor(y).astype(int); u,v=x-xi,y-yi; u,v=u*u*(3-2*u),v*v*(3-2*v); g=lambda a,b:r[a&255,b&255]; return (g(xi,yi)*(1-u)+g(xi+1,yi)*u)*(1-v)+(g(xi,yi+1)*(1-u)+g(xi+1,yi+1)*u)*v
def fbm(x,y,o=5,seed=0,ridge=False):
    a,s,n=0.,1.,0.
    for i in range(o): q=vnoise(x*2**i+i*17.3,y*2**i+i*9.1,seed+i); a=a+s*(1-np.abs(2*q-1) if ridge else q); n+=s; s*=.5
    return a/n
def gridmesh(name,xs,ys,Z,m):
    nx,ny=len(xs),len(ys); X,Y=np.meshgrid(xs,ys,indexing="ij"); V_=np.stack([X,Y,Z],-1).reshape(-1,3); i=np.arange((nx-1)*ny).reshape(nx-1,ny)[:,:-1].ravel(); F=np.stack([i,i+ny,i+ny+1,i+1],1); me=bpy.data.meshes.new(name); me.vertices.add(len(V_)); me.vertices.foreach_set("co",V_.astype(np.float32).ravel()); me.loops.add(F.size); me.loops.foreach_set("vertex_index",F.ravel().astype(np.int32)); me.polygons.add(len(F)); me.polygons.foreach_set("loop_start",np.arange(0,F.size,4,dtype=np.int32)); me.polygons.foreach_set("use_smooth",[True]*len(F)); me.materials.append(m); me.update(); me.validate(); return link(bpy.data.objects.new(name,me))
def rockmesh(seed,m,sub=5,amp=.42,flat=.7):
    import bmesh
    b=bmesh.new(); bmesh.ops.create_icosphere(b,subdivisions=sub,radius=1.); me=bpy.data.meshes.new("rock"); b.to_mesh(me); b.free(); c=np.empty(len(me.vertices)*3); me.vertices.foreach_get("co",c); c=c.reshape(-1,3); k=seed*13.7
    d=fbm(c[:,0]*1.1+k,c[:,1]*1.1+c[:,2]*1.7+k,6,seed,True)*amp*1.6+fbm(c[:,2]*2.3+k,c[:,0]*2.1-c[:,1]+k,5,seed+9)*amp; c*=(1-amp+d)[:,None]
    for j in range(5): n=unit(np.random.default_rng(seed*7+j).normal(size=3)); h=c@n; lim=.62+.1*(j%3); c-=np.maximum(h-lim,0)[:,None]*n*.88
    c[:,2]*=flat; me.vertices.foreach_set("co",c.ravel()); me.polygons.foreach_set("use_smooth",[True]*len(me.polygons)); me.materials.append(m); me.update(); return me
def putm(me,M,name="i"): o=link(bpy.data.objects.new(name,me)); o.matrix_world=M; return o
class Pile:
    """Collects boxes and cylinders into one mesh, by material."""
    def __init__(s): s.V=[];s.F=[];s.I=[];s.M=[];s.C=[]
    def mi(s,m):
        if m not in s.M: s.M.append(m)
        return s.M.index(m)
    def box(s,c,d,m,col=0.,ch=0.):
        k=len(s.V); h=[q/2 for q in d]
        if ch:
            for z,e in((-h[2],0),(h[2]-ch,0),(h[2],ch)): s.V+=[(c[0]+a*(h[0]-e),c[1]+b*(h[1]-e),c[2]+z) for a,b in((-1,-1),(1,-1),(1,1),(-1,1))]
            f=[(3,2,1,0),(8,9,10,11)]+[(j*4+i,j*4+(i+1)%4,j*4+4+(i+1)%4,j*4+4+i) for j in range(2) for i in range(4)]; n=12
        else: s.V+=[(c[0]+a*h[0],c[1]+b*h[1],c[2]+e*h[2]) for a in(-1,1) for b in(-1,1) for e in(-1,1)]; f=[(0,1,3,2),(4,6,7,5),(0,4,5,1),(2,3,7,6),(0,2,6,4),(1,5,7,3)]; n=8
        s.F+=[tuple(k+i for i in q) for q in f]; s.I+=[s.mi(m)]*len(f); s.C+=[col]*n
    def rod(s,a,b,r,m,n=10,col=0.,cap=True):
        a,b=V(a),V(b); q=(b-a).to_track_quat("Z","Y").to_matrix(); k=len(s.V)
        for p in(a,b): s.V+=[tuple(p+q@V((r*math.cos(t),r*math.sin(t),0))) for t in(2*math.pi*i/n for i in range(n))]
        f=[(i,(i+1)%n,n+(i+1)%n,n+i) for i in range(n)]+([tuple(range(n))[::-1],tuple(range(n,2*n))] if cap else []); s.F+=[tuple(k+i for i in w) for w in f]; s.I+=[s.mi(m)]*len(f); s.C+=[col]*(2*n)
    def hose(s,P,r,m,n=7,col=0.):
        P=np.asarray(P,float); T=unit(np.gradient(P,axis=0)); u=np.cross(T,[.13,.21,.97]); u=unit(u); v=np.cross(T,u); k=len(s.V); a=2*math.pi*np.arange(n)/n
        for p,uu,vv in zip(P,u,v): s.V+=[tuple(p+r*(math.cos(q)*uu+math.sin(q)*vv)) for q in a]
        f=[(k+j*n+i,k+j*n+(i+1)%n,k+(j+1)*n+(i+1)%n,k+(j+1)*n+i) for j in range(len(P)-1) for i in range(n)]; s.F+=f; s.I+=[s.mi(m)]*len(f); s.C+=[col]*(len(P)*n)
    def mesh(s,name):
        me=bpy.data.meshes.new(name); me.from_pydata(s.V,[],s.F); [me.materials.append(m) for m in s.M]; me.polygons.foreach_set("material_index",s.I); me.attributes.new("c","FLOAT","POINT").data.foreach_set("value",s.C); me.polygons.foreach_set("use_smooth",[True]*len(s.F)); me.update(); me.set_sharp_from_angle(angle=R(35)); return me
def boxes(C,S,m,name="boxes",**attrs):
    """Many boxes as one mesh: centers (n,3), sizes (n,3), attributes per box."""
    C,S=np.asarray(C,np.float32),np.asarray(S,np.float32); n=len(C); u=np.array([(a,b,c) for a in(-.5,.5) for b in(-.5,.5) for c in(-.5,.5)],np.float32); V_=(u[None]*S[:,None]+C[:,None]).reshape(-1,3); f=np.array([(0,1,3,2),(4,6,7,5),(0,4,5,1),(2,3,7,6),(0,2,6,4),(1,5,7,3)]); F=(f[None]+np.arange(n)[:,None,None]*8).reshape(-1,4)
    me=bpy.data.meshes.new(name); me.vertices.add(len(V_)); me.vertices.foreach_set("co",V_.ravel()); me.loops.add(F.size); me.loops.foreach_set("vertex_index",F.ravel().astype(np.int32)); me.polygons.add(len(F)); me.polygons.foreach_set("loop_start",np.arange(0,F.size,4,dtype=np.int32)); me.materials.append(m)
    for k,v in attrs.items():
        v=np.asarray(v,np.float32); col=v.ndim==2; me.attributes.new(k,"FLOAT_COLOR" if col else "FLOAT","POINT").data.foreach_set("color" if col else "value",np.repeat(np.concatenate([v,np.ones((n,1),np.float32)],1) if col else v,8,0).ravel())
    me.update(); me.validate(); return link(bpy.data.objects.new(name,me))
def noglint(l): l.visible_glossy=False; l.visible_transmission=False; return l
