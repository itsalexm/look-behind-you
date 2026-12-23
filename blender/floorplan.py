"""One chip layout, used both as the picture on the die and as the city. Units 0..1000. Blocks: (x0,y0,x1,y1,kind,height)."""
import numpy as np
def plan():
    r=np.random.default_rng(11); B=[]
    def split(x0,y0,x1,y1,d):
        w,h=x1-x0,y1-y0
        if d==0 or min(w,h)<34 or (d<3 and r.random()<.16):
            k=r.choice(["sram","logic","core","io"],p=[.36,.30,.24,.10]); B.append((x0+2.2,y0+2.2,x1-2.2,y1-2.2,k,float({"sram":15,"logic":26,"core":40,"io":10}[k]*r.uniform(.6,1.5)))); return
        g=[0,0,2,3,5,7,9][d] if d<7 else 9; u=r.uniform(.36,.64)
        if w>h: m=x0+w*u; split(x0,y0,m-g/2,y1,d-1); split(m+g/2,y0,x1,y1,d-1)
        else: m=y0+h*u; split(x0,y0,x1,m-g/2,d-1); split(x0,m+g/2,x1,y1,d-1)
    for a,b in((20,488),(512,980)):                      # the avenue runs up the middle, x 488 to 512
        for i in range(4): split(a,20+i*242,b,20+i*242+228,6)
    return B
