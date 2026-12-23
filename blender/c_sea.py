"""Inside the cable on the sea floor. Metres. The cable runs along +y."""
from fx import *
N=156; RAD=1.7
def path(y): return V((5*math.sin(y/31.),y,3.1+.9*math.sin(y/19.+1)))
YK=Keys([(0,0),(.7,17),(1.5,38),(2.3,51),(4.4,70),(5.1,88),(5.8,124),(6.5,174)]); yy=lambda t:YK(t)
WH=lambda t:V((-33+8.8*t,88-1.0*t,15.2-.35*t))          # where the whale is
def cam(t):
    y=yy(t); p=path(y)+V((0,0,-.35)); a=path(y+9)+V((0,0,.25)); w=ss(1.3,2.5,t)*(1-ss(4.0,5.0,t)); wh=WH(t)+V((-1.,0,-3.4)); d=(a-p).normalized().lerp((wh-p).normalized(),.92*w).normalized(); return look(p,p+d,5*math.sin(t*1.1)+6*w)
def scene():
    sc=start(1920,1080,PCT,SPP,exposure=.40,world="000000",wk=1.); c=sc.cycles; c.transparent_max_bounces=40; c.max_bounces=8
    # sea floor
    def ground(x,y): c_=5*np.sin(y/31.); d=np.abs(x-c_); return -.9+4.2*(fbm(x/21+3,y/21,5,1)-.5)+np.clip(d-6,0,60)**1.25*.16*fbm(x/14,y/14+5,4,4)*1.6+1.3*np.maximum(fbm(x/9,y/9,5,8,True)-.62,0)*np.clip(d/4,0,1)*3
    s=Mat("sand","6d7f7c",.8); q=s.co(); big=s.noise(q,.22,6); rip=s.n("TexWave",{"wave_type":"BANDS","bands_direction":"Y"},Vector=q,Scale=.9,Distortion=7.,Detail=3.,Detail_Scale=1.2).outputs[1]; fine=s.noise(q,9.,6,.7); s.set(Base_Color=s.ramp(big,(.3,"33453f"),(.5,"6d7a70"),(.7,"a79f88")),Normal=s.bump(s.math("ADD",s.math("MULTIPLY",rip,.6),s.math("MULTIPLY",fine,.35)),.16,.8))
    xs=np.concatenate([np.linspace(-90,-16,90),np.linspace(-15.6,15.6,150),np.linspace(16,90,90)]); ys=np.linspace(-12,300,900); X,Y=np.meshgrid(xs,ys,indexing="ij"); gridmesh("floor",xs,ys,ground(X,Y),s.m)
    r=Mat("rock","3b423f",.85); q=r.co(); n1=r.noise(q,2.6,7,.62); v=r.vor(q,5.5); up=r.n("SeparateXYZ",Vector=r.n("NewGeometry").outputs["Normal"]).outputs[2]; al=r.mix(r.rng(r.math("ADD",up,r.math("MULTIPLY",n1,.9)),.75,1.25,0,1),r.ramp(n1,(.3,"161c1d"),(.55,"3a4340"),(.75,"6e6a5c")),r.ramp(r.noise(q,11.,4),(.35,"2f4a2c"),(.5,"7d3b4e"),(.62,"b8863c"))); r.set(Base_Color=al,Normal=r.bump(r.math("ADD",n1,r.math("MULTIPLY",v,.35)),.11,1.))
    rocks=[rockmesh(i,r.m) for i in range(9)]
    for _ in range(720):
        y=rng.uniform(-8,280); c_=5*math.sin(y/31); side=rng.choice([-1,1]); d=3.1+abs(rng.normal(0,1))*13; x=c_+side*d; k=min(rng.lognormal(-.5,.7),1.1+d*.22); z=float(ground(np.array([x]),np.array([y]))[0]); putm(rocks[rng.integers(9)],T_((x,y,z+k*.12))@rot(rng.uniform(0,360),"Z")@rot(rng.normal(0,14),"X")@Matrix.Diagonal((k*rng.uniform(.8,1.5),k,k*rng.uniform(.8,1.7),1)))
    # kelp: long blades that lean with the current
    ke=Mat("kelp","4b4a17",.45,Transmission_Weight=0.); ke.set(Base_Color=ke.ramp(ke.noise(ke.co(),1.3,3),(.3,"2c3410"),(.7,"7a6a20")),Subsurface_Weight=.25,Subsurface_Radius=(.3,.25,.05)); kelps=[]
    for kk in range(6):
        P=Pile(); H=rng.uniform(9,17); zs=np.linspace(0,H,26); ph=rng.uniform(0,6); sx=lambda z:.05*z*math.sin(z*.35+ph)+.012*z*z; pts=[(sx(z),.4*math.sin(z*.5+ph),z) for z in zs]; P.hose(pts,.035,ke.m,6)
        for i in range(95):
            z=H*(.12+.88*rng.random()); bx,by=sx(z),.4*math.sin(z*.5+ph); a=rng.uniform(0,6.283); L=rng.uniform(.8,1.7); w=.13; k=len(P.V); mi=P.mi(ke.m); u=V((math.cos(a),math.sin(a),0)); s_=V((-u.y,u.x,0))
            for j in range(7): t=j/6; e=w*math.sin(math.pi*min(t*.94+.06,1))**.7; c_=V((bx,by,z))+u*L*t+V((.5*t*t,0,L*(.45*t-.75*t*t)+.05*math.sin(t*14))); tw=s_*e+V((0,0,e*.5*math.sin(t*9+i))); P.V+=[tuple(c_-tw),tuple(c_+tw)]; P.C+=[0,0]
            f=[(k+2*j,k+2*j+1,k+2*j+3,k+2*j+2) for j in range(6)]; P.F+=f; P.I+=[mi]*6
        kelps.append(P.mesh("kelp"))
    ko=[]
    for _ in range(34):
        cy,sd=rng.uniform(0,270),rng.choice([-1,1]); cd=rng.uniform(5,26)
        for _ in range(rng.integers(5,13)):
            y=cy+rng.normal(0,3); x=5*math.sin(y/31)+sd*(cd+rng.normal(0,2.4))
            if abs(x-5*math.sin(y/31))<3.4: continue
            z=float(ground(np.array([x]),np.array([y]))[0]); k=rng.uniform(.7,1.25); ko.append(putm(kelps[rng.integers(6)],T_((x,y,z-.2))@rot(rng.uniform(-40,40),"Z")@rot(rng.normal(0,4),"X")@Matrix.Scale(k,4)))
    # the whale
    S_=Sdf((-5.6,-1.2,-2.4),(5.6,14,2.2),.075); ys_=[0,.8,2,3.6,5.2,7,8.6,10,11.4,12.4]; rs=[.42,.78,1.12,1.42,1.45,1.18,.82,.52,.30,.20]
    for a,b,p,q in zip(ys_,ys_[1:],rs,rs[1:]): S_.add(S_.cap((0,a,-.1*math.sin(a/12*3.1)),(0,b,-.1*math.sin(b/12*3.1)),p,q),.35)
    S_.add(S_.ell((0,1.7,-.52),(.86,2.2,.78)),.3)                                                     # throat
    for e in(-1,1):
        pr=[(1.1,3.5,-.55),(2.1,4.1,-.85),(3.2,5.0,-1.15),(4.4,6.3,-1.35)]
        for a,b,p,q in zip(pr,pr[1:],(.42,.44,.34),(.44,.34,.12)): 
            A,B=np.array(a)*[e,1,1],np.array(b)*[e,1,1]; M=np.diag([1,1,2.6]); P0=S_.P; S_.P=(P0-A.astype(np.float32))@M.astype(np.float32); d=S_.cap((0,0,0),tuple((B-A)@M),p,q)/2.0; S_.P=P0; S_.add(d,.12)
        P0=S_.P; A=np.array([0,12.3,.0],np.float32); M=np.diag([1,1,3.4]).astype(np.float32); S_.P=(P0-A)@M; d=np.minimum(S_.cap((0,0,0),(e*1.25,.45,0),.34,.30),S_.cap((e*1.2,.45,0),(e*2.15,1.15,0),.30,.06))/2.4; S_.P=P0; S_.add(d,.10)
    S_.add(S_.cap((0,8.1,.85),(0,8.9,1.18),.22,.05),.25); S_.cut(S_.ell((0,14.0,.0),(.30,1.0,.6)),.08)
    w=Mat("whale","2b343c",.42); q=w.co(); sx=w.n("SeparateXYZ",Vector=q).outputs; n=w.noise(q,1.5,7,.65); blot=w.noise(q,.7,4); belly=w.rng(w.math("ADD",sx[2],w.math("MULTIPLY",blot,.9)),-.35,.35,1,0); gr=w.n("TexWave",{"wave_type":"BANDS","bands_direction":"X"},Vector=q,Scale=1.55,Distortion=.5).outputs[1]; gz=w.math("MULTIPLY",w.rng(sx[2],-.35,-.75,0,1),w.rng(sx[1],6.4,5.2,0,1)); barn=w.vor(q,7.,rnd=1.); spots=w.math("MULTIPLY",w.rng(barn,.10,.16,1,0),w.rng(w.noise(q,.9,2),.52,.6,0,1))
    base=w.mix(belly,w.ramp(n,(.3,"0c1218"),(.7,"2b3842")),w.ramp(n,(.3,"b4bdbc"),(.7,"f2f3ea"))); base=w.mix(w.math("MULTIPLY",w.rng(gr,.25,.0,0,1),w.math("MULTIPLY",gz,.75)),base,"20282d"); base=w.mix(spots,base,"cfcabb"); w.set(Base_Color=base,Normal=w.bump(w.math("ADD",w.math("ADD",w.math("MULTIPLY",n,.25),w.math("MULTIPLY",spots,.35)),w.math("MULTIPLY",w.math("MULTIPLY",gr,gz),1.2)),.10,1.),Coat_Weight=.25)
    wo=S_.mesh("whale",w.m); ew=Mat("weye","050505",.08); 
    for e in(-1,1): 
        bpy.ops.mesh.primitive_uv_sphere_add(radius=.075,location=(e*1.0,2.05,-.18)); o=bpy.context.object; o.data.materials.append(ew.m); wo=join([wo,o],"whale")
    co=np.empty(len(wo.data.vertices)*3); wo.data.vertices.foreach_get("co",co); co=co.reshape(-1,3); wo.shape_key_add(name="b")
    for nm,ph in(("s",0.),("c",math.pi/2)):
        k=wo.shape_key_add(name=nm); y=co[:,1]; amp=.03+1.15*np.clip((y-3)/9,0,1)**2; q=co.copy(); q[:,2]+=amp*np.sin(ph-y*.42)-(.25*np.clip((4-y)/6,0,1)*math.sin(ph)); ax=np.clip((np.abs(co[:,0])-1.2)/3,0,1)*(y<8); q[:,2]+=ax**1.4*.9*math.sin(ph+.8); k.data.foreach_set("co",q.ravel()); k.slider_min=-1; vary(k,"value",(lambda t,f=(math.cos if nm=="c" else math.sin):f(t*1.9+.5)),wo.data.shape_keys)
    wo.modifiers.new("ss","SUBSURF").levels=0; move(wo,lambda t:T_(WH(t))@rot(66,"Z")@rot(10+3*math.sin(t*.7),"Y")@rot(4,"X")@Matrix.Scale(1.8,4))
    calf=link(bpy.data.objects.new("calf",wo.data)); move(calf,lambda t:T_(WH(t)+V((-3.5+.5*math.sin(t),7.5,5.2+.4*math.sin(t*1.2))))@rot(70,"Z")@rot(-6,"Y")@Matrix.Scale(.7,4))
    # a school of fish
    fm=Mat("fish","9fb4bd",.22,Metallic=.75); fm.set(Base_Color=fm.mix(fm.rng(fm.n("SeparateXYZ",Vector=fm.co()).outputs[2],-.02,.05,0,1),"c9d6d8","27414f")); L=[(-.5,.0),(-.42,.05),(-.2,.10),(.05,.115),(.25,.08),(.42,.03),(.46,.02)]; V_=[];F_=[]
    for i,(y,r_) in enumerate(L): V_+=[(r_*.42*math.cos(a),y,r_*math.sin(a)) for a in(2*math.pi*j/10 for j in range(10))]
    F_=[(i*10+j,i*10+(j+1)%10,(i+1)*10+(j+1)%10,(i+1)*10+j) for i in range(6) for j in range(10)]; k=len(V_); V_+=[(0,.44,0),(0,.66,.14),(0,.58,0),(0,.66,-.14)]; F_+=[(k,k+1,k+2,k+3)]; fish=obj("fish",V_,F_,[fm.m],smooth=True); hold=fish.data; bpy.data.objects.remove(fish)
    for sc_,(cx,cy,cz,vx,n_) in enumerate(((-13,58,6,1.2,240),(12,88,4.4,-1.5,200),(-9,150,8,1.,220))):
        for i in range(n_):
            a=rng.normal(0,1,3)*np.array([3.2,4.6,1.5]); s_=rng.uniform(.55,1.05); ph=rng.uniform(0,6)
            move(putm(hold,Matrix()),lambda t,a=a,s_=s_,ph=ph,cx=cx,cy=cy,cz=cz,vx=vx:T_((cx+vx*t+a[0]+.8*math.sin(t*.8+a[1]*.3),cy-2.2*t+a[1],cz+a[2]+.5*math.sin(t+a[0]*.5)))@rot(-math.degrees(math.atan2(vx,2.2))+9*math.sin(t*9+ph),"Z")@Matrix.Scale(s_,4)) if i%1==0 else None
    # the glass tunnel
    gl=bpy.data.materials.new("tube"); gl.use_nodes=True; t=gl.node_tree; t.nodes.clear(); A=t.nodes.new; LK=t.links.new; o=A("ShaderNodeOutputMaterial"); tr=A("ShaderNodeBsdfTransparent"); tr.inputs[0].default_value=(.93,.97,1,1); gs=A("ShaderNodeBsdfGlossy"); gs.inputs["Roughness"].default_value=.04; lw=A("ShaderNodeLayerWeight"); lw.inputs[0].default_value=.30; mp=A("ShaderNodeMath"); mp.operation="POWER"; LK(lw.outputs["Facing"],mp.inputs[0]); mp.inputs[1].default_value=2.6; mm=A("ShaderNodeMath"); mm.operation="MULTIPLY"; LK(mp.outputs[0],mm.inputs[0]); mm.inputs[1].default_value=.38; mx=A("ShaderNodeMixShader"); LK(mm.outputs[0],mx.inputs[0]); LK(tr.outputs[0],mx.inputs[1]); LK(gs.outputs[0],mx.inputs[2]); LK(mx.outputs[0],o.inputs[0])
    ys=np.linspace(-12,196,420); K=48; Vt=[];Ft=[]
    for i,y in enumerate(ys):
        p=path(y); T=(path(y+.1)-p).normalized(); X_=T.cross(UPV).normalized(); Z_=X_.cross(T); Vt+=[tuple(p+X_*RAD*math.cos(a)+Z_*RAD*math.sin(a)) for a in(2*math.pi*j/K for j in range(K))]
    Ft=[(i*K+j,i*K+(j+1)%K,(i+1)*K+(j+1)%K,(i+1)*K+j) for i in range(len(ys)-1) for j in range(K)]; tb=obj("tube",Vt,Ft,[gl],smooth=True); tb.visible_shadow=False
    st=Mat("steel","3a4147",.32,Metallic=1.); st.set(Roughness=st.rng(st.noise(st.co(),6,5),.3,.7,.22,.5)); lit=Mat("ringlight","000000",1.); lit.set(Emission_Color="ffcfa0",Emission_Strength=9.)
    fr_=lambda y:(lambda p,T:(p,T,T.cross(UPV).normalized()))(path(y),(path(y+.1)-path(y-.1)).normalized())
    P=Pile()
    for i,y in enumerate(np.arange(-8,190,9.)):
        p,T,X_=fr_(y); Z_=X_.cross(T); ring=lambda rr,off:[p+T*off+X_*rr*math.cos(a)+Z_*rr*math.sin(a) for a in np.linspace(0,2*math.pi,49)]
        P.hose(ring(RAD+.09,-.16),.075,st.m,8); P.hose(ring(RAD+.09,.16),.075,st.m,8); P.hose(ring(RAD+.05,0),.020,lit.m,6)
        for a in np.arange(0,6.28,6.283/12): u=X_*math.cos(a)+Z_*math.sin(a); P.rod(p+u*(RAD+.14)-T*.24,p+u*(RAD+.14)+T*.24,.035,st.m,6)
        for e in(-1,1): 
            f=p+X_*e*1.25; g=float(ground(np.array([f.x]),np.array([f.y]))[0]); P.rod(tuple(p+X_*e*.95-Z_*(RAD*.86)),(f.x+X_.x*e*.5,f.y,g-.5),.08,st.m,8)
    putm(P.mesh("rings"),Matrix())
    # light racing along the wall
    ln=Mat("run","000000",1.); a_=ln.attr("c"); y_=ln.n("SeparateXYZ",Vector=ln.co()).outputs[1]; ph=ln.math("FRACT",ln.math("ADD",ln.math("ADD",ln.math("MULTIPLY",y_,-.026),a_),val(ln,lambda t:t*1.55))); ln.set(Emission_Color=ln.mix(ln.math("GREATER_THAN",a_,.5),"ffb27a","fff0dc"),Emission_Strength=ln.math("ADD",ln.math("MULTIPLY",ln.math("POWER",ln.math("SUBTRACT",1.,ph),16.),22.),.10),Specular_IOR_Level=0.); P=Pile()
    for j in range(14):
        a=2*math.pi*(j+.3)/14; pts=[]
        for y in np.linspace(-12,194,320): p,T,X_=fr_(y); Z_=X_.cross(T); b=a+.012*y; pts.append(tuple(p+(X_*math.cos(b)+Z_*math.sin(b))*(RAD-.03)))
        P.hose(pts,.011,ln.m,5,rng.random())
    putm(P.mesh("lines"),Matrix())
    # the words, riding ahead
    g=glass(glow=1.0).m; ink=glow("ink",WARM,11.); SPOT=[(-.62,.42,5.2),(.62,.36,6.4),(-.55,-.34,7.4),(.10,.05,9.0),(.66,-.38,9.6),(-.05,-.72,11.6)]
    for i,wd in enumerate(TOK):
        b,tx,wi=token(wd,.60,g,ink); x,z,d=SPOT[i]
        def f(t,i=i,x=x,z=z,d=d): y=yy(t)+d*(1+.10*math.sin(t*1.1+i))+14*ss(5.5,6.4,t); p,T,X_=fr_(y); Z_=X_.cross(T); q=p+X_*(x+.10*nz(t,i,.5))+Z_*(z+.08*nz(t,i+5,.6)); return T_(q)@Matrix((X_,T,Z_)).transposed().to_4x4()@rot(8*nz(t,i,.5),"Y")@rot(10*nz(t,i+3,.4),"Z")
        move(b,f); move(tx,f)
        l=lamp("POINT",(0,0,0),(0,1,0),26,"ffb070",.15); l.visible_glossy=False; l.visible_transmission=False; move(l,lambda t,f=f:f(t)@T_((0,0,.4)))
    # shafts of sun
    sh=bpy.data.materials.new("shaft"); sh.use_nodes=True; t=sh.node_tree; t.nodes.clear(); A=t.nodes.new; LK=t.links.new; o=A("ShaderNodeOutputMaterial"); tr=A("ShaderNodeBsdfTransparent"); em=A("ShaderNodeEmission"); em.inputs[0].default_value=lin("7fd0ee"); at=A("ShaderNodeAttribute"); at.attribute_name="k"; em_=A("ShaderNodeMath"); em_.operation="MULTIPLY"; LK(at.outputs["Fac"],em_.inputs[0]); em_.inputs[1].default_value=.15; LK(em_.outputs[0],em.inputs[1]); ad=A("ShaderNodeAddShader"); LK(tr.outputs[0],ad.inputs[0]); LK(em.outputs[0],ad.inputs[1]); LK(ad.outputs[0],o.inputs[0])
    for _ in range(30):
        x,y=rng.uniform(-45,45),rng.uniform(10,240); w_=rng.uniform(1.2,4.5); H=46; V_=[];K_=[];F_=[]
        for i in range(9):
            for j in range(9): u,v_=i/8,j/8; V_.append(((u-.5)*w_*(1+.8*(1-v_)),0,v_*H)); K_.append(math.sin(math.pi*u)**2*v_**1.3*(1-v_**8))
        F_=[(i*9+j,(i+1)*9+j,(i+1)*9+j+1,i*9+j+1) for i in range(8) for j in range(8)]; o=obj("shaft",V_,F_,[sh]); o.data.attributes.new("k","FLOAT","POINT").data.foreach_set("value",K_); o.matrix_world=T_((x,y,-3))@rot(14,"Y")@rot(-9,"X"); o.visible_shadow=False; o.visible_diffuse=False; o.visible_glossy=False
    # drifting specks
    sp=Mat("speck","000000",1.); sp.set(Emission_Color="bfe6f2",Emission_Strength=.55); import bmesh; b=bmesh.new(); bmesh.ops.create_icosphere(b,subdivisions=1,radius=1.); me=bpy.data.meshes.new("p"); b.to_mesh(me); b.free(); vv=np.array([v.co[:] for v in me.vertices]); ff=np.array([p.vertices[:] for p in me.polygons]); n=5200; c_=np.stack([rng.uniform(-14,14,n),rng.uniform(-5,210,n),rng.uniform(0,15,n)],1); c_[:,0]+=5*np.sin(c_[:,1]/31); keep=np.hypot(c_[:,0]-5*np.sin(c_[:,1]/31),c_[:,2]-3.1)>2.6; c_=c_[keep]; n=len(c_); rr=rng.uniform(.006,.020,n); VV=(vv[None]*rr[:,None,None]+c_[:,None]).reshape(-1,3); FF=(ff[None]+np.arange(n)[:,None,None]*len(vv)).reshape(-1,3); obj("specks",VV,[tuple(int(i) for i in f) for f in FF],[sp.m])
    # where it comes ashore
    en=Mat("end","000000",1.); en.set(Emission_Color="dfeaff",Emission_Strength=val(en,lambda t:7*ss(4.7,6.2,t))); p,T,X_=fr_(181.); d=lathe([(0,0),(RAD+.02,0)],en.m,64,T_(p)@T.to_track_quat("Z","Y").to_matrix().to_4x4()); l=lamp("AREA",tuple(p-T*1),tuple(p-T*5),10,"dfeaff",3.); vary(l.data,"energy",lambda t:5000*ss(4.7,6.2,t))
    fogall(.0075,"03192a","2f95c2",(),("whale","weye"),z0=-.35,z1=.85,start=3.)
    fogall(.0155,"03192a","2f95c2",("whale","weye","tube","shaft","ink","end","run"),z0=-.35,z1=.85,start=3.)
    su=lamp("SUN",(0,0,40),(6,12,0),3.1,"a9e2ff"); su.data.angle=R(9); lamp("AREA",(0,90,46),(0,90,0),26000,"6fc3e6",90.)
    shootcam(cam,lambda t:19-1.5*ss(1.4,2.6,t),focus=lambda t:7.5+9*ss(1.5,2.5,t)*(1-ss(4.0,5.0,t)),stop=2.8); bloom(.45,.6,1.1); reel(N)
main(scene)
