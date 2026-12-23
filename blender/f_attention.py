"""The model: six words become numbers and look back at each other through layer after layer. Travels along +y."""
from fx import *
N=276; GAP=8.; YK=Keys([(0,0),(2.6,9),(4.,30),(6.,92),(8.,196),(9.6,330),(10.6,440),(11.6,560)]); yy=lambda t:YK(t); LAY=lambda t:yy(t)/GAP
X=[(-5.9),(-3.25),(-.55),(1.35),(3.35),(5.95)]; HOT=lambda t:s5(8.8,10.8,t)
CAMK=Keys([(0,(-6.3,-3.4,.15)),(1.2,(-3.4,-3.3,.05)),(2.4,(1.6,-4.0,.1)),(3.6,(.6,-11.5,1.6)),(5.0,(-6.0,-9.4,-1.4)),(6.6,(-1.6,-12.8,3.9)),(8.0,(5.0,-10.4,2.6)),(9.3,(3.2,-10.2,.7)),(10.4,(5.75,-5.2,.05)),(11.2,(5.95,-1.7,0)),(11.5,(5.95,-.75,0))])
AT=Keys([(0,(-5.6,0,0)),(1.2,(-2.6,0,-.05)),(2.4,(3.0,0,-.1)),(3.6,(.1,0,-.2)),(5.0,(.3,3,.2)),(6.6,(0,2,.2)),(8.0,(.2,1,-.1)),(9.3,(3.0,0,.1)),(10.4,(5.95,0,0)),(11.5,(5.95,4,0))])
def cam(t): o=V(((X[5]-5.95)*ss(7.4,9.3,t),yy(t),0)); return look(o+V(CAMK(t)),o+V(AT(t)),4*math.sin(t*.8)*ss(2.4,4,t)*(1-ss(9,10.4,t)))
def scene():
    sc=start(1920,1080,PCT,SPP,exposure=.35,world="02040a",wk=1.); steel=Mat("steel","2b2f36",.26,Metallic=1.); steel.set(Roughness=steel.rng(steel.noise(steel.co(),1.4,6),.3,.7,.14,.4)); steel=steel.m; dark=Mat("dark","0c0d10",.35,Metallic=.7).m
    wa=Mat("water","04060a",.05,Metallic=.0,Specular_IOR_Level=.9); wa.set(Normal=wa.bump(wa.math("ADD",wa.noise(wa.co(),.55,3),wa.math("MULTIPLY",wa.noise(wa.co(),2.6,2),.25)),.10,.5)); obj("water",[(-90,-60,-6.2),(90,-60,-6.2),(90,1000,-6.2),(-90,1000,-6.2)],[(0,1,2,3)],[wa.m])
    # gates: one per layer
    ho=Mat("halo","000000",.5); oi=ho.n("ObjectInfo").outputs["Location"]; oy=ho.n("SeparateXYZ",Vector=oi).outputs[1]; d=ho.math("SUBTRACT",oy,val(ho,yy)); near=ho.math("ADD",ho.math("EXPONENT",ho.math("MULTIPLY",ho.math("ABSOLUTE",d),-.13)),.03); ho.set(Emission_Color=ho.mix(near,"3f7fd8","ffc793"),Emission_Strength=ho.math("MULTIPLY",near,13.)); P=Pile(); Wd,Ht=13.5,7.6; r=np.random.default_rng(5)
    for e in(-1,1):
        P.box((e*Wd,0,1),(.9,1.3,2*Ht+.9),steel,0,.08); P.box((0,0,1+e*Ht),(2*Wd+.9,1.3,.9),steel,0,.08); P.box((e*(Wd-.47),0,1),(.05,.10,2*Ht-1.2),ho.m); P.box((0,0,1+e*(Ht-.47)),(2*Wd-1.2,.10,.05),ho.m)
        for s_ in(-1,1): P.box((e*(Wd-.2),s_*.70,1),(.25,.12,2*Ht-.6),dark); P.box((0,s_*.70,1+e*(Ht-.2)),(2*Wd-.6,.12,.25),dark)
        for i in range(30):
            z=1-Ht+.6+i*(2*Ht-1.2)/29; P.box((e*(Wd+.0),-.68,z),(.62,.10,.22),dark,0,.02); P.box((e*(Wd+.0),-.74,z),(.30,.03,.05),ho.m)
        for i in range(50): x=-Wd+.6+i*(2*Wd-1.2)/49; P.box((x,-.68,1+e*Ht),(.22,.10,.62),dark,0,.02); P.box((x,-.74,1+e*Ht),(.05,.03,.30),ho.m)
    # a net of thin rods with a light at every knot, around an open middle
    kn=[(x,z) for x in np.arange(-12,12.1,1.5) for z in np.arange(-5.4,8,1.5)]; kn=[(x+r.normal(0,.18),z+r.normal(0,.18)) for x,z in kn]; open_=lambda x,z:(x/8.6)**2+((z-.2)/3.9)**2<1
    for i,(x,z) in enumerate(kn):
        if open_(x,z): continue
        P.box((x,0,z),(.085,.085,.085),ho.m)
        for (u,v) in kn[i+1:]:
            if math.hypot(u-x,v-z)<2.05 and not open_(u,v) and not open_((u+x)/2,(v+z)/2): P.rod((x,0,z),(u,0,v),.016,steel,5)
    gm=P.mesh("gate"); [putm(gm,T_((0,GAP*(i+.5),0)),"gate") for i in range(-1,96)]
    # the words
    ws=[]
    for wd in TOK: me=words(wd,1.5*.62,steel); q=[v.co.x for v in me.vertices]; ws.append(max(max(q)-min(q)+1.5*.55,1.35))
    c0=-(sum(ws)+.42*5)/2
    for i,w_ in enumerate(ws): X[i]=c0+w_/2; c0+=w_+.42
    say("widths",ws,X)
    g=glass(glow=1.1).m; H=1.5
    for i,wd in enumerate(TOK):
        last=i==5; ink=Mat("ink","000000",1.); d0=.75+.42*i; dim=(lambda t,d0=d0:1-.93*ss(d0,d0+.35,t)+.55*ss(3.4,4.2,t)*(1-HOT(t))) if not last else (lambda t,d0=d0:1-.93*ss(d0,d0+.35,t)+.6*ss(3.4,4.2,t)+5*HOT(t)); ink.set(Emission_Color=WARM,Emission_Strength=val(ink,lambda t,dim=dim:9*dim(t))); gl=g
        if last: gg=glass("glasslast",glow=1.1); gg.set(Emission_Color=CLAY); base=gg.p.inputs["Emission Strength"].links[0].from_socket; gg.set(Emission_Strength=gg.math("ADD",base,val(gg,lambda t:2.2*HOT(t)**2+30*s5(10.7,11.4,t)))); gl=gg.m
        b,tx,wi=token(wd,H,gl,ink.m); f=lambda t,i=i:T_((X[i],yy(t)+.25*math.sin(t*.9+i),.07*math.sin(t*1.3+i*1.1)))@rot(3*nz(t,i,.4),"Z")@rot(2*nz(t,i+4,.4),"Y"); move(b,f); move(tx,f)
        # the same word as numbers
        nm=Mat("num","000000",1.); on=lambda t,d0=d0:ss(d0+.1,d0+.4,t)*(1-ss(3.5,4.3,t)); nm.set(Emission_Color="ffb98c",Emission_Strength=val(nm,lambda t,on=on:8*on(t)))
        cols=max(1,int((wi-.3)/.62)); vs=[]
        for k in range(7):
            body="\n".join(" ".join(f"{r.normal(0,.8):+.2f}" for _ in range(cols)) for _ in range(6)); me=words(body,.205,nm.m,"sans",.004); c_=np.array([v.co[:] for v in me.vertices]); me.transform(T_((-(c_[:,0].max()+c_[:,0].min())/2,-.05,-(c_[:,2].max()+c_[:,2].min())/2))); o=link(bpy.data.objects.new("num",me)); move(o,f); vs.append(o)
        for fr in span():
            t=fr/FPS; pick=int(fr/3+i*2)%7
            for k,o in enumerate(vs): o.hide_render=not(k==pick and on(t)>.01); o.keyframe_insert("hide_render",frame=fr)
        # its list of values hanging below, redrawn by every layer
        vm=Mat("vals","000000",.5); a=vm.attr("r"); L=val(vm,LAY); wn=vm.n("TexWhiteNoise",{"noise_dimensions":"2D"},Vector=vm.n("CombineXYZ",X=vm.math("ADD",vm.math("MULTIPLY",a,913.),i*7.1),Y=vm.math("FLOOR",L)).outputs[0]).outputs[0]; wn2=vm.n("TexWhiteNoise",{"noise_dimensions":"2D"},Vector=vm.n("CombineXYZ",X=vm.math("ADD",vm.math("MULTIPLY",a,913.),i*7.1),Y=vm.math("SUBTRACT",vm.math("FLOOR",L),1.)).outputs[0]).outputs[0]; v_=vm.n("Mix",{"data_type":"FLOAT"},i0=vm.rng(vm.math("FRACT",L),0,.45,0,1),i2=wn2,i3=wn).outputs[0]
        grow=vm.math("LESS_THAN",vm.attr("row"),val(vm,lambda t,d0=d0:1.05*ss(d0,d0+1.1,t))); vm.set(Emission_Color=vm.ramp(v_,(0,"1f8fb0"),(.30,"0a2a3a"),(.52,"1a0e0a"),(.72,"c4522c"),(1,"ffe0bd")),Emission_Strength=vm.math("MULTIPLY",vm.math("MULTIPLY",vm.math("ADD",vm.math("POWER",vm.math("ABSOLUTE",vm.math("SUBTRACT",v_,.5)),2.),.03),30.),vm.math("MULTIPLY",grow,val(vm,(lambda t:1.+1.6*HOT(t)) if last else (lambda t:1-.85*HOT(t))))),Coat_Weight=.6)
        C=[(( c-3)*.20,0,-1.05-.20*q) for q in range(22) for c in range(7)]; o=boxes(C,[(.165,.12,.165)]*len(C),vm.m,"vals",r=r.random(len(C)),row=[q/22 for q in range(22) for c in range(7)]); move(o,f)
        l=noglint(lamp("POINT",(0,0,0),(0,1,0),60,"ffae74",.4)); move(l,lambda t,f=f:f(t)@T_((0,-.9,.2))); vary(l.data,"energy",(lambda t:70+900*HOT(t)) if last else (lambda t:70*(1-.8*HOT(t))))
    # attention: every word looks back at the ones before it, differently in every layer
    pats=[]
    for k in range(16):
        P=Pile(); late=k>=11; m=Mat("arc%d"%k,"000000",1.); a=m.attr("c"); u=m.co("UV") if False else None
        W_=[(j,i,float(r.random()**2.4)) for j in range(1,6) for i in range(j)]
        if late: W_=[(5,i,.45+.55*r.random()) for i in range(5)]+[(j,i,.12*r.random()) for j in range(1,5) for i in range(j)]
        for j,i,w in W_:
            if w<.05: continue
            x0,x1=X[i],X[j]; h=.45+.30*(x1-x0)*(.8+.4*r.random()); n=60; k0=len(P.C); pts=[(x0+(x1-x0)*s,-.02+.35*math.sin(math.pi*s)*(r.random()-.5 if False else .4*math.sin(k+j*3+i)),.80+h*math.sin(math.pi*s)**.85) for s in np.linspace(0,1,n)]; P.hose(pts,.012+.060*w,m.m,8)
            for q in range(n): P.C[k0+q*8:k0+q*8+8]=[q/(n-1)]*8
        on=lambda t,k=k:(lambda q:0. if q<0 else (1-ss(.55,1.,q)))((LAY(t)-.5)%1.) if (t>2.7 and int(LAY(t)-.5)%11==k and k<11 and t<8.9) or (k>=11 and t>=8.9 and int(LAY(t)-.5)%5==k-11) else 0.
        q=val(m,lambda t:((LAY(t)-.5)%1.)*1.7); lead=m.math("SUBTRACT",q,a); m.set(Emission_Color=m.mix(m.rng(lead,0,.35,0,1),"fff4e2","ff8f56"),Emission_Strength=m.math("MULTIPLY",m.math("MULTIPLY",m.math("GREATER_THAN",lead,0.),val(m,on)),m.math("ADD",m.math("MULTIPLY",m.math("EXPONENT",m.math("MULTIPLY",lead,-7.)),24.),5.))); o=putm(P.mesh("arcs"),Matrix()); move(o,lambda t:T_((0,yy(t),0)))
        for fr in span(): o.hide_render=on(fr/FPS)<=0; o.keyframe_insert("hide_render",frame=fr)
    fogall(.020,"050a16","0a1730",("ink","num","vals","glass","glasslast","halo")+tuple("arc%d"%k for k in range(16)),start=9.,z0=-.3,z1=.5)
    top=noglint(lamp("AREA",(0,0,8),(0,0,0),700,"7fb0ff",9.)); move(top,lambda t:T_((0,yy(t)+3,7.6))); rim=noglint(lamp("AREA",(0,0,0),(0,1,0),500,"ffb98a",6.)); move(rim,lambda t:look((9,yy(t)+9,3),(0,yy(t),0)))
    shootcam(cam,lambda t:26-5*ss(2.4,3.8,t)+8*ss(9,10.6,t),focus=lambda t:max((cam(t).to_translation()-V((X[5]*HOT(t)+(1-HOT(t))*AT(t)[0],yy(t),0))).length,.35),stop=2.2,clip=(.03,900)); bloom(.55,.62,1.1); reel(N)
main(scene)
