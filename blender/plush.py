"""The furry Claude: one soft body, clumped fur made of real strands, and glossy eyes. claude(size, strands) returns a (body, fur) mesh pair for every pose in KS."""
import bpy, math, random
import numpy as np
from mathutils import Vector, Matrix
rng=np.random.default_rng(7); random.seed(7); gz=lambda y:0.
def lin(h): c=[int(h[i:i+2],16)/255 for i in(0,2,4)]; return tuple(x/12.92 if x<=.04045 else((x+.055)/1.055)**2.4 for x in c)+(1,)
def mat(name,col,rough=.6,**k):
    m=bpy.data.materials.new(name); m.use_nodes=True; b=next(n for n in m.node_tree.nodes if n.type=="BSDF_PRINCIPLED")
    b.inputs["Base Color"].default_value=lin(col) if isinstance(col,str) else col; b.inputs["Roughness"].default_value=rough
    for a,v in k.items(): b.inputs[a.replace("_"," ")].default_value=v
    return m,b
def obj(name,verts,faces,mats=(),fm=None,smooth=False):
    me=bpy.data.meshes.new(name); me.from_pydata(verts,[],faces); [me.materials.append(m) for m in mats]
    if fm is not None: me.polygons.foreach_set("material_index",fm)
    if smooth: me.polygons.foreach_set("use_smooth",[True]*len(me.polygons))
    me.update(); o=bpy.data.objects.new(name,me); bpy.context.collection.objects.link(o); return o
def apply(o):
    bpy.context.view_layer.update(); dg=bpy.context.evaluated_depsgraph_get(); me=bpy.data.meshes.new_from_object(o.evaluated_get(dg)); o.modifiers.clear(); o.data=me
# ---------- Claude ----------
def rbox(c,s,r,rot=0,pivot=None):
    h=[x/2 for x in s]; v=[(sx*h[0],sy*h[1],sz*h[2]) for sx in(-1,1) for sy in(-1,1) for sz in(-1,1)]
    f=[(0,1,3,2),(4,6,7,5),(0,4,5,1),(2,3,7,6),(0,2,6,4),(1,5,7,3)]; o=obj("part",v,f)
    b=o.modifiers.new("b","BEVEL"); b.width=r; b.segments=8; b.limit_method="NONE"; apply(o); M=Matrix.Translation(c)
    if rot: M=Matrix.Translation(pivot)@Matrix.Rotation(rot,4,"Y")@Matrix.Translation(-Vector(pivot))@M
    o.data.transform(M); return o
POSE=None; KS=()   # set by the scene: how the arms move, and the poses to build
def claude(S,strands,aL=0,aR=0,legs=(0,0,0,0),thick=1.,lod=0,shut=False):
    P=[rbox((0,0,.56),(1,.56,.62),.12)]
    for x,k in zip((-.385,-.145,.145,.385),legs): P.append(rbox((x,0,.17),(.125,.17,.40),.06,k,(x,0,.32)))
    P.append(rbox((-.60,0,.52),(.46,.21,.185),.088,aL,(-.45,0,.52))); P.append(rbox((.60,0,.52),(.46,.21,.185),.088,aR,(.45,0,.52)))
    bpy.ops.object.select_all(action="DESELECT"); [p.select_set(True) for p in P]; bpy.context.view_layer.objects.active=P[0]; bpy.ops.object.join(); o=P[0]
    m=o.modifiers.new("r","REMESH"); m.mode="VOXEL"; m.voxel_size=.014; m.use_smooth_shade=True; s=o.modifiers.new("s","SMOOTH"); s.iterations=14; s.factor=.5; apply(o); o.name="claude"
    me=o.data; me.calc_loop_triangles(); nv=len(me.vertices); co=np.empty(nv*3); me.vertices.foreach_get("co",co); co=co.reshape(-1,3); no=np.empty(nv*3); me.vertices.foreach_get("normal",no); no=no.reshape(-1,3)
    tr=np.empty(len(me.loop_triangles)*3,int); me.loop_triangles.foreach_get("vertices",tr); tr=tr.reshape(-1,3); A,B,C=co[tr[:,0]],co[tr[:,1]],co[tr[:,2]]; ar=np.linalg.norm(np.cross(B-A,C-A),axis=1)
    def sample(n):
        i=rng.choice(len(tr),n,p=ar/ar.sum()); u,v=rng.random(n),rng.random(n); f=u+v>1; u[f],v[f]=1-u[f],1-v[f]; w=np.stack([1-u-v,u,v],1)
        p=(co[tr[i]]*w[:,:,None]).sum(1); q=(no[tr[i]]*w[:,:,None]).sum(1); return p,q/np.linalg.norm(q,axis=1,keepdims=True)
    p,n=sample(strands); EX,EZ=.205,.60; front=p[:,1]<-.2
    e=np.min([np.hypot((p[:,0]-x)/.062,(np.abs(p[:,2]-EZ)*2.1 if shut else np.maximum(0,np.abs(p[:,2]-EZ)-.062))/.062) for x in(-EX,EX)],0); keep=~(front&(e<.90)); p,n,e,front=p[keep],n[keep],e[keep],front[keep]; N=len(p)
    # clumps: every strand leans toward the tip of its nearest guide
    from mathutils.kdtree import KDTree
    gp,gn=sample(5200); kd=KDTree(len(gp)); [kd.insert(q,i) for i,q in enumerate(gp)]; kd.balance(); gi=np.array([kd.find(q)[1] for q in p])
    fbm=lambda q,s:np.stack([np.sin(q@np.array(a)*s+b) for a,b in(((1.3,2.1,.7),0),((-1.7,.6,1.9),2),((.4,-1.2,2.3),4))],1)
    swirl=lambda q:fbm(q,5)*.30+fbm(q,13)*.18
    down=np.array([0,-.10,-.62]); dirs=lambda q,m:(lambda d:d/np.linalg.norm(d,axis=1,keepdims=True))(m+down*(1-.35*np.abs(m[:,2:3]))+swirl(q))
    d=dirs(p,n)+rng.normal(0,.17,(N,3)); gd=dirs(gp,gn); L=.060*np.where(p[:,2]<.27,.62,np.where(np.abs(p[:,0])>.52,.8,1))*(.62+.55*rng.random(N))*np.where(front&(e<1.9),.5+.26*np.clip(e-.90,0,1.9),1); K=7; pts=np.empty((N,K,3)); gt=gp[gi]+gd[gi]*.060
    for k in range(K):
        t=k/(K-1); q=p+d*(L*t)[:,None]+np.array([0,0,-1])*(L*.42*t*t)[:,None]; q+=rng.normal(0,.0016*t,(N,3))*1.; pts[:,k]=q+(gt+(p-gp[gi])*.25-q)*(.40*t**1.6)*np.minimum(1,L/.060)[:,None]
    W=Matrix.Scale(S,4); rest=pts.reshape(-1,3); roots=np.repeat(p,K,0)
    furs=[]
    for u_,s_ in zip(KS,KS):
        pts=POSE(rest,roots,u_)*S; hc=bpy.data.hair_curves.new("fur"); hc.add_curves([K]*N); furs.append(hc); hc.attributes["position"].data.foreach_set("vector",pts.astype(np.float32).ravel()) if "position" in hc.attributes else hc.position_data.foreach_set("vector",pts.astype(np.float32).ravel())
        ra=hc.attributes.get("radius") or hc.attributes.new("radius","FLOAT","POINT"); t=np.tile(np.linspace(0,1,K),N); ra.data.foreach_set("value",(S*.00200*thick*(1-.86*t**1.5)).astype(np.float32))
    m=bpy.data.materials.new("fur"); m.use_nodes=True; nt=m.node_tree; nt.nodes.clear(); out=nt.nodes.new("ShaderNodeOutputMaterial"); h=nt.nodes.new("ShaderNodeBsdfHairPrincipled"); h.parametrization="COLOR"
    for a,v in(("Roughness",.42),("Radial Roughness",.62),("Coat",.0),("Random Roughness",.2)):
        if a in h.inputs: h.inputs[a].default_value=v
    inf=nt.nodes.new("ShaderNodeHairInfo"); rp=nt.nodes.new("ShaderNodeValToRGB"); rp.color_ramp.elements[0].color=lin("d15533"); rp.color_ramp.elements[1].color=lin("e56e4b"); nt.links.new(inf.outputs["Random"],rp.inputs[0])
    dk=nt.nodes.new("ShaderNodeMix"); dk.data_type="RGBA"; dk.inputs[6].default_value=lin("c45034"); mr=nt.nodes.new("ShaderNodeMapRange"); mr.inputs[2].default_value=.55; nt.links.new(inf.outputs["Intercept"],mr.inputs[0]); mr.inputs[3].default_value=.35; nt.links.new(mr.outputs[0],dk.inputs[0]); nt.links.new(rp.outputs[0],dk.inputs[7]); oi=nt.nodes.new('ShaderNodeObjectInfo'); hs=nt.nodes.new('ShaderNodeHueSaturation'); hs.inputs['Saturation'].default_value=(.98,.98,.94,.90)[lod]; hs.inputs['Hue'].default_value=.5; vr=nt.nodes.new('ShaderNodeMapRange'); vr.inputs[3].default_value=.78; vr.inputs[4].default_value=1.0; nt.links.new(oi.outputs['Random'],vr.inputs[0]); nt.links.new(vr.outputs[0],hs.inputs['Value']); nt.links.new(dk.outputs[2],hs.inputs['Color']); nt.links.new(hs.outputs[0],h.inputs['Color']); nt.links.new(h.outputs[0],out.inputs[0]); [h_.materials.append(m) for h_ in furs]
    o.data.materials.clear(); o.data.materials.append(mat("skin","bf5a3e",.9)[0]); o.data.transform(W)
    em,_=mat("eye","050506",.12,Specular_IOR_Level=.14,Coat_Weight=.12,Coat_Roughness=.03)
    y0=co[(np.abs(co[:,0]-EX)<.05)&(np.abs(co[:,2]-EZ)<.05)][:,1].min()
    eyes=[]
    for x in(-EX,EX):
        bpy.ops.mesh.primitive_uv_sphere_add(segments=64,ring_count=48,radius=.056); q=bpy.context.object
        for v in q.data.vertices: v.co.z+=.062*(1 if v.co.z>1e-4 else -1 if v.co.z<-1e-4 else 0); v.co.y*=.72; v.co.z*=(.13 if shut else 1)
        eyes.append(q); q.data.transform(W@Matrix.Translation((x,y0-.026,EZ))); q.data.materials.append(em); q.data.polygons.foreach_set("use_smooth",[True]*len(q.data.polygons))
    bpy.ops.object.select_all(action="DESELECT"); [k.select_set(True) for k in [o]+eyes]; bpy.context.view_layer.objects.active=o; bpy.ops.object.join(); me=o.data; nv=len(me.vertices); base=np.empty(nv*3); me.vertices.foreach_get("co",base); base=base.reshape(-1,3); out=[]
    for u_,s_,h_ in zip(KS,KS,furs):
        q=me.copy(); eye=np.abs(base[:,1])>.29*S+1e9; q.vertices.foreach_set("co",(POSE(base/S,base/S,u_)*S).ravel()); q.update(); out.append((q,h_))
    bpy.data.objects.remove(o); return out
# ---------- street ----------
