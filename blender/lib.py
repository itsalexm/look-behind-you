"""Shared tools: node shorthand, meshes, sculpting with distance fields, fur, render setup. 1 unit = 10 cm."""
import bpy, sys, math, random, time, traceback, os
import numpy as np
from mathutils import Vector, Matrix, Euler
from mathutils.kdtree import KDTree
ARG=sys.argv[sys.argv.index("--")+1:]; NAME=ARG[0]; HERE=os.path.dirname(os.path.abspath(__file__)); OUT=os.path.join(HERE,"out"); T0=time.time()
LOG=open(os.path.join(OUT,NAME+".log"),"w")
def say(*a): print(*a,file=LOG,flush=True)
rng=np.random.default_rng(7); random.seed(7); R=math.radians; T_=Matrix.Translation
def rot(a,ax): return Matrix.Rotation(R(a),4,ax)
def lin(h):
    if not isinstance(h,str): return tuple(h) if len(h)==4 else tuple(h)+(1,)
    c=[int(h[i:i+2],16)/255 for i in(0,2,4)]; return tuple(x/12.92 if x<=.04045 else((x+.055)/1.055)**2.4 for x in c)+(1,)
# ---------- nodes ----------
class Mat:
    """m=Mat('x'); m.noise(scale) etc. return sockets; m.p is the Principled node."""
    def __init__(s,name,col="808080",rough=.5,**k):
        s.m=bpy.data.materials.new(name); s.m.use_nodes=True; s.t=s.m.node_tree; s.p=next(n for n in s.t.nodes if n.type=="BSDF_PRINCIPLED"); s.out=next(n for n in s.t.nodes if n.type=="OUTPUT_MATERIAL"); s.set(Base_Color=col,Roughness=rough,**k)
    def put(s,i,v):
        if isinstance(v,bpy.types.NodeSocket): s.t.links.new(v,i)
        elif isinstance(v,str): i.default_value=lin(v)
        elif isinstance(v,(tuple,list)) and i.type=="RGBA": i.default_value=lin(v)
        else: i.default_value=v
    def set(s,**k):
        for a,v in k.items(): s.put(s.p.inputs[a.replace("_"," ")],v)
        return s
    def n(s,ty,props={},**k):
        q=s.t.nodes.new("ShaderNode"+ty)
        for a,v in props.items(): setattr(q,a,v)
        for a,v in k.items(): s.put(q.inputs[int(a[1:]) if a[0]=="i" and a[1:].isdigit() else a.replace("_"," ")],v)
        return q
    def co(s,k="Object"): return s.n("TexCoord").outputs[k]
    def attr(s,name,out="Fac"): return s.n("Attribute",{"attribute_name":name}).outputs[out]
    def math(s,op,a,b=0.,c=0.): return s.n("Math",{"operation":op},i0=a,i1=b,i2=c).outputs[0]
    def scale(s,v,k,off=None):
        q=s.n("Mapping"); s.put(q.inputs["Vector"],v); q.inputs["Scale"].default_value=k
        if off is not None: s.put(q.inputs["Location"],off)
        return q.outputs[0]
    def noise(s,v,sc,d=5,rough=.55,dist=0.,out=0): return s.n("TexNoise",Vector=v,Scale=sc,Detail=d,Roughness=rough,Distortion=dist).outputs[out]
    def vor(s,v,sc,out="Distance",f="F1",rnd=1.): return s.n("TexVoronoi",{"feature":f},Vector=v,Scale=sc,Randomness=rnd).outputs[out]
    def ramp(s,f,*st):
        q=s.n("ValToRGB"); e=q.color_ramp.elements; e[0].position,e[0].color=st[0][0],lin(st[0][1]); e[1].position,e[1].color=st[-1][0],lin(st[-1][1])
        for p,c in st[1:-1]: e.new(p).color=lin(c)
        s.put(q.inputs[0],f); return q.outputs[0]
    def rng(s,f,a,b,c,d): return s.n("MapRange",i0=f,i1=a,i2=b,i3=c,i4=d).outputs[0]
    def mix(s,f,a,b,mode="MIX"): return s.n("Mix",{"data_type":"RGBA","blend_type":mode},i0=f,i6=a,i7=b).outputs[2]
    def bump(s,h,dist=.01,st=1.,normal=None):
        q=s.n("Bump",Height=h,Distance=dist,Strength=st)
        if normal is not None: s.put(q.inputs["Normal"],normal)
        return q.outputs[0]
def glow(name,h,k):
    m=Mat(name,"000000",.6); m.set(Emission_Color=h,Emission_Strength=k,Specular_IOR_Level=0.); return m.m
# ---------- meshes ----------
def link(o): bpy.context.scene.collection.objects.link(o); return o
def obj(name,V,F,mats=(),fm=None,smooth=False,at=None,**attrs):
    me=bpy.data.meshes.new(name); me.from_pydata([tuple(v) for v in V],[],F); [me.materials.append(m) for m in mats]
    if fm is not None: me.polygons.foreach_set("material_index",fm)
    if smooth: me.polygons.foreach_set("use_smooth",[True]*len(me.polygons))
    for a,v in attrs.items(): me.attributes.new(a,"FLOAT","FACE").data.foreach_set("value",v)
    me.update(); o=link(bpy.data.objects.new(name,me))
    if at is not None: o.matrix_world=at
    return o
def inst(src,M):
    o=bpy.data.objects.new(src.name,src.data); link(o); o.matrix_world=M; return o
def bake(o):
    bpy.context.view_layer.update(); me=bpy.data.meshes.new_from_object(o.evaluated_get(bpy.context.evaluated_depsgraph_get())); o.modifiers.clear(); o.data=me; return o
def smooth(o,ang=None):
    o.data.polygons.foreach_set("use_smooth",[True]*len(o.data.polygons))
    if ang: o.data.set_sharp_from_angle(angle=R(ang))
    return o
def box(c,s,r,m,M=None,seg=4):
    h=[x/2 for x in s]; o=obj("box",[(sx*h[0],sy*h[1],sz*h[2]) for sx in(-1,1) for sy in(-1,1) for sz in(-1,1)],[(0,1,3,2),(4,6,7,5),(0,4,5,1),(2,3,7,6),(0,2,6,4),(1,5,7,3)],[m])
    if r: b=o.modifiers.new("b","BEVEL"); b.width=r; b.segments=seg; b.limit_method="NONE"; b.harden_normals=False; bake(o)
    o.data.transform((M or Matrix())@T_(c)); return smooth(o,40)
def lathe(pr,m,n=64,M=None,mats=None,ang=35):
    V=[(r*math.cos(t),r*math.sin(t),z) for r,z in pr for t in(2*math.pi*i/n for i in range(n))]; F=[(j*n+i,j*n+(i+1)%n,(j+1)*n+(i+1)%n,(j+1)*n+i) for j in range(len(pr)-1) for i in range(n)]
    o=obj("lathe",V,F,mats or [m]); me=o.data; import bmesh; b=bmesh.new(); b.from_mesh(me); bmesh.ops.remove_doubles(b,verts=b.verts,dist=1e-5); bmesh.ops.recalc_face_normals(b,faces=b.faces); b.to_mesh(me); b.free()
    if M is not None: me.transform(M)
    return smooth(o,ang)
def aim(a,b): a,b=Vector(a),Vector(b); return T_(a)@(b-a).to_track_quat("Z","Y").to_matrix().to_4x4()
def cyl(a,b,r,m,n=40,bev=0,r2=None):
    L=(Vector(b)-Vector(a)).length; r2=r if r2 is None else r2; e=min(bev,r*.9)
    return lathe([(0,0),(r-e,0),(r-e*.3,e*.3),(r,e),(r2,L-e),(r2-e*.3,L-e*.3),(r2-e,L),(0,L)] if e else [(0,0),(r,0),(r2,L),(0,L)],m,n,aim(a,b))
def tube(pts,r,m,res=8,cyc=False,poly=False):
    c=bpy.data.curves.new("tube","CURVE"); c.dimensions="3D"; c.bevel_depth=1.; c.bevel_resolution=res//2; s=c.splines.new("POLY"); s.points.add(len(pts)-1); s.use_cyclic_u=cyc
    for i,p in enumerate(pts): s.points[i].co=(*p,1); s.points[i].radius=r[i] if hasattr(r,"__len__") else r
    s.use_smooth=True; c.materials.append(m); c.use_fill_caps=True; return link(bpy.data.objects.new("tube",c))
def spline(P,n):
    """Catmull-Rom through the points."""
    P=[np.array(p,float) for p in P]; Q=[2*P[0]-P[1]]+P+[2*P[-1]-P[-2]]; o=[]
    for i in range(n):
        u=i/(n-1)*(len(P)-1); k=min(int(u),len(P)-2); t=u-k; a,b,c,d=Q[k:k+4]; o.append(.5*(2*b+(c-a)*t+(2*a-5*b+4*c-d)*t*t+(3*b-a-3*c+d)*t**3))
    return np.array(o)
def lamp(kind,at,to,energy,col,size=1.,**k):
    k_=not k.pop('nohaze',False)
    l=bpy.data.lights.new(kind,kind); l.energy=energy; l.color=lin(col)[:3]
    if kind=="AREA": l.size=size
    elif kind!="SUN": l.shadow_soft_size=size
    [setattr(l,a,v) for a,v in k.items()]; o=link(bpy.data.objects.new(kind,l)); o.location=at; o.rotation_euler=(Vector(to)-Vector(at)).to_track_quat("-Z","Y").to_euler(); o.visible_camera=False; o.visible_volume_scatter=k_; return o
# ---------- sculpting with distance fields ----------
class Sdf:
    def __init__(s,lo,hi,h):
        s.h=h; s.lo=np.array(lo,float); n=np.ceil((np.array(hi)-s.lo)/h).astype(int)+1; ax=[s.lo[i]+h*np.arange(n[i]) for i in range(3)]; s.P=np.stack(np.meshgrid(*ax,indexing="ij"),-1).astype(np.float32); s.d=np.full(s.P.shape[:3],9.,np.float32)
    def ell(s,c,r,M=None):
        q=s.P-np.array(c,np.float32); q=q@np.array(M.to_3x3(),np.float32) if M is not None else q; r=np.array(r,np.float32); a=np.linalg.norm(q/r,axis=-1); b=np.linalg.norm(q/(r*r),axis=-1); return a*(a-1)/np.maximum(b,1e-6)
    def cap(s,a,b,ra,rb=None):
        a,b=np.array(a,np.float32),np.array(b,np.float32); rb=ra if rb is None else rb; e=b-a; t=np.clip(((s.P-a)@e)/max(e@e,1e-9),0,1); return np.linalg.norm(s.P-a-t[...,None]*e,axis=-1)-(ra+(rb-ra)*t)
    def add(s,d,k=.02):
        h=np.clip(.5+.5*(d-s.d)/k,0,1); s.d=d*(1-h)+s.d*h-k*h*(1-h); return s
    def cut(s,d,k=.01):
        h=np.clip(.5-.5*(s.d+d)/k,0,1); s.d=s.d*(1-h)-d*h+k*h*(1-h); return s
    def chain(s,pts,rs,k=.01):
        for i in range(len(pts)-1): s.add(s.cap(pts[i],pts[i+1],rs[i],rs[i+1]),k)
        return s
    def mesh(s,name,m,M=None):
        import openvdb as vdb
        g=vdb.FloatGrid(1.); g.copyFromArray(np.clip(s.d,-4*s.h,4*s.h)); v,t,q=g.convertToPolygons(isovalue=0.,adaptivity=0.); v=np.asarray(v)*s.h+s.lo; o=obj(name,v,[tuple(int(i) for i in f[::-1]) for f in q]+[tuple(int(i) for i in f[::-1]) for f in t],[m],smooth=True)
        c,_,t=surf(o); vol=np.einsum('ij,ij->i',c[t[:,0]],np.cross(c[t[:,1]],c[t[:,2]])).sum()
        if vol<0: o.data.flip_normals()
        o.data.update()
        if M is not None: o.data.transform(M)
        return o
# ---------- fur ----------
def surf(o):
    me=o.data; me.calc_loop_triangles(); nv=len(me.vertices); co=np.empty(nv*3); me.vertices.foreach_get("co",co); co=co.reshape(-1,3); no=np.empty(nv*3); me.vertices.foreach_get("normal",no); no=no.reshape(-1,3); tr=np.empty(len(me.loop_triangles)*3,int); me.loop_triangles.foreach_get("vertices",tr); return co,no,tr.reshape(-1,3)
def sample(S,n,w=None):
    co,no,tr=S; ar=np.linalg.norm(np.cross(co[tr[:,1]]-co[tr[:,0]],co[tr[:,2]]-co[tr[:,0]]),axis=1)
    if w is not None: ar=ar*np.maximum(w(co[tr].mean(1)),0)
    i=rng.choice(len(tr),n,p=ar/ar.sum()); u,v=rng.random(n),rng.random(n); f=u+v>1; u[f],v[f]=1-u[f],1-v[f]; w_=np.stack([1-u-v,u,v],1)[:,:,None]; p=(co[tr[i]]*w_).sum(1); q=(no[tr[i]]*w_).sum(1); return p,unit(q)
def unit(v): return v/np.maximum(np.linalg.norm(v,axis=-1,keepdims=True),1e-9)
def wob(q,s): return np.stack([np.sin(q@np.array(a)*s+b) for a,b in(((1.3,2.1,.7),0),((-1.7,.6,1.9),2),((.4,-1.2,2.3),4))],1)
def hairmat(name,rough=.35,radial=.5,dark=.45,coat=0.,mel=None):
    m=bpy.data.materials.new(name); m.use_nodes=True; t=m.node_tree; t.nodes.clear(); N=t.nodes.new; K=t.links.new; o=N("ShaderNodeOutputMaterial"); h=N("ShaderNodeBsdfHairPrincipled"); h.parametrization="COLOR"; h.inputs["Roughness"].default_value=rough; h.inputs["Radial Roughness"].default_value=radial
    if "Random Roughness" in h.inputs: h.inputs["Random Roughness"].default_value=.2
    if "Coat" in h.inputs: h.inputs["Coat"].default_value=coat
    a=N("ShaderNodeAttribute"); a.attribute_name="col"; i=N("ShaderNodeHairInfo"); r=N("ShaderNodeMapRange"); r.inputs[1].default_value=.15; r.inputs[2].default_value=.75; r.inputs[3].default_value=dark; r.inputs[4].default_value=1.; K(i.outputs["Intercept"],r.inputs[0]); v=N("ShaderNodeVectorMath"); v.operation="SCALE"; K(a.outputs["Color"],v.inputs[0]); K(r.outputs[0],v.inputs["Scale"]); K(v.outputs[0],h.inputs["Color"]); K(h.outputs[0],o.inputs[0]); return m
def fur(o,n,length,comb,col,m,rad=.0012,lift=.5,droop=.2,jit=.15,clump=.45,guides=None,K=6,where=None,wave=.25,M=None,name="fur"):
    """length/where/col: f(p)->array. comb(p,n)->direction the coat lies in. lift 0 = flat, 1 = straight out."""
    S=surf(o); p,nn=sample(S,n,where); g=guides or max(300,n//45); gp,gn=sample(S,g,where); kd=KDTree(g); [kd.insert(q,i) for i,q in enumerate(gp)]; kd.balance(); gi=np.array([kd.find(q)[1] for q in p])
    def dirs(q,k): c=comb(q,k)+wob(q,9)*wave*.5+wob(q,27)*wave*.4; c=unit(c-(c*k).sum(1,keepdims=True)*k); return unit(c*(1-lift)+k*lift)
    L=length(p)*(.7+.5*rng.random(n)); GL=length(gp); d=unit(dirs(p,nn)+rng.normal(0,jit,(n,3))); tip=gp+dirs(gp,gn)*GL[:,None]*1.02; P=np.empty((n,K,3))
    for k in range(K):
        t=k/(K-1); q=p-nn*.002+d*(L*t)[:,None]; q[:,2]-=L*droop*t*t; P[:,k]=q+(tip[gi]+(p-gp[gi])*.35-q)*clump*t**1.5
    c=np.asarray(col(p)); c=c*(.86+.28*rng.random((n,1))); hc=bpy.data.hair_curves.new(name); hc.add_curves([K]*n); X=P.reshape(-1,3)
    if M is not None: W=np.array(M); X=X@W[:3,:3].T+W[:3,3]
    hc.attributes["position"].data.foreach_set("vector",X.astype(np.float32).ravel()) if "position" in hc.attributes else hc.position_data.foreach_set("vector",X.astype(np.float32).ravel())
    t=np.tile(np.linspace(0,1,K),n); (hc.attributes.get("radius") or hc.attributes.new("radius","FLOAT","POINT")).data.foreach_set("value",(rad*(1-.88*t**1.4)).astype(np.float32))
    hc.attributes.new("col","FLOAT_COLOR","CURVE").data.foreach_set("color",np.concatenate([np.clip(c,.001,.98),np.ones((n,1))],1).astype(np.float32).ravel()); hc.materials.append(m); return link(bpy.data.objects.new(name,hc))
def strands(P,r,col,m,name="whiskers"):
    """Loose hairs from explicit points, P: (n,K,3)."""
    n,K,_=P.shape; hc=bpy.data.hair_curves.new(name); hc.add_curves([K]*n); X=P.reshape(-1,3).astype(np.float32).ravel(); hc.attributes["position"].data.foreach_set("vector",X) if "position" in hc.attributes else hc.position_data.foreach_set("vector",X)
    t=np.tile(np.linspace(0,1,K),n); (hc.attributes.get("radius") or hc.attributes.new("radius","FLOAT","POINT")).data.foreach_set("value",(r*(1-.9*t)).astype(np.float32)); hc.attributes.new("col","FLOAT_COLOR","CURVE").data.foreach_set("color",np.tile(np.array([*col,1],np.float32),n)); hc.materials.append(m); return link(bpy.data.objects.new(name,hc))
# ---------- render ----------
def gpu(pr):
    """First kind of graphics card that Blender can use here."""
    for ty in("OPTIX","CUDA","HIP","METAL","ONEAPI"):
        try: pr.compute_device_type=ty; pr.get_devices()
        except TypeError: continue
        on=[d for d in pr.devices if d.type==ty]
        if on: [setattr(d,"use",d in on) for d in pr.devices]; say("rendering on",ty); return True
    say("no graphics card found, rendering on the processor"); return False
def start(w=1920,h=1080,pct=50,spp=96,exposure=0.,look="AgX - Medium High Contrast",world="05070c",wk=1.):
    bpy.ops.wm.read_factory_settings(use_empty=True); sc=bpy.context.scene; W=bpy.data.worlds.new("w"); sc.world=W; W.use_nodes=True; t=W.node_tree; bg=next((n for n in t.nodes if n.type=="BACKGROUND"),None) or t.nodes.new("ShaderNodeBackground"); ou=next((n for n in t.nodes if n.type=="OUTPUT_WORLD"),None) or t.nodes.new("ShaderNodeOutputWorld"); t.links.new(bg.outputs[0],ou.inputs[0]); bg.inputs[0].default_value=lin(world); bg.inputs[1].default_value=wk
    r=sc.render; r.engine="CYCLES"; pr=bpy.context.preferences.addons["cycles"].preferences; c=sc.cycles; c.device="GPU" if gpu(pr) else "CPU"; c.samples=spp; c.use_adaptive_sampling=True; c.adaptive_threshold=.012; c.use_denoising=True; c.denoiser="OPENIMAGEDENOISE"
    try: c.denoising_use_gpu=True
    except Exception: pass
    c.max_bounces=12; c.diffuse_bounces=5; c.glossy_bounces=6; c.transmission_bounces=10; c.transparent_max_bounces=16; c.sample_clamp_indirect=6; c.sample_clamp_direct=0; c.caustics_reflective=False; c.caustics_refractive=False; c.blur_glossy=.5
    r.resolution_x,r.resolution_y,r.resolution_percentage=(w*4//3,h*4//3,100) if pct==133 else (w,h,pct); r.image_settings.file_format="PNG"; sc.view_settings.view_transform="AgX"; sc.view_settings.exposure=exposure
    try: sc.view_settings.look=look
    except Exception as x: say("look",x)
    return sc
def camera(loc,at,lens=24,focus=None,stop=4.,roll=0.):
    ca=bpy.data.cameras.new("cam"); o=link(bpy.data.objects.new("cam",ca)); bpy.context.scene.camera=o; o.matrix_world=T_(loc)@(Vector(at)-Vector(loc)).to_track_quat("-Z","Y").to_matrix().to_4x4()@rot(roll,"Z"); ca.lens=lens; ca.clip_start=.004; ca.clip_end=500
    if focus is not None: ca.dof.use_dof=True; ca.dof.aperture_fstop=stop; ca.dof.focus_distance=(Vector(focus)-Vector(loc)).dot(o.matrix_world.to_3x3()@Vector((0,0,-1))) if hasattr(focus,"__len__") else focus
    return o
def bloom(st=.35,size=.6,th=1.2):
    """Soft halo round the lights, like a real lens."""
    sc=bpy.context.scene
    try:
        t=bpy.data.node_groups.new("comp","CompositorNodeTree"); sc.compositing_node_group=t; t.interface.new_socket("Image",in_out="OUTPUT",socket_type="NodeSocketColor"); a=t.nodes.new("CompositorNodeRLayers"); g=t.nodes.new("CompositorNodeGlare"); o=t.nodes.new("NodeGroupOutput"); i=g.inputs; i["Type"].default_value="Bloom"; i["Threshold"].default_value=th; i["Strength"].default_value=st; i["Size"].default_value=size; t.links.new(a.outputs["Image"],i["Image"]); t.links.new(g.outputs["Image"],o.inputs[0]); sc.render.use_compositing=True
    except Exception: say("bloom",traceback.format_exc()[-400:])
def shoot(suffix=""):
    t=time.time(); bpy.context.scene.render.filepath=os.path.join(OUT,NAME+suffix+".png"); bpy.ops.render.render(write_still=True); say("rendered",suffix,round(time.time()-t,1),"s")
def main(f):
    try: f(); say("DONE",round(time.time()-T0,1))
    except Exception: say(traceback.format_exc()); say("FAILED")
    LOG.close()
