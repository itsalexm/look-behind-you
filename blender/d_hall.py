"""Out of the cable, down the data center aisle, onto one chip. Metres, aisle along +y."""
from fx import *; from floorplan import plan
N=132; YT=21.0; CX=.62; DIE=V((CX+.02,YT+.02,.985)); DS=.052      # the die: 52 mm, a little larger than life
P_=Keys([(0,(0,-1.2,2.62)),(.45,(0,1.2,2.55)),(1.1,(-.05,5.2,1.75)),(2.1,(-.12,12.6,1.32)),(2.9,(-.05,17.6,1.62)),(3.6,(.30,20.3,1.78)),(4.3,(CX-.02,YT-.10,1.42)),(5.0,(DIE.x,DIE.y-.004,1.075)),(5.5,(DIE.x,DIE.y,DIE.z+.012))])
A_=Keys([(0,(0,5,2.45)),(1.1,(0,14,1.35)),(2.1,(0,20,1.25)),(2.9,(.45,YT+.6,1.0)),(3.6,(CX,YT+.10,.95)),(4.3,(DIE.x,DIE.y+.012,DIE.z)),(5.0,(DIE.x,DIE.y+.0005,DIE.z)),(5.5,(DIE.x,DIE.y+.0002,DIE.z-.1))])
def cam(t):
    p=V(P_(t)); a=V(A_(t)); u=ss(4.0,4.8,t); up=UPV.lerp(V((0,1,0)),.02+.98*ss(3.0,4.4,t)).normalized(); return look(p,a,-9*ss(1.9,2.6,t)*(1-ss(2.9,3.8,t))+4*math.sin(t*2)*(1-ss(3,4,t)),up)
def diepic(B,n=4096):
    c=np.zeros((n,n,4),np.float32); c[...,3]=1; r=np.random.default_rng(3); s=n/1000; yy,xx=np.mgrid[0:n,0:n]; c[...,:3]=(.012,.007,.005)
    pal={"sram":(.085,.040,.15),"logic":(.24,.095,.025),"core":(.020,.11,.14),"io":(.27,.17,.045)}
    for x0,y0,x1,y1,k,h in B:
        a,b,e,f=int(x0*s),int(y0*s),int(x1*s),int(y1*s); sub=np.array(pal[k])*r.uniform(.7,1.3); q=xx[b:f,a:e]; w=yy[b:f,a:e]
        if k=="sram": t=(.45+.55*(((q-a)//6%2)^((w-b)//10%2)))*(1-.7*((q-a)%74<5))*(1-.7*((w-b)%98<5))
        elif k=="logic": t=(.25+1.*r.random(((f-b)//5+1,(e-a)//9+1)).repeat(5,0).repeat(9,1)[:f-b,:e-a])
        elif k=="core": t=.35+.9*((q-a)%26<17)*((w-b)%40<31)*(.6+.4*((q-a)%5<3))
        else: t=.4+.6*((q-a+w-b)%12<7)
        c[b:f,a:e,:3]=sub*t[...,None]
    for _ in range(5200):
        L=int(r.integers(20,150)*n/4096*2); a,b=int(r.integers(0,n-L)),int(r.integers(0,n-3)); q=np.array([(.9,.42,.14),(1.,.72,.42),(.25,.62,.85)][int(r.choice(3,p=[.5,.35,.15]))])*r.uniform(.1,.8); (c.__setitem__((slice(b,b+3),slice(a,a+L),slice(0,3)),q) if r.random()<.5 else c.__setitem__((slice(a,a+L),slice(b,b+3),slice(0,3)),q))
    for i in range(19): a=int((489.4+i*1.18)*s); c[:,a:a+2,:3]=np.array([(1.,.6,.3),(.5,.8,1.),(1.,.85,.65)][i%3])*.5
    im=bpy.data.images.new("die",n,n,float_buffer=True); im.colorspace_settings.name="Non-Color"; im.pixels.foreach_set(c.ravel()); im.update(); return im
def scene():
    sc=start(1920,1080,PCT,SPP,exposure=.75,world="02040a",wk=1.)
    blk=Mat("black","15171a",.42,Metallic=.6).m; blk2=Mat("black2","24272c",.36,Metallic=.7).m; frm=Mat("frame","0c0d0f",.35,Metallic=.5).m; alu=Mat("alu","b7bcc2",.28,Metallic=1.).m; nick=Mat("nickel","d8d3c8",.20,Metallic=1.).m; cop=Mat("copper","d98a5c",.24,Metallic=1.); cop.set(Roughness=cop.rng(cop.noise(cop.scale(cop.co(),(9,140,9)),4,4),.3,.7,.16,.36)); gold=Mat("gold","e6b45c",.22,Metallic=1.).m; port=Mat("port","050505",.5).m
    led=Mat("led","000000",.4); c=led.attr("c"); bl=led.math("GREATER_THAN",led.math("FRACT",led.math("ADD",led.math("MULTIPLY",c,57.),val(led,lambda t:t*2.7))),.32); led.set(Emission_Color=led.ramp(c,(0,"38ff9a"),(.42,"3bffa8"),(.55,"49b8ff"),(.72,"6fd0ff"),(.9,"ffb066")),Emission_Strength=led.math("MULTIPLY",bl,6.))
    cab=[Mat("cab%d"%i,h,.42).m for i,h in enumerate(("e8c23c","27b3a8","d97757","2b2e34","e7e3da"))]
    mesh=Mat("mesh","1b1d21",.4,Metallic=.7); q=mesh.co(); v=mesh.vor(mesh.scale(q,(70,70,70)),1.,rnd=0.); mesh.set(Base_Color=mesh.mix(mesh.rng(v,.30,.36,0,1),"010101","33373d"),Roughness=mesh.rng(v,.3,.36,.9,.32))
    def rack(k):
        """Front faces -x side; the rack spans y 0..0.62, z 0..2.3, x 0..1.1"""
        P=Pile(); r=np.random.default_rng(40+k); P.box((.56,.31,1.15),(1.08,.60,2.28),blk); 
        for y in(.012,.608): P.box((.0,y,1.15),(.05,.024,2.3),frm,0,.004)
        P.box((.0,.31,2.285),(.06,.62,.04),frm); P.box((0,.31,.03),(.06,.62,.06),frm); z=.09; n=0
        while z<2.18:
            u=[.178,.0445,.089][0 if k!=2 and n%7!=3 else r.integers(1,3)]; h=u-.006; zz=z+u/2
            if u>.1:
                P.box((-.004,.31,zz),(.03,.545,h),blk2,0,.004); P.box((-.021,.31,zz+.012),(.006,.50,h-.060),mesh.m); P.box((-.024,.31,zz-h/2+.018),(.008,.50,.020),frm,0,.002)
                for y in(.052,.568): P.rod((-.050,y,zz-h*.34),(-.050,y,zz+h*.34),.006,alu,8); [P.rod((-.02,y,zz+e*h*.34),(-.053,y,zz+e*h*.34),.005,alu,8) for e in(-1,1)]
                for i in range(8): P.box((-.029,.10+i*.058,zz-h/2+.018),(.004,.007,.005),led.m,r.random())
                for i in range(4): P.box((-.026,.115+i*.13,zz+h/2-.013),(.003,.055,.004),led.m,.42+.2*r.random())
            else:
                P.box((-.004,.31,zz),(.03,.545,h),blk2,0,.003)
                for i in range(20):
                    y=.075+i*.0247
                    for e in((-.25,.25) if u>.06 else (0,)):
                        P.box((-.0205,y,zz+e*u),(.004,.016,.013),port); P.box((-.0225,y,zz+e*u+.0105),(.002,.004,.003),led.m,r.random())
                        if r.random()<.75:
                            sd=-1 if y<.31 else 1; ye=.012 if sd<0 else .608; dz=r.uniform(-.10,.02); m=cab[r.choice([0,1,2,3,4],p=[.30,.28,.14,.18,.10])]; pts=spline([(-.022,y,zz+e*u),(-.050,y,zz+e*u-.004),(-.085-.03*r.random(),y+sd*.05,zz+e*u-.03),(-.075,(y+ye)/2+sd*.05,zz+dz-.03),(-.05,ye+sd*.0,zz+dz*2-.05),(-.045,ye,zz+dz*2-.25)],16); P.hose(pts,.0036,m,6); P.box((-.034,y,zz+e*u),(.024,.0125,.0105),cab[3] if r.random()<.5 else alu)
            z+=u; n+=1
        for i in range(9): y=.03+.002*i if i%2 else .59-.002*i; P.hose(spline([(-.05,y,.2+r.random()*.3),(-.062-.01*r.random(),y,1.0),(-.05,y,1.7),(-.03,y,2.32),(.2,y,2.5)],18),.0045,cab[r.integers(0,5)],6)
        return P.mesh("rack%d"%k)
    RK=[rack(k) for k in range(4)]; GAP=.92
    for i in range(-3,96):
        y=i*.63
        for e in(-1,1):
            if e>0 and YT-.75<y+.31<YT+.75: pass
            M=T_((GAP,y,0)) if e>0 else T_((-GAP,y+.62,0))@rot(180,"Z"); putm(RK[int(rng.integers(0,4)) if i%5 else 2],M)
    # floor, ceiling, trays, light strips
    fl=Mat("floor","2a2f36",.12,Coat_Weight=.4); q=fl.n("SeparateXYZ",Vector=fl.co()).outputs; ed=fl.math("MAXIMUM",fl.math("GREATER_THAN",fl.math("ABSOLUTE",fl.math("SUBTRACT",fl.math("FRACT",fl.math("DIVIDE",q[0],.6)),.5)),.494),fl.math("GREATER_THAN",fl.math("ABSOLUTE",fl.math("SUBTRACT",fl.math("FRACT",fl.math("DIVIDE",q[1],.6)),.5)),.494)); fl.set(Base_Color=fl.mix(ed,fl.ramp(fl.noise(fl.co(),1.6,5),(.3,"20242a"),(.7,"353b43")),"050506"),Roughness=fl.rng(fl.noise(fl.co(),7.,6,.7),.3,.75,.06,.30)); obj("floor",[(-3,-4,0),(3,-4,0),(3,70,0),(-3,70,0)],[(0,1,2,3)],[fl.m]); obj("roof",[(-3,-4,3.4),(3,-4,3.4),(3,70,3.4),(-3,70,3.4)],[(3,2,1,0)],[blk])
    P=Pile(); st=glow("strip","dfeeff",15.); warm=glow("warm","ff9a5c",10.)
    for i in range(-1,34): P.box((0,i*2.1,3.02),(1.25,.055,.02),st); P.box((0,i*2.1,3.045),(1.32,.11,.03),frm)
    for x in(-.42,.42):
        for e in(-.14,.14): P.box((x+e,33,2.74),(.012,74,.06),alu)
        for i in range(0,250): P.box((x,-3+i*.3,2.715),(.28,.02,.01),alu)
        for j in range(26): a=rng.uniform(-.115,.115); b=rng.uniform(.0,.045); ph=rng.uniform(0,6); P.hose([(x+a+.012*math.sin(y*.9+ph),y,2.735+b+.006*math.sin(y*1.7+ph)) for y in np.linspace(-4,70,130)],.0065,cab[[0,0,1,2,4][j%5]],5)
    for e in(-1,1): P.box((e*.905,33,.012),(.02,74,.012),warm)
    putm(P.mesh("ceiling"),Matrix())
    # the tray that is pulled out into the aisle
    P=Pile(); pcb=Mat("pcb","0f1b17",.38,Coat_Weight=.5); q=pcb.co(); br=pcb.n("TexBrick",Vector=pcb.scale(q,(60,60,60)),Mortar_Size=.03).outputs[1]; tr=pcb.n("TexWave",{"wave_type":"BANDS","bands_direction":"DIAGONAL"},Vector=q,Scale=420,Distortion=5.,Detail=1.).outputs[1]; pcb.set(Base_Color=pcb.mix(pcb.rng(tr,.62,.7,0,1),"0d1a16","1d3a31"),Normal=pcb.bump(tr,.00006,.4))
    x0,x1=.12,1.0; P.box(((x0+x1)/2,YT,.900),(x1-x0,.545,.012),blk2,0,.002); P.box(((x0+x1)/2,YT,.9105),(x1-x0-.03,.51,.005),pcb.m)
    for e in(-1,1): P.box(((x0+x1)/2,YT+e*.268,.935),(x1-x0,.006,.075),alu)
    P.box((x0,YT,.935),(.012,.545,.075),blk2,0,.003); [P.rod((x0-.03,YT+e*.21,.935),(x0-.03,YT+e*.12,.935),.006,alu) for e in(-1,1)]
    cer=Mat("ceramic","20252b",.5).m; tan=Mat("tan","b08a5a",.5).m; GX=[.26,.46,CX+.02,.86]; hs=[]
    for gx in GX:
        for e in(-1,1):
            c_=V((gx,YT+e*.135,.913)) if gx!=CX+.02 or e<0 else V((gx,YT+.135,.913))
            if gx==CX+.02 and e>0: c_=V((DIE.x,DIE.y,.913))
            me_=(gx==CX+.02 and e>0); P.box((c_.x,c_.y,.918),(.135,.165,.006),pcb.m)
            for i in range(26):
                for s_ in(-1,1): P.box((c_.x-.062+i*.005,c_.y+s_*.078,.9225),(.0028,.005,.0022),tan if i%3 else cer)
            if not me_:
                for i in range(17): P.box((c_.x-.056+i*.007,c_.y,.958),(.0022,.145,.062),cop.m)
                P.box((c_.x,c_.y,.927),(.122,.15,.012),cop.m,0,.002)
                for a in(-1,1): P.rod((c_.x-.06,c_.y+a*.04,.962),(c_.x+.06,c_.y+a*.04,.962),.006,nick)
            else:
                P.box((c_.x,c_.y,.9235),(.104,.100,.005),pcb.m); P.box((c_.x,c_.y,.9265),(.098,.094,.0012),gold)
    putm(P.mesh("tray"),Matrix())
    # the open chip: silicon, memory stacks, gold edge, raised to where the camera lands
    P=Pile(); z=DIE.z; h=z-.927; P.box((DIE.x,DIE.y,.927+h/2-.001),(.100,.096,h-.002),cer,0,.002); P.box((DIE.x,DIE.y,z-.0012),(.092,.088,.001),pcb.m)
    for e in(-1,1):
        for i in range(4): P.box((DIE.x+e*.0355,DIE.y-.031+i*.0207,z-.0005),(.0135,.0185,.0016),cer,0,.0004); P.box((DIE.x+e*.0355,DIE.y-.031+i*.0207,z+.0004),(.0105,.0155,.0002),nick)
    for i in range(60):
        for e in(-1,1): P.box((DIE.x-.0265+i*.0009,DIE.y+e*.0285,z-.0006),(.00045,.0016,.0006),gold); P.box((DIE.x-.043+i*.00146,DIE.y+e*.0415,z-.0005),(.0009,.0016,.0008),tan)
    putm(P.mesh("package"),Matrix()); B=plan(); im=diepic(B); d=Mat("die","101010",.16,Metallic=.85,Coat_Weight=1.,Coat_Roughness=.02); q=d.co("UV"); tx=d.n("TexImage",{"image":im,"interpolation":"Cubic"},Vector=q).outputs[0]; lw=d.n("LayerWeight",Blend=.5).outputs["Facing"]; hs_=d.n("HueSaturation",Hue=d.math("ADD",.5,d.math("MULTIPLY",d.math("ADD",lw,d.noise(q,1.4,2)),.16)),Saturation=1.15,Value=.8,Color=tx).outputs[0]; pw=val(d,lambda t:.05+.30*ss(3.9,5.2,t)); d.set(Base_Color=hs_,Emission_Color=tx,Emission_Strength=pw)
    s=DS/2; o=obj("die",[(DIE.x-s,DIE.y-s,z),(DIE.x+s,DIE.y-s,z),(DIE.x+s,DIE.y+s,z),(DIE.x-s,DIE.y+s,z)],[(0,1,2,3)],[d.m]); u=o.data.uv_layers.new(); u.data.foreach_set("uv",[0,0,1,0,1,1,0,1])
    L1=lamp("AREA",(.35,YT-.25,1.75),(DIE.x,DIE.y,z),.7,"ffd9b0",.35); L2=lamp("AREA",(1.0,YT+.55,1.5),(DIE.x,DIE.y,z),.9,"8fc8ff",.3)
    for l_ in(L1,L2): e_=l_.data.energy; vary(l_.data,"energy",lambda t,e_=e_:e_*(1+2.4*(1-ss(4.3,4.95,t))))
    # the words lead the way and dive in first
    g=glass(glow=1.).m; ink=glow("ink",WARM,10.); SP=[(-.34,.17),(.30,.20),(-.30,-.10),(.05,.05),(.33,-.13),(-.02,-.24)]
    for i,wd in enumerate(TOK):
        b,tx,wi=token(wd,.15,g,ink)
        def f(t,i=i):
            la=(.16+.035*i)*(1-.35*ss(3,4,t)); T=t+la*1.3; p=V(P_(min(T,5.5))) if t<3.2 else V(P_(min(T+.25*ss(3.2,3.8,t),5.5))); T_c=cam(t); D=1.5+.42*i; ah=T_c@V((SP[i][0]*(1+.12*i),SP[i][1]*(1+.12*i)-.02,-D)); k=ss(3.0+.09*i,3.95+.09*i,t); q=ah.lerp(DIE+V((0,0,.02)),k); M=T_c.to_3x3().to_4x4()@rot(-90,"X"); s_=max(1-.93*k,.0001)*(1-ss(3.9+.09*i,4.0+.09*i,t)*.999); return T_(q)@M@rot(7*nz(t,i,.5),"Y")@rot(9*nz(t,i+3,.5),"Z")@Matrix.Scale(s_,4)
        move(b,f); move(tx,f); l=lamp("POINT",(0,0,0),(0,1,0),2.2,"ffb070",.05); l.visible_glossy=False; l.visible_transmission=False; move(l,lambda t,f=f:T_(f(t).to_translation())); vary(l.data,"energy",lambda t,i=i:2.2*(1-ss(3.4+.09*i,4.0+.09*i,t)))
    # light from the cable mouth behind us at the start
    l=lamp("AREA",(0,-2.2,2.6),(0,6,1.2),10,"dfeaff",1.); vary(l.data,"energy",lambda t:420*(1-ss(.2,1.3,t)))
    fogall(.042,"060d18","0b1a2c",("ink","led","strip","warm","glass","die"),start=2.)
    shootcam(cam,lambda t:20+16*ss(3.2,4.6,t),focus=lambda t:(V(P_(t))-(V(P_(t)).lerp(DIE,ss(2.6,3.4,t))+cam(t).to_3x3()@V((0,0,-2.6))*(1-ss(2.6,3.4,t)))).length+.0005,stop=5.6,clip=(.0008,120)); bloom(.45,.6,1.1); reel(N)
main(scene)
