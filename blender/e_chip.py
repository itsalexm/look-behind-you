"""The chip as a city. Same layout as the picture on the die. 1000 units across; the avenue runs along +y at x=500."""
from fx import *; from floorplan import plan
N=116; ZL=Keys([(-.5,math.log(1500)),(0,math.log(520)),(.55,math.log(200)),(1.2,math.log(88)),(1.75,math.log(36)),(2.2,math.log(19)),(2.8,math.log(13)),(3.7,math.log(12)),(4.8,math.log(11))]); ZK=lambda t:math.exp(ZL(t)); YY=Keys([(-.5,500),(0,500),(.7,500),(1.5,516),(2.1,556),(2.7,622),(3.6,760),(4.2,868),(4.8,985)])
ZZ=ZK
def cam(t):
    t-=.5
    p=V((500+2.2*math.sin(t*1.9)*ss(1.6,2.6,t),YY(t),ZZ(t))); k=s5(.75,2.35,t); th=math.radians(90*(1-k)+3*k); f=V((0,math.cos(th),-math.sin(th))); u=V((0,math.sin(th),math.cos(th))); return look(p,p+f,7*math.sin(t*2.3)*ss(2.0,3.0,t),u)
def scene():
    global ZK
    Z0=ZK; ZK=lambda t:Z0(t-.5)
    sc=start(1920,1080,PCT,SPP,exposure=.5,world="02030a",wk=1.); B=plan()
    HT=lambda b:b[5]*(1.0+.9*(abs((b[0]+b[2])/2-500)<150))
    si=Mat("si","14100f",.2,Metallic=.7,Coat_Weight=.8); q=si.co(); c=si.attr("c","Color"); lw=si.n("LayerWeight",Blend=.4).outputs["Facing"]; hs=si.n("HueSaturation",Hue=si.math("ADD",.46,si.math("MULTIPLY",lw,.12)),Saturation=1.15,Value=1.3,Color=c).outputs[0]; sp=si.n("SeparateXYZ",Vector=q).outputs; lay=si.math("FRACT",si.math("DIVIDE",sp[2],2.4)); si.set(Base_Color=si.mix(si.rng(lay,.40,.46,0,1),hs,"060507"),Roughness=si.rng(si.noise(q,.8,5),.3,.7,.14,.34))
    met=Mat("metal","d98a4e",.22,Metallic=1.); a=met.attr("r"); met.set(Base_Color=met.ramp(a,(0,"b8622f"),(.55,"dd9a58"),(1,"f1cf94")),Roughness=met.rng(met.noise(met.co(),1.8,4),.3,.7,.14,.32))
    pal={"sram":(.085,.040,.15),"logic":(.24,.095,.025),"core":(.020,.11,.14),"io":(.27,.17,.045)}; C=[];S=[];K=[]; r=np.random.default_rng(3); cols={}
    for i,b in enumerate(B): h=HT(b); cols[i]=np.array(pal[b[4]])*r.uniform(.8,1.5); C.append(((b[0]+b[2])/2,(b[1]+b[3])/2,h/2-2)); S.append((b[2]-b[0],b[3]-b[1],h+4)); K.append(cols[i])
    boxes(C,S,si.m,"blocks",c=K); obj("ground",[(-400,-400,0),(1400,-400,0),(1400,1500,0),(-400,1500,0)],[(0,1,2,3)],[Mat("ground","2a170a",.16,Metallic=.9,Coat_Weight=.5).m])
    # roofs: every kind of block has its own small architecture
    C=[];S=[];K=[]; Cm=[];Sm=[];Rm=[]; Ce=[];Se=[];Re=[]
    for i,b in enumerate(B):
        x0,y0,x1,y1,k,_=b; h=HT(b); near=abs((x0+x1)/2-500)<190
        if not near and k!="core": continue
        if k=="sram":
            g=2.6 if near else 6
            for x in np.arange(x0+1.6,x1-1.4,g):
                if (x-x0)%16<1.8: continue
                for y in np.arange(y0+1.6,y1-1.4,g*1.5):
                    if (y-y0)%24<2.2: continue
                    C.append((x,y,h+.35)); S.append((g*.62,g*1.15,.9)); K.append(cols[i]*r.uniform(.7,1.7))
        elif k=="logic":
            for _ in range(int((x1-x0)*(y1-y0)*(.10 if near else .02))): w,d=r.uniform(.6,2.6),r.uniform(.6,2.6); z=r.lognormal(.3,.75); C.append((r.uniform(x0+1.5,x1-1.5),r.uniform(y0+1.5,y1-1.5),h+z/2)); S.append((w,d,z)); K.append(cols[i]*r.uniform(.5,1.8))
        elif k=="core":
            for x in np.arange(x0+3.5,x1-3,6.4):
                for y in np.arange(y0+4.5,y1-4,9.4):
                    z=r.uniform(3,13); C.append((x,y,h+z/2)); S.append((4.4,7.2,z)); K.append(cols[i]*r.uniform(.8,1.6)); C.append((x,y,h+z+.6)); S.append((2.8,5.2,1.2)); K.append(cols[i]*2.)
                    if near and r.random()<.4: Ce.append((x,y,h+z+1.25)); Se.append((.5,3.8,.14)); Re.append(r.random())
        else:
            for x in np.arange(x0+2,x1-1.5,3.6):
                for y in np.arange(y0+2,y1-1.5,3.6): Cm.append((x,y,h+.7)); Sm.append((2.2,2.2,1.4)); Rm.append(r.random())
        if near:                                         # wiring over the roofs
            for _ in range(int((x1-x0)*(y1-y0)/70)):
                L=r.uniform(6,min(34,max(7,x1-x0,y1-y0))); al=r.random()<.5; z=h+r.choice([2.6,3.8,5.2]); x,y=r.uniform(x0,x1),r.uniform(y0,y1); lit=r.random()<.16
                (Ce if lit else Cm).append((x,y,z)); (Se if lit else Sm).append((L,.42,.34) if al else (.42,L,.34)); (Re if lit else Rm).append(r.random()); Cm.append((x,y,(z+h)/2)); Sm.append((.5,.5,z-h)); Rm.append(r.random())
    # canyon walls: nine layers of copper with posts between them
    for b in B:
        x0,y0,x1,y1,k,_=b; h=HT(b)
        for sx,face in((x1,1),(x0,-1)):
            if not ((face==1 and 440<sx<489) or (face==-1 and 511<sx<560)): continue
            z=1.2; li=0
            while z<h-1:
                y=y0
                while y<y1-1.5:
                    L=min(r.uniform(2,18),y1-y-.4); th=.34+.10*li; pr=r.uniform(.5,2.0); lit=r.random()<.085; (Ce if lit else Cm).append((sx+face*pr/2,y+L/2,z)); (Se if lit else Sm).append((pr,L,th if not lit else .22)); (Re if lit else Rm).append(r.random())
                    for _ in range(int(L/2.4)): Cm.append((sx+face*pr*.6,y+r.uniform(.3,L-.3),z+1.2)); Sm.append((.34,.34,2.4)); Rm.append(r.random())
                    y+=L+r.uniform(.3,1.8)
                z+=2.4; li+=.35
    # the avenue: long parallel tracks and bridges
    for x in np.arange(489.4,511,1.18):
        y=0.
        while y<1200: L=r.uniform(30,160); lit=r.random()<.34; (Ce if lit else Cm).append((x,y+L/2,.35 if lit else .3)); (Se if lit else Sm).append((.30 if lit else .72,L,.3)); (Re if lit else Rm).append(r.random()); y+=L+r.uniform(1,4)
    for _ in range(64): y=r.uniform(560,1000); z=r.uniform(20,48); Cm.append((500,y,z)); Sm.append((26,r.uniform(.6,2.4),r.uniform(.5,1.6))); Rm.append(r.random())
    boxes(C,S,si.m,"roofs",c=K); boxes(Cm,Sm,met.m,"metal",r=Rm)
    e=Mat("pulse","000000",.5); a=e.attr("r"); q=e.n("SeparateXYZ",Vector=e.co()).outputs; ph=e.math("FRACT",e.math("ADD",e.math("ADD",e.math("MULTIPLY",e.math("ADD",q[0],q[1]),-.020),e.math("MULTIPLY",a,9.)),val(e,lambda t:t*1.5))); e.set(Emission_Color=e.ramp(a,(0,"ff8a4a"),(.6,"ffc48a"),(.78,"fff1dc"),(.8,"62d9ff"),(1,"8fe6ff")),Emission_Strength=e.math("ADD",e.math("MULTIPLY",e.math("POWER",ph,9.),46.),1.3)); boxes(Ce,Se,e.m,"pulses",r=Re); say("boxes",len(C),len(Cm),len(Ce))
    # a round shaft at the far end
    P=Pile(); w=Mat("shaft","2a2320",.24,Metallic=1.).m; hot=glow("hot","ffb27a",14.); Yv=940
    for i in range(16):
        y=Yv+i*5.2; pts=lambda rr:[(500+rr*math.cos(a),y,11.5+rr*math.sin(a)) for a in np.linspace(0,2*math.pi,65)]; P.hose(pts(9.4),.8,w,10); P.hose(pts(8.5),.12,hot,6)
    putm(P.mesh("via"),Matrix()); obj("wall",[(380,Yv+2,-5),(490,Yv+2,-5),(490,Yv+2,90),(380,Yv+2,90),(510,Yv+2,-5),(620,Yv+2,-5),(620,Yv+2,90),(510,Yv+2,90),(490,Yv+2,21),(510,Yv+2,21),(510,Yv+2,90),(490,Yv+2,90)],[(0,1,2,3),(4,5,6,7),(8,9,10,11)],[w])
    g=glass(glow=1.).m; ink=glow("ink",WARM,10.); SP=[(-.34,.17),(.30,.20),(-.30,-.10),(.05,.05),(.33,-.13),(-.02,-.24)]
    for i,wd in enumerate(TOK):
        b,tx,wi=token(wd,2.7,g,ink)
        def f(t,i=i): T_c=cam(t); D=26+7*i+60*(1-ss(1.,2.5,t))+80*ss(4.4,5.1,t); return T_(T_c@V((SP[i][0]*18*(1+.16*i),SP[i][1]*18*(1+.16*i),-D)))@T_c.to_3x3().to_4x4()@rot(-90,"X")@rot(7*nz(t,i,.5),"Y")@rot(9*nz(t,i+3,.5),"Z")@Matrix.Scale(.02+.98*ss(1.0+.05*i,2.0+.05*i,t),4)
        move(b,f); move(tx,f); l=noglint(lamp("POINT",(0,0,0),(0,1,0),5200,"ffab6a",1.2)); move(l,lambda t,f=f:T_(f(t).to_translation()))
    lamp("AREA",(300,300,520),(500,560,0),1.5e6,"ffcf9e",240.); lamp("AREA",(860,900,380),(500,650,0),1.3e6,"5fa8ff",260.); fogall(.0042,"120a08","0a1526",("ink","pulse","hot","glass"),start=20.)
    shootcam(cam,lambda t:36-17*ss(1.1,2.7,t),focus=lambda t:max(ZK(t),30) if t<2.1 else 34.,stop=.35,clip=(.2,4000)); bloom(.5,.6,1.1); reel(N)
main(scene)
