"""Look behind you. The screen is on a desk, someone is sitting at it, the room has no back wall, and every room is one pixel of the app. Metres."""
from fx import *
PITCH=3.4; W,H=2560,1440; LENS=35.; PX,PY=2131,H-1-752; TEND=14.0; DFULL=W*PITCH*LENS/36; MW=1.55; MY,MZ=2.56,1.96; T1=5.1; D1=1.9
CZ=PITCH/2; EX=(PX+.5,PY+.5)
LD=Keys([(t_,math.log(d_)) for t_,d_ in((5.1,1.9),(5.9,3.3),(7.0,7.4),(8.2,13.2),(9.0,24.),(9.8,70.),(11.0,600.),(12.4,4200.),(13.6,DFULL),(14.2,DFULL))])
def dist(t): return math.exp(LD(max(t,T1)))      # how far back the camera is
CP=Keys([(0,(0,MY-MW*LENS/36,MZ)),(.35,(0,MY-MW*LENS/36-.004,MZ)),(1.4,(0,.42,MZ+.02)),(2.6,(.0,-.55,1.93)),(3.8,(.0,-1.15,1.74)),(5.1,(0,-D1,CZ+.0)),(5.6,(0,-D1-.45,CZ))])
AP=Keys([(0,(0,MY,MZ)),(.35,(0,MY,MZ)),(1.4,(0,MY,MZ-.02)),(2.6,(0,MY,1.72)),(3.8,(0,MY,1.36)),(5.1,(0,MY,1.52)),(6.6,(0,MY,CZ))])
def cam(t):
    if t<T1: p=V(CP(t)); return look(p,V(AP(t)))
    d=dist(t); k=(max(d-D1,0)/(DFULL-D1))**1.0; k=k**1.22 if k>0 else 0; x=(W/2-EX[0])*PITCH*k; z=CZ+(H/2-EX[1])*PITCH*k; e=ss(T1,6.6,t); pit=(1-e)*(AP(T1)[2]-CZ)/(MY+D1); return look((x,-d,z),(x,-d+1,z+pit))
def turned(t,d): t0=3.05 if d<.1 else 5.55+1.12*math.log(1+d); return s5(t0,t0+(1.25 if d<.1 else .9),t)
def pixels():
    img=bpy.data.images.load(os.path.join(HERE,"tex_start.png")); p=np.empty(W*H*4,np.float32); img.pixels.foreach_get(p); p=p.reshape(H,W,4)[:,:,:3]; return img,np.where(p<=.04045,p/12.92,((p+.055)/1.055)**2.4)
def plushes(lods):
    import plush
    def swing(P,root,k):
        P=np.array(P,float); up,fw,st=(-26*(1-k)-54*k,62*(1-k)+8*k,1.12*(1-k)+1.*k)
        for e in(-1,1):
            t=np.clip((root[:,0]*e-.44)/.15,0,1); w=t*t*(3-2*t)*(root[:,2]>.30); i=w>0; q=P[i]-np.array([e*.46,0,.52]); a=np.radians(up)*w[i]; x,z=q[:,0]*e,q[:,2].copy(); x=x*(1+(st-1)*w[i]); x,z=x*np.cos(a)-z*np.sin(a),x*np.sin(a)+z*np.cos(a); b=np.radians(fw)*w[i]; y=q[:,1].copy(); x,y=x*np.cos(b)+y*np.sin(b),-x*np.sin(b)+y*np.cos(b); P[i]=np.stack([x*e,y,z],1)+np.array([e*.46,0,.52])
        return P
    plush.POSE=swing; out=[]
    for n,th,ks,l in lods: plush.KS=ks; out.append(plush.claude(SZ,n,thick=th,lod=l))
    return out
SZ=.92; SEAT=.76; FILL=float(os.environ.get('FILL','12'))
def room_mesh(screen):
    P=Pile(); wood=Mat("wood","8a5a36",.38,Coat_Weight=.2); q=wood.co(); g=wood.noise(wood.scale(q,(1.1,9,9)),2.6,7,.6,1.2); wood.set(Base_Color=wood.ramp(g,(.3,"5f3a20"),(.52,"8e5d38"),(.72,"b98556")),Normal=wood.bump(g,.004,.4))
    fl=Mat("planks","9a7350",.34,Coat_Weight=.25); q=fl.co(); s=fl.n("SeparateXYZ",Vector=q).outputs; row=fl.math("FLOOR",fl.math("DIVIDE",s[0],.21)); wn=fl.n("TexWhiteNoise",{"noise_dimensions":"1D"},W=row).outputs[0]; g=fl.noise(fl.scale(q,(9,1.,9),None),2.2,7,.6,1.); seam=fl.math("LESS_THAN",fl.math("FRACT",fl.math("DIVIDE",s[0],.21)),.03); fl.set(Base_Color=fl.mix(seam,fl.mix(fl.math("MULTIPLY",wn,.45),fl.ramp(g,(.3,"7d5a3c"),(.7,"b9906a")),"6a4a30"),"2a1a10"))
    wall=Mat("wall","d9cfc0",.85); wall.set(Normal=wall.bump(wall.noise(wall.co(),38,4),.0015,.5)); wall=wall.m; pan=Mat("panel","cfc3b2",.5).m; edge=Mat("edge","17181b",.45,Metallic=.3).m; blk=Mat("blk","141416",.35).m; met=Mat("met","a9a59d",.3,Metallic=1.).m; cream=Mat("cream","efe6d6",.45,Coat_Weight=.4).m; clay=Mat("clay","c8623f",.5,Coat_Weight=.3).m; leaf=Mat("leaf","2f5a34",.5,Subsurface_Weight=.0).m; soil=Mat("soil","2b1d14",.9).m; red=Mat("red","9c2b26",.4,Coat_Weight=.4).m; rug=Mat("rug","7a3426",.95); rug.set(Base_Color=rug.ramp(rug.n("TexWave",{"rings_direction":"SPHERICAL","wave_type":"RINGS"},Vector=rug.scale(rug.co(),(1,1,0),(0,-1.1,0)),Scale=2.2).outputs[1],(.3,"7a3426"),(.5,"d8c3a0"),(.7,"274a56")),Normal=rug.bump(rug.noise(rug.co(),180,2),.004,1.)); rug=rug.m
    hw,d,z0,z1=1.56,3.25,.14,3.26; P.box((0,d/2,.06),(2*hw,d,.10),edge); P.box((0,d/2,z0-.01),(2*hw,d,.02),fl.m); P.box((0,d/2,z1+.02),(2*hw,d,.04),wall); P.box((0,d+.02,CZ),(2*hw,.04,z1-z0),wall)
    for e in(-1,1): P.box((e*(hw+.02),d/2,CZ),(.04,d,z1-z0),wall); P.box((e*(hw-.012),d/2,z0+.09),(.024,d,.16),pan); P.box((e*1.63,.02,CZ),(.14,.10,PITCH),edge); P.box((e*(hw-.02),d/2,z1-.03),(.05,d,.06),pan)
    P.box((0,.02,.07),(PITCH,.10,.14),edge); P.box((0,.02,PITCH-.07),(PITCH,.10,.14),edge); P.box((0,d-.012,z0+.09),(2*hw,.024,.16),pan)
    for i in range(7): P.box((-1.34+i*.446,d-.008,z0+.55),(.36,.016,.62),pan,0,.006)
    P.box((0,d-.012,z0+.94),(2*hw,.03,.045),pan)
    # ceiling light: this is what gives the room its pixel color
    lp=Mat("roomlight","000000",1.); oc=lp.n("ObjectInfo").outputs["Color"]; lp.set(Emission_Color=oc,Emission_Strength=8.); P.box((0,1.35,z1-.02),(1.7,1.7,.03),lp.m); P.box((0,1.35,z1-.012),(1.82,1.82,.03),pan)
    fr=Mat("frontlight","000000",1.); fr.set(Emission_Color=fr.n("ObjectInfo").outputs["Color"],Emission_Strength=260.); P.box((0,.13,3.215),(2.3,.03,.06),fr.m); P.box((0,.10,3.225),(2.9,.02,.10),edge)
    # soft light from the open side, never seen by the camera: it keeps every face readable
    fl_=Mat("faceglow","000000",1.); fl_.set(Emission_Color=fl_.n("ObjectInfo").outputs["Color"],Emission_Strength=FILL); t_=fl_.t; ou_=next(n for n in t_.nodes if n.type=="OUTPUT_MATERIAL"); so_=ou_.inputs[0].links[0].from_socket; tr_=t_.nodes.new("ShaderNodeBsdfTransparent"); lp_=t_.nodes.new("ShaderNodeLightPath"); ge_=t_.nodes.new("ShaderNodeNewGeometry"); mx_=t_.nodes.new("ShaderNodeMath"); mx_.operation="MAXIMUM"; t_.links.new(lp_.outputs["Is Camera Ray"],mx_.inputs[0]); g2_=t_.nodes.new("ShaderNodeMath"); g2_.operation="MAXIMUM"; t_.links.new(ge_.outputs["Backfacing"],g2_.inputs[0]); t_.links.new(g2_.outputs[0],mx_.inputs[1]); ms_=t_.nodes.new("ShaderNodeMixShader"); t_.links.new(mx_.outputs[0],ms_.inputs[0]); t_.links.new(so_,ms_.inputs[1]); t_.links.new(tr_.outputs[0],ms_.inputs[2]); t_.links.new(ms_.outputs[0],ou_.inputs[0])
    k_=len(P.V); P.V+=[(-.8,.12,1.82),(-.8,.12,2.5),(.8,.12,2.5),(.8,.12,1.82)]; P.C+=[0]*4; P.F.append((k_,k_+1,k_+2,k_+3)); P.I.append(P.mi(fl_.m))
    k_=len(P.V); P.V+=[(-.8,.12,.30),(-.8,.12,.86),(.8,.12,.86),(.8,.12,.30)]; P.C+=[0]*4; P.F.append((k_,k_+1,k_+2,k_+3)); P.I.append(P.mi(fl_.m))
    P.box((0,1.36,SEAT+.10),(.80,.03,.24),blk,0,.01)
    # rug, stool, desk
    P.rod((0,1.08,z0),(0,1.08,z0+.012),.95,rug,48); P.rod((0,1.05,SEAT-.07),(0,1.05,SEAT),.36,blk,36); P.rod((0,1.05,SEAT-.10),(0,1.05,SEAT-.07),.33,wood.m,32); [P.rod((.24*a,1.05+.24*b,SEAT-.08),(.31*a,1.05+.31*b,z0),.022,wood.m,10) for a in(-1,1) for b in(-1,1)]; P.hose([(.27*math.cos(a),1.05+.27*math.sin(a),z0+.24) for a in np.linspace(0,6.283,33)],.012,met,8)
    P.box((0,2.52,1.00),(2.5,.92,.05),wood.m,0,.012)
    for e in(-1,1):
        P.box((e*1.0,2.52,.56),(.44,.82,.83),wood.m,0,.01); [P.box((e*1.0,2.10,.28+j*.27),(.40,.02,.245),wood.m,0,.006) or P.rod((e*1.0-.06,2.08,.30+j*.27),(e*1.0+.06,2.08,.30+j*.27),.010,met,8) for j in range(3)]
    # monitor, keyboard, mouse
    P.box((0,MY+.028,MZ),(MW+.05,.045,MW*9/16+.05),blk,0,.010); P.box((0,MY+.10,1.32),(.10,.03,.62),met); P.box((0,MY+.06,1.03),(.46,.26,.018),met,0,.006); P.box((0,2.24,1.032),(.66,.21,.018),cream,0,.005)
    for j in range(5):
        for i in range(15): P.box((-.295+i*.0422,2.165+j*.037,1.047),(.036,.031,.014),clay if (i==14 and j==2) else blk if (i in(0,14)) else cream,0,.004)
    P.box((.46,2.25,1.035),(.065,.105,.025),cream,0,.010)
    # mug, lamp, small tree, snow globe, papers
    for (x,y,c) in((-.62,2.3,clay),): P.rod((x,y,1.025),(x,y,1.13),.042,c,24); P.rod((x,y,1.128),(x,y,1.131),.036,soil,20); P.hose([(x-.045-.032*math.sin(a),y,1.078+.032*math.cos(a)) for a in np.linspace(0,math.pi,12)],.007,c,8)
    P.rod((-1.02,2.66,1.025),(-1.02,2.66,1.04),.09,met,24); P.hose(spline([(-1.02,2.66,1.04),(-1.06,2.66,1.35),(-.98,2.6,1.62),(-.80,2.5,1.66)],16),.010,met,8); lmp=glow("bulb","ffbf7a",26.); P.rod((-.80,2.5,1.67),(-.765,2.47,1.565),.035,clay,24); P.rod((-.766,2.471,1.568),(-.755,2.462,1.548),.05,lmp,20)
    r=np.random.default_rng(9); needle=Mat("needle","1f4a2c",.6).m; bulbs=[glow("b%d"%i,h,18.) for i,h in enumerate(("ff6a3c","ffd27a","6fc3ff","ff5a6e"))]; bx,by=1.0,2.62; P.rod((bx,by,1.025),(bx,by,1.10),.055,clay,20); P.rod((bx,by,1.08),(bx,by,1.62),.010,soil,8)
    for i in range(620): u=r.random()**.75; z=1.14+.48*u; a=r.uniform(0,6.283); rr=.19*(1-u)+.012; P.hose([(bx,by,z+.02),(bx+rr*.6*math.cos(a),by+rr*.6*math.sin(a),z+.004),(bx+rr*math.cos(a),by+rr*math.sin(a),z-.022)],.0035,needle,3)
    for i in range(44): u=i/44; a=i*2.4; rr=.185*(1-u)+.012; c=(bx+rr*math.cos(a),by+rr*math.sin(a),1.13+.48*u); P.box(c,(.013,.013,.013),bulbs[i%4])
    P.box((bx,by,1.645),(.035,.035,.035),bulbs[1]); P.box((.70,2.30,1.03),(.21,.28,.006),cream); P.box((.72,2.31,1.036),(.21,.28,.004),cream)
    # shelves with books, pictures, plant
    for z in(1.62,2.12,2.62):
        P.box((-1.37,1.75,z),(.34,1.5,.035),wood.m,0,.005); y=1.04
        while y<2.42:
            w=r.uniform(.022,.055); h=r.uniform(.22,.36)
            if r.random()<.13: y+=r.uniform(.06,.2); continue
            c=[clay,cream,red,leaf,blk,met][r.choice(6,p=[.26,.24,.16,.14,.14,.06])]; P.box((-1.40,y+w/2,z+.018+h/2),(.21,w*.93,h),c,0,.003); y+=w
    for (y,z,w,h) in((1.0,2.15,.52,.66),(1.75,2.3,.42,.42),(2.4,2.1,.40,.54)): P.box((1.545,y,z),(.03,w,h),wood.m,0,.006); P.box((1.527,y,z),(.006,w-.07,h-.07),cream); P.box((1.522,y,z-.02),(.006,w*.36,h*.24),clay); [P.box((1.522,y+k*w*.05,z-.02-h*.17),(.006,w*.045,h*.12),clay) for k in(-3,-1,1,3)]
    P.rod((1.22,.62,z0),(1.22,.62,z0+.38),.17,cream,28); P.rod((1.22,.62,z0+.36),(1.22,.62,z0+.375),.155,soil,24)
    for i in range(26):
        a=i*2.4; L=r.uniform(.45,.85); up=r.uniform(.6,1.25); k=len(P.V); mi=P.mi(leaf); w=r.uniform(.05,.08)
        for j in range(8): t=j/7; ww=w*math.sin(math.pi*min(t*.93+.05,1)); c=V((1.22,.62,z0+.4))+V((math.cos(a),math.sin(a),0))*L*.55*t*(.5+.8*t)+V((0,0,up*t*(1-.42*t))); sd=V((-math.sin(a),math.cos(a),0))*ww; c.x=min(c.x,1.5); P.V+=[tuple(c-sd+V((0,0,ww*.3))),tuple(c+sd+V((0,0,ww*.3)))]; P.C+=[0,0]
        P.F+=[(k+2*j,k+2*j+1,k+2*j+3,k+2*j+2) for j in range(7)]; P.I+=[mi]*7
    # string of lights along the back
    for i in range(34): x=-1.5+i*3/33; z=2.98-.11*abs(math.sin(i*math.pi/6.6)); P.box((x,d-.05,z),(.024,.024,.032),bulbs[i%4]); 
    P.hose([(-1.5+i*3/132,d-.045,2.995-.11*abs(math.sin(i*math.pi/26.4))) for i in range(133)],.004,blk,5)
    me=P.mesh("room"); sm=screen.m; o=obj("scr",[(-MW/2,MY,MZ-MW*9/32),(MW/2,MY,MZ-MW*9/32),(MW/2,MY,MZ+MW*9/32),(-MW/2,MY,MZ+MW*9/32)],[(0,1,2,3)],[sm]); u=o.data.uv_layers.new(name="UVMap"); u.data.foreach_set("uv",[0,0,1,0,1,1,0,1]); rm=link(bpy.data.objects.new("room",me)); me.uv_layers.new(name="UVMap"); j=join([rm,o],"room"); m=j.data; bpy.data.objects.remove(j); return m
def rooms(nx,ny,LODS,white=False):
    img,lp=pixels(); sm=Mat("screen","000000",.25); t=sm.n("TexImage",{"image":bpy.data.images.load(os.path.join(HERE,"tex_reply.png")),"interpolation":"Cubic"},Vector=sm.co("UV")).outputs[0]; sp=sm.n("SeparateColor",Color=t).outputs; mn=sm.math("MINIMUM",sm.math("MINIMUM",sp[0],sp[1]),sp[2]); up=sm.math("SUBTRACT",sm.n("Mix",{"data_type":"FLOAT"},i0=sm.math("LESS_THAN",mn,.04),i2=sm.math("ADD",mn,.04),i3=sm.math("SQRT",sm.math("DIVIDE",mn,6.25))).outputs[0],mn); t=sm.n("CombineColor",Red=sm.math("ADD",sp[0],up),Green=sm.math("ADD",sp[1],up),Blue=sm.math("ADD",sp[2],up)).outputs[0]; sm.set(Emission_Color=t,Emission_Strength=1.,Specular_IOR_Level=.0,Base_Color="000000"); me=room_mesh(sm); say("room",len(me.polygons)); say("around",lp[PY,PX-6:PX+7,0].round(2))
    pl=plushes(LODS); say("claudes"); gm=lambda c:tuple(np.maximum(c,.010))+(1,)
    for j in range(-ny,ny+1):
        for i in range(-nx,nx+1):
            d=math.hypot(i,j); M=T_((i*PITCH,0,j*PITCH)); o=putm(me,M,"room"); c=lp[PY+j,PX+i]; o.color=(1,1,1,1) if white else gm(c/.56)
            if not white:
                for fr in span(): k_=ss(6.6,9.2,fr/FPS); o.color=mixv((.62,.46,.33,1),gm(c/.56),k_); o.keyframe_insert("color",frame=fr)
                linear(o.animation_data)
            L=0 if d<.1 else 1 if max(abs(i),abs(j))<=2 else 2 if max(abs(i),abs(j))<=6 else 3; ps=pl[min(L,len(pl)-1)]; n=len(ps); rj=random.uniform(-3,3) if d>.1 else 0
            def f(t,M=M,d=d,rj=rj): k=turned(t,d) if not white else 1.; tp=(1-k)*.008*math.sin(t*11+i*3+j*5); return M@T_((0,1.05,SEAT-.02+tp))@rot(180*(1-k)*(1-.0)+rj*k,"Z")@rot(7*(1-k)-5*k*0,"X")
            for q,(m_,h_) in enumerate(ps):
                for x in(m_,h_):
                    o=putm(x,Matrix(),"claude")
                    if white: o.matrix_world=f(0); continue
                    if d>9 or L==3:
                        for fr in range(max(0,F0-1),F1+2,2 if FS==1 else 1): pass
                    move(o,f)
                    if n>1:
                        for fr in span(): k=turned(fr/FPS,d); o.hide_render=(min(n-1,int(k*(n-1)+.5))!=q); o.keyframe_insert("hide_render",frame=fr)
def scene():
    thumb=NAME=="thumb"; sc=start(1920,1080,PCT,SPP,exposure=0.,look="None",world="000000",wk=0.); sc.view_settings.view_transform="Khronos PBR Neutral"; sc.cycles.use_light_tree=False if not thumb and F1<int(5.8*24) else True; sc.cycles.max_bounces=7
    six=tuple(i/6 for i in range(7))
    if thumb:
        rooms(1,1,[(120000,2.0,(1.,),0)]*2,True); sc.render.resolution_x=sc.render.resolution_y=512; sc.render.resolution_percentage=100; ca=bpy.data.cameras.new("c"); ca.type="ORTHO"; ca.ortho_scale=PITCH; o=link(bpy.data.objects.new("c",ca)); sc.camera=o; o.matrix_world=look((0,-60,CZ),(0,0,CZ)); ca.clip_end=200; sc.render.image_settings.file_format="PNG"; sc.render.filepath=os.path.join(HERE,"thumb.png"); bpy.ops.render.render(write_still=True); return
    far=F1/FPS; nx=1 if far<5.6 else 4 if far<8.0 else 19; ny=1 if far<5.6 else 3 if far<8.0 else 11; say("grid",nx,ny); rooms(nx,ny,[(330000,1.08,six,0),(60000,2.6,(0.,.33,.67,1.),1),(12000,6.2,(1.,),1),(3500,11.,(1.,),1)])
    k=lamp("AREA",(-.75,-.9,2.3),(0,1.05,1.15),16,"fff0de",.55); vary(k.data,"energy",lambda t:55*ss(2.0,3.6,t)*(1-ss(5.8,7.2,t)))
    shootcam(cam,LENS,focus=lambda t:(MY+(-V(CP(t)).y)) *(1-ss(2.3,3.2,t))+ss(2.3,3.2,t)*((-V(CP(min(t,T1))).y if t<T1 else dist(t))+.80),stop=4.,clip=(.03,20000)); bloom(.30,.5,1.2); reel(int(TEND*24))
if __name__!="rooms_lib": main(scene)
