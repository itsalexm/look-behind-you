"""Every possible next word, standing in the dark. The likely ones rise, then one is left. Metres."""
from fx import *
N=226; TX_,TY_=0.,96.; WS="the a an I you it is was are be have do say get make go know take see come think look want give use find tell ask work seem feel try leave call good new first last long great little own other old right big high small large next early young few same able nothing magic everything someone never always here there now then when where why how what who because light time year people way day man thing woman life child world school state family student group country problem hand part place case week company system program question work night point home water room mother area money story fact month lot study book eye job word business issue side kind head house service friend father power hour game line end member law car city name team minute idea body back parent face others level office door health person art war history party result change morning reason research girl guy moment air teacher force education foot boy age policy process music market sense nation plan college interest death experience effect use class control field development role effort rate heart drug show leader mind behind before after once snow star dream river ghost mirror window answer secret".split()
TOP=6.2; WZ=lambda t:TOP+(9.4*s5(3.9,6.2,t))+1.6*ss(1.4,3.2,t)      # height of the winning word
OFF=lambda d,t:1-s5(0,.7,t-(6.15-d/46.))                              # lights go out from the far edge inward
C_=Keys([(0,(-2.0,-7,3.6)),(1.2,(-1.2,9,3.9)),(2.6,(3.4,31,8.8)),(4.1,(6.5,47,17.5)),(5.5,(3.6,58,21.0)),(6.8,(.5,71,19.2)),(7.9,(0,84.5,17.2)),(8.7,(0,91.35,17.2)),(9.4,(0,91.9,17.2))])
A_=Keys([(0,(1.5,14,2.9)),(1.2,(1.0,30,3.6)),(2.6,(0,70,5.0)),(4.1,(0,96,7.5)),(5.5,(0,96,12.5)),(6.8,(0,96,17.0)),(7.9,(0,96,17.2)),(9.4,(0,96,17.2))])
def cam(t): return look(C_(t),A_(t),4*math.sin(t*.9)*(1-ss(5.8,7.4,t))+.0)
def scene():
    sc=start(1920,1080,PCT,SPP,exposure=.35,world="02040a",wk=1.); r=np.random.default_rng(21)
    st=Mat("stone","16181d",.34,Coat_Weight=.25); q=st.co(); n=st.noise(q,1.6,8,.65); v=st.vor(st.scale(q,(1,1,.35)),2.6); st.set(Base_Color=st.ramp(n,(.3,"0b0d11"),(.6,"1d2128"),(.75,"343a44")),Roughness=st.rng(n,.3,.7,.22,.55),Normal=st.bump(st.math("ADD",n,st.math("MULTIPLY",v,.18)),.05,.9))
    wa=Mat("water","03050a",.04,Specular_IOR_Level=.9); wa.set(Normal=wa.bump(wa.math("ADD",wa.noise(wa.co(),.7,3),wa.math("MULTIPLY",wa.noise(wa.co(),3.2,2),.3)),.07,.5)); obj("water",[(-600,-120,0),(600,-120,0),(600,900,0),(-600,900,0)],[(0,1,2,3)],[wa.m])
    # each stone lights its own letters from one stored number
    ink=Mat("ink","000000",1.); oc=ink.n("ObjectInfo").outputs; k=ink.n("SeparateColor",Color=oc["Color"]).outputs; ink.set(Emission_Color=ink.mix(k[1],"9fc4ff","ffc08a"),Emission_Strength=ink.math("MULTIPLY",k[0],16.)); win=Mat("win","000000",1.); win.set(Emission_Color="fff3e2",Emission_Strength=val(win,lambda t:3.5+9*ss(3.9,6,t)-8.5*ss(7.6,8.9,t)))
    wl=list(dict.fromkeys(WS)); H=26.; lib_={}
    def stone(wd,ik):
        me=words(wd,1.15,ik,"serif",.012,res=4); xs=[p.co.x for p in me.vertices]; w=max(2.1,max(xs)-min(xs)+.95); d=1.15; b=box((0,d/2+.0,-H/2+1.05),(w,d,H),.07,st.m,None,2); P=Pile()
        for s_ in(-1,1): P.box((s_*(w/2-.16),-.004,.02),(.018,.02,1.35),st.m)
        me.transform(T_((-(max(xs)+min(xs))/2,-.02,0))); t=link(bpy.data.objects.new("t",me)); o=join([b,t],"stone"); m=o.data; bpy.data.objects.remove(o); return m
    for wd in wl: lib_[wd]=stone(wd,ink.m)
    say("stones",len(wl)); hot={}; n_=0; cand=["You","Nothing","Magic","Everything","The","Someone","Your","It","A","First","We","Light"]; 
    for wd in cand: lib_[wd]=stone(wd,ink.m)
    near=[(-9.6,82),(9.8,86),(-5.4,72),(16,76),(-17,90),(5.2,66),(-13,62),(12,58),(-24,76),(22,94),(-6,52),(7,44)]
    for iy in range(-3,74):
        for ix in range(-34,35):
            x=ix*5.1+(iy%2)*2.55+r.normal(0,.35); y=iy*5.2+r.normal(0,.5)
            if abs(x)>14+ (y+16)*.95: continue
            d=math.hypot(x-TX_,y-TY_)
            if d<4.3 or any(math.hypot(x-a,y-b)<3.6 for a,b in near): continue
            if abs(x-C_(max(0,(y+7)/14))[0])<2.3 and y<24: continue
            if y<TY_ and abs(x)<1.9 and y>62: continue
            wd=wl[int(r.integers(len(wl)))]; o=putm(lib_[wd],Matrix()); z=1.0+r.lognormal(.55,.5); a=r.uniform(.05,.5)*(1.5 if y<30 else 1.); ph=r.uniform(0,6); rz=r.normal(0,5); warm=float(r.random()<.22); lift=r.uniform(0,2.2); tw=r.uniform(2.2,4.6)
            M0=T_((x,y,0))@rot(rz,"Z"); f=lambda t,M0=M0,z=z,lift=lift,tw=tw,d=d:M0@T_((0,0,z+lift*(ss(tw-1.2,tw,t)-ss(tw+.3,tw+1.8,t))-(z+.4)*.55*s5(0,1.6,t-(6.0-d/46.))))
            g=lambda t,a=a,ph=ph,d=d,tw=tw:max(.004,(a*(.75+.25*math.sin(t*2.3+ph))+1.3*math.exp(-((t-tw)/.32)**2))*OFF(d,t)); g_=lambda t,g=g,warm=warm:(g(t),warm,0,1)
            if d<150: 
                for fr in range(max(0,F0-1),F1+2,3 if FS==1 else 1): t=fr/FPS; o.matrix_world=f(t); o.keyframe_insert("location",frame=fr); o.color=g_(t); o.keyframe_insert("color",frame=fr)
            else: o.matrix_world=f(0); [setattr(o,"color",g_(fr/FPS)) or o.keyframe_insert("color",frame=fr) for fr in range(max(0,F0-1),F1+2,6)]
            n_+=1
    for i,((x,y),wd) in enumerate(zip(near,cand)):
        o=putm(lib_[wd],Matrix()); d=math.hypot(x-TX_,y-TY_); pk=(7.6,6.1,8.2,5.3,6.9,4.8,5.6,4.1,3.9,3.6,4.4,3.4)[i]; t0=2.0+.16*i; te=5.3+.10*((i*5)%12)*.6
        move(o,lambda t,x=x,y=y,pk=pk,t0=t0,te=te,i=i:T_((x,y,2.4+pk*(s5(t0,t0+1.5,t)-1.15*s5(te,te+1.2,t))+.25*math.sin(t*3+i)*ss(t0,t0+1,t)*(1-ss(te,te+.5,t))))@rot(-math.degrees(math.atan2(x,70))*.4,"Z"))
        for fr in span(): t=fr/FPS; o.color=(max(.004,(.35+1.15*ss(t0,t0+1.2,t))*(1-ss(te,te+.7,t))),1.,0,1); o.keyframe_insert("color",frame=fr)
    w=putm(stone("Look",win.m),Matrix()); move(w,lambda t:T_((TX_,TY_,WZ(t)))); say("placed",n_)
    l=noglint(lamp("AREA",(0,0,0),(0,1,0),100,"ffb98a",3.)); move(l,lambda t:look((TX_,TY_-6,WZ(t)+5),(TX_,TY_,WZ(t)-1))); vary(l.data,"energy",lambda t:200+2600*ss(3.9,6,t)*(1-.86*ss(7.6,8.8,t)))
    # a column of light over it
    bm=bpy.data.materials.new("beamx"); bm.use_nodes=True; t=bm.node_tree; t.nodes.clear(); A=t.nodes.new; LK=t.links.new; o=A("ShaderNodeOutputMaterial"); tr=A("ShaderNodeBsdfTransparent"); em=A("ShaderNodeEmission"); em.inputs[0].default_value=lin("ffb27a"); at=A("ShaderNodeAttribute"); at.attribute_name="k"; m_=A("ShaderNodeMath"); m_.operation="MULTIPLY"; LK(at.outputs["Fac"],m_.inputs[0]); va=A("ShaderNodeValue"); LK(va.outputs[0],m_.inputs[1]); LK(m_.outputs[0],em.inputs[1]); ad=A("ShaderNodeAddShader"); LK(tr.outputs[0],ad.inputs[0]); LK(em.outputs[0],ad.inputs[1]); LK(ad.outputs[0],o.inputs[0]); vary(va.outputs[0],"default_value",lambda t:0.*ss(4.2,6.1,t)*(1-ss(7.0,8.0,t)),t)
    V_=[];K_=[]; nx,nz_=17,24
    for i in range(nx):
        for j in range(nz_): u,v_=i/(nx-1),j/(nz_-1); V_.append(((u-.5)*7.5,0,v_*90)); K_.append(math.sin(math.pi*u)**4*(1-v_)**1.6*min(1,v_*9))
    b=obj("beam",V_,[(i*nz_+j,(i+1)*nz_+j,(i+1)*nz_+j+1,i*nz_+j+1) for i in range(nx-1) for j in range(nz_-1)],[bm]); b.data.attributes.new("k","FLOAT","POINT").data.foreach_set("value",K_); b.visible_shadow=False; move(b,lambda t:T_((TX_,TY_+1.4,WZ(t)-.4)))
    # stars
    s=Mat("star","000000",1.); s.set(Emission_Color=s.attr("c","Color"),Emission_Strength=1.); nS=5200; a=r.uniform(-1.35,1.35,nS); e=np.arcsin(r.uniform(.03,.95,nS)); D=1500.; P=np.stack([D*np.cos(e)*np.sin(a),D*np.cos(e)*np.cos(a),D*np.sin(e)],1); sz=.55+r.pareto(2.6,nS)*.55; sz=np.minimum(sz,4.2); cc=np.array([[.65,.8,1.],[1,.93,.85],[1,.8,.62]])[r.integers(0,3,nS)]*(r.uniform(.6,3.4,nS)[:,None]); boxes(P,np.repeat(sz[:,None],3,1),s.m,"stars",c=cc)
    lamp("SUN",(0,0,50),(-20,30,0),.32,"8fb4ff").data.angle=R(6); lamp("AREA",(-60,220,60),(0,90,0),52000,"ff9a62",90.); lamp("AREA",(70,150,70),(0,70,0),30000,"6f9dff",90.)
    fogall(.0085,"0a1120","070c1a",("ink","win","beamx","star","beam"),start=10.,z0=-.06,z1=.30); 
    # a low band of warm haze on the horizon
    shootcam(cam,lambda t:23+19*ss(5.6,8.6,t),focus=lambda t:(cam(t).to_translation()-V((TX_,TY_,WZ(t)))).length if t>2.2 else 13.+(cam(t).to_translation()-V((TX_,TY_,WZ(t)))).length*.4*ss(.8,2.2,t),stop=2.4,clip=(.05,4000)); bloom(.5,.6,1.1); reel(N)
main(scene)
