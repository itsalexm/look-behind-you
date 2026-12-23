"""Through the send button: the app on a real display, its lights, then the wires behind it. 1 unit = 1 display pixel."""
from fx import *
N=106; W,H=2560,1440; TX,TY=2131.0,1440-752.0; LENS=35.; Z0=W*LENS/36
def zed(t):  # height above the glass
    if t<2.35: return Z0*math.exp(-8.6*(.80*s5(0,2.9,t)/s5(0,2.9,2.35)+.20*(t/2.35)**2))
    return Z0*math.exp(-8.6)-(t-2.35)*6-46*(t-2.35)**1.7
def cam(t):
    z=zed(t); k=(max(z,0)/Z0)**1.22; x=TX+(W/2-TX)*k; y=TY+(H/2-TY)*k; r=16*ss(1.0,3.6,t); a=ss(2.3,3.6,t); return T_((x+a*.4*math.sin(t*2),y+a*.4*math.cos(t*1.7),z))@rot(r,"Z")@rot(3*a*math.sin(t*1.3),"X")
def scene():
    sc=start(1920,1080,PCT,SPP,look="None",world="000000",wk=0.); sc.view_settings.view_transform="Standard"; sc.cycles.max_bounces=6
    img=bpy.data.images.load(os.path.join(HERE,"tex_send.png")); px=np.empty(W*H*4,np.float32); img.pixels.foreach_get(px); px=px.reshape(H,W,4)[:,:,:3]; lina=lambda c:np.where(c<=.04045,c/12.92,((c+.055)/1.055)**2.4); say("button",px[int(TY)-3:int(TY)+3,int(TX)-6:int(TX)+7].round(2)[3,:,1])
    # the flat screen: smooth from afar, then its stripes of red, green and blue
    m=Mat("screen","000000",1.); m.set(Specular_IOR_Level=0.); uv=m.co("Object"); q=m.n("SeparateXYZ",Vector=uv).outputs; fx=m.math("FRACT",q[0]); fy=m.math("FRACT",q[1]); a=m.n("TexImage",{"interpolation":"Linear","image":img},Vector=m.scale(uv,(1/W,1/H,1))).outputs[0]; b=m.n("TexImage",{"interpolation":"Closest","image":img},Vector=m.scale(uv,(1/W,1/H,1))).outputs[0]; bs=m.n("SeparateColor",Color=b).outputs
    rows=m.math("MULTIPLY",m.rng(fy,.05,.12,0,1),m.rng(fy,.88,.95,1,0)); ch=[]
    for i in range(3):
        d=m.math("ABSOLUTE",m.math("SUBTRACT",fx,(i+.5)/3)); ch.append(m.math("MULTIPLY",m.math("MULTIPLY",m.rng(d,.10,.135,1,0),rows),m.math("MULTIPLY",bs[i],4.6)))
    lit=m.n("CombineColor",Red=ch[0],Green=ch[1],Blue=ch[2]).outputs[0]; near=lambda t:ss(420,90,max(zed(t),0)); m.set(Emission_Color=m.mix(val(m,near),a,lit),Emission_Strength=1.)
    pl=obj("screen",[(0,0,0),(W,0,0),(W,H,0),(0,H,0)],[(0,1,2,3)],[m.m]); T0_=next(f for f in range(0,N) if zed(f/FPS)<34)/FPS
    # the real lights take over once each pixel is tens of screen pixels wide
    led=Mat("led","0a0a0a",.25); c=led.attr("c","Color"); f=led.n("LayerWeight",Blend=.5).outputs["Facing"]; led.set(Emission_Color=c,Emission_Strength=led.math("MULTIPLY",led.rng(f,0,1,1.35,.45),1.),Coat_Weight=.4)
    base=box((0,0,-.16),(.235,.80,.34),.09,led.m,None,5); bv=np.array([v.co[:] for v in base.data.vertices]); bf=[tuple(p.vertices) for p in base.data.polygons]; bpy.data.objects.remove(base); nv=len(bv); VV=[];FF=[];CC=[]; n=0; x0,x1,y0,y1=int(TX)-46,int(TX)+46,int(TY)-28,int(TY)+28
    P=[(x,y) for x in range(x0,x1) for y in range(y0,y1)]; L_=lina(px); faces=np.array([list(f)+[-1]*(4-len(f)) for f in bf]); C=np.zeros((len(P)*3,3),np.float32); O=np.zeros((len(P)*3,3),np.float32)
    for j,(x,y) in enumerate(P):
        for i in range(3): C[j*3+i,i]=L_[y,x,i]*4.6+.004; O[j*3+i]=(x+(i+.5)/3,y+.5,0)
    allv=(bv[None]+O[:,None]).reshape(-1,3); me=bpy.data.meshes.new("leds"); FA=[tuple(int(q)+k*nv for q in f) for k in range(len(O)) for f in bf]; me.from_pydata(allv.tolist(),[],FA); me.materials.append(led.m); me.polygons.foreach_set("use_smooth",[True]*len(FA)); me.attributes.new("c","FLOAT_COLOR","POINT").data.foreach_set("color",np.concatenate([np.repeat(C,nv,0),np.ones((len(allv),1),np.float32)],1).ravel()); leds=link(bpy.data.objects.new("leds",me)); say("leds",len(O))
    # black grid between them
    gm=Mat("grid","050506",.32,Coat_Weight=.5).m; G=[]
    for x in range(x0,x1+1): G.append(((x,(y0+y1)/2,-.26),(.045,y1-y0,.18)))
    for y in range(y0,y1+1): G.append((((x0+x1)/2,y,-.27),(x1-x0,.045,.16)))
    def slabs(G,m):
        VV=[];FF=[]
        for (c,s) in G:
            k=len(VV); VV+=[(c[0]+a*s[0]/2,c[1]+b*s[1]/2,c[2]+d*s[2]/2) for a in(-1,1) for b in(-1,1) for d in(-1,1)]; FF+=[tuple(k+i for i in f) for f in((0,1,3,2),(4,6,7,5),(0,4,5,1),(2,3,7,6),(0,2,6,4),(1,5,7,3))]
        return obj("slabs",VV,FF,[m])
    grid=slabs(G,gm)
    for o,on in((pl,lambda t:t<T0_),(leds,lambda t:t>=T0_),(grid,lambda t:t>=T0_)):
        for fr in span(): o.hide_render=not on(fr/FPS); o.keyframe_insert("hide_render",frame=fr)
    # behind: gold wires with light running down them
    au=Mat("gold","7a5a34",.3,Metallic=1.); q=au.n("SeparateXYZ",Vector=au.co()).outputs; rr=au.attr("r"); cc=au.attr("c","Color"); ph=au.math("FRACT",au.math("ADD",au.math("ADD",au.math("MULTIPLY",q[2],.022),rr),val(au,lambda t:t*1.15))); pu=au.math("POWER",ph,34.); au.set(Emission_Color=cc,Emission_Strength=au.math("MULTIPLY",pu,7.))
    K=6; Vw=[];Fw=[];Rw=[];Cw=[]
    for (x,y) in P:
        if abs(x-TX)>34 or abs(y-TY)>24 or rng.random()<.80: continue
        cx,cy=x+.5+rng.normal(0,.05),y+.5+rng.normal(0,.05); d=math.hypot(cx-TX,cy-TY)
        if d<1.1: continue
        r=.028+.05*(rng.random()<.14); u=rng.random(); col=L_[y,x]*1.1+np.array([.5,.20,.08]); k=len(Vw)
        zs=[-.4,-3,-12,-40,-130,-420]; dx,dy=rng.normal(0,.5,2)
        for i,z in enumerate(zs):
            s=[0,0,.3,.8,1.4,2.][i]
            for j in range(K): Vw.append((cx+dx*s+r*math.cos(j*2*math.pi/K),cy+dy*s+r*math.sin(j*2*math.pi/K),z)); Rw.append(u); Cw.append((*col,1))
        for i in range(len(zs)-1):
            for j in range(K): Fw.append((k+i*K+j,k+i*K+(j+1)%K,k+(i+1)*K+(j+1)%K,k+(i+1)*K+j))
    w=obj("wires",Vw,Fw,[au.m],smooth=True); w.data.attributes.new("r","FLOAT","POINT").data.foreach_set("value",Rw); w.data.attributes.new("c","FLOAT_COLOR","POINT").data.foreach_set("color",np.array(Cw,np.float32).ravel()); say("wires",len(Vw)//36)
    # the six words fall past us
    gl=glass(glow=1.6).m; ink=glow("ink",WARM,9.); spot=[(-3.6,1.7),(2.9,2.1),(-3.4,-.2),(.9,.35),(3.6,-.5),(-.2,-2.)]
    for i,wd in enumerate(TOK):
        b,t,wi=token(wd,1.25,gl,ink); D=[13,16,20,24,29,34][i]*.72
        def f(t_,i=i,D=D):
            c=cam(t_); a=ss(2.32+.09*i,3.3+.09*i,t_); ahead=-7+(D+7)*a+16*max(0,t_-3.45)**2; sx,sy=spot[i]; q=1.+.12*ahead*.1; return T_(c.to_translation())@rot(16*ss(1,3.6,t_),"Z")@T_((sx*q*(.55+.45*a),sy*q*(.55+.45*a),-ahead))@rot(-90+7*nz(t_,i,.4),"X")@rot(9*nz(t_,i+9,.5),"Y")
        move(b,f); move(t,f)
    shootcam(cam,LENS,clip=(.02,6000)); lamp("POINT",(TX,TY,-6),(TX,TY,-9),60,"ffb98a",1.); bloom(.35,.55,1.1); reel(N)
main(scene)
