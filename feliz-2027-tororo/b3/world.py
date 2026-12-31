import bpy,math,sys,random,os
from mathutils import Vector
what,mode,out,smp,RX=sys.argv[1],sys.argv[2],sys.argv[3],int(sys.argv[4]),int(sys.argv[5])
bpy.ops.wm.read_factory_settings(use_empty=True); sc=bpy.context.scene; random.seed(7)
def mat(n,c,r=.55,m=0,e=0,ec=None):
    k=bpy.data.materials.get(n)
    if k: return k
    k=bpy.data.materials.new(n); k.use_nodes=True; p=k.node_tree.nodes['Principled BSDF']; p.inputs['Base Color'].default_value=(*c,1); p.inputs['Roughness'].default_value=r; p.inputs['Metallic'].default_value=m
    if e: p.inputs['Emission Color'].default_value=(*(ec or c),1); p.inputs['Emission Strength'].default_value=e
    return k
def fin(o,m,bev=.03,sm=True):
    o.data.materials.append(m)
    if bev: b=o.modifiers.new('b','BEVEL'); b.width=bev; b.segments=3; b.limit_method='ANGLE'
    if sm:
        for p in o.data.polygons: p.use_smooth=True
        if bev: o.modifiers.new('w','WEIGHTED_NORMAL')
    return o
def box(x,y,z,sx,sy,sz,m,bev=.03,rot=(0,0,0)):
    bpy.ops.mesh.primitive_cube_add(size=1,location=(x,y,z),rotation=rot); o=bpy.context.object; o.scale=(sx,sy,sz); bpy.ops.object.transform_apply(location=False,rotation=False,scale=True); return fin(o,m,bev)
def cyl(x,y,z,r,h,m,rot=(0,0,0),v=20): bpy.ops.mesh.primitive_cylinder_add(radius=r,depth=h,location=(x,y,z),rotation=rot,vertices=v); return fin(bpy.context.object,m,0)
def sph(x,y,z,r,m,s=(1,1,1)): bpy.ops.mesh.primitive_uv_sphere_add(radius=r,location=(x,y,z),segments=20,ring_count=12); o=bpy.context.object; o.scale=s; return fin(o,m,0)
def mesh(vs,fs,m,bev=.0,sm=False):
    me=bpy.data.meshes.new('m'); me.from_pydata(vs,[],fs); me.update(calc_edges=True); o=bpy.data.objects.new('m',me); sc.collection.objects.link(o); return fin(o,m,bev,sm)
N=mode in('off','on'); ON=mode!='off'
WH=mat('white',(.86,.87,.90)); BL=mat('blue',(.045,.055,.80)); GR=mat('green',(.02,.72,.24)); NV=mat('navy',(.012,.016,.09)); WD=mat('wood',(.20,.085,.035),.7); RF=mat('roof',(.42,.10,.05),.7); YL=mat('gold',(1,.55,.08),.4)
GL=mat('glow',(1,.62,.22),.4,0,(2.6 if N else 1.6) if ON else 0,(1,.50,.13)); 
if not ON: GL.node_tree.nodes['Principled BSDF'].inputs['Base Color'].default_value=(.03,.04,.12,1)
BU=mat('bulb',(1,.7,.3),.4,0,(9 if N else 5) if ON else 0,(1,.56,.16))
if what=='boat':
    L=11.; S=26; vs=[]; fs=[]; K=9                                             # casco por seções
    def sec(u):
        b=1.30*min(1,(1-u)*3.4)**.55*min(1,(u+.12)*4)**.5; zt=1.0+.95*max(0,u-.62)**2*6+.12*max(0,.12-u)*4; zb=-.35+.5*max(0,u-.80)**2*18; return b,zt,zb
    for i in range(S+1):
        u=i/S; b,zt,zb=sec(u); x=-L/2+L*u+(.0)
        for k in range(K):
            a=k/(K-1)*2-1; vs.append((x+(.55*max(0,u-.8)*5*(1-abs(a))*0),b*math.copysign(abs(math.sin(a*math.pi/2))**.7,a),zb+(zt-zb)*abs(a)**2.2))
    for i in range(S):
        for k in range(K-1): q=i*K+k; fs.append((q,q+K,q+K+1,q+1))
        fs.append((i*K,i*K+K-1,(i+1)*K+K-1,(i+1)*K))
    fs+= [tuple(range(K))]; mesh(vs,fs,BL,0,True)
    for i in range(S):                                                         # faixa branca + friso verde
        u,v=i/S,(i+1)/S; b0,z0,_=sec(u); b1,z1,_=sec(v); x0,x1=-L/2+L*u,-L/2+L*v
        for (d,h,m) in ((.03,.30,WH),(.05,.07,GR)):
            y0,y1=-(b0+d),-(b1+d); o=0 if m is WH else -.30; mesh([(x0,y0,z0+o),(x1,y1,z1+o),(x1,y1,z1+o-h),(x0,y0,z0+o-h),(x0,-y0,z0+o),(x1,-y1,z1+o),(x1,-y1,z1+o-h),(x0,-y0,z0+o-h),(x0,0,z0+o),(x1,0,z1+o)],[(0,3,2,1),(4,5,6,7),(0,1,9,8),(8,9,5,4)],m)
    V=[];F=[]
    for i in range(S+1): b,zt,_=sec(i/S); V+=[(-L/2+L*i/S,-b*.985,min(zt-.12,1.0)),(-L/2+L*i/S,b*.985,min(zt-.12,1.0))]
    for i in range(S): F.append((2*i,2*i+2,2*i+3,2*i+1))
    mesh(V,F,WD)
    def deck(z,x0,x1,h,b=1.28):
        n=int((x1-x0)/.95); box((x0+x1)/2,0,z+h+.05,x1-x0+.5,b*2+.35,.14,WH,.05); box((x0+x1)/2,-(b+.17),z+h+.05,x1-x0+.5,.03,.10,GR,.01)
        for i in range(n+1):
            x=x0+(x1-x0)*i/n
            for y in(-b,b): box(x,y,z+h/2,.09,.09,h,WH,.02)
        for zz in(.20,.40,.60): box((x0+x1)/2,-b,z+zz,x1-x0,.045,.045,BL if zz==.6 else WH,.01)
        box((x0+x1)/2,.55,z+h/2,x1-x0-.6,.10,h,mat('cabin',(.62,.66,.86)),.02)
        for i in range(n): cx=x0+(x1-x0)*(i+.5)/n; box(cx,.44,z+h*.62,.50,.06,.42,GL,.03)
        cs=[(.95,.10,.12),(1,.55,.03),(.03,.65,.25),(.10,.14,.95),(.95,.20,.55)]
        for i in range(n):                                                    # redes
            cx=x0+(x1-x0)*(i+.5)/n; pts=12; V=[];F=[]
            for a in range(pts+1):
                s=a/pts*2-1
                for y in(-.95,-.55): V.append((cx+s*.40,y,z+h*.86-.62*(1-s*s)-(.05 if y>-.9 else 0)))
            for a in range(pts): F.append((2*a,2*a+1,2*a+3,2*a+2))
            o=mesh(V,F,mat(f'rede{i%5}',cs[(i+int(z*3))%5],.8),0,True); o.modifiers.new('s','SOLIDIFY').thickness=.05
        for i in range(n*3+1): x=x0-.2+(x1-x0+.4)*i/(n*3); sph(x,-(b+.24),z+h-.06-.07*abs(math.sin(i*math.pi/3)),.050,BU)
        if ON:
            for i in range(0,n): l=bpy.data.lights.new('l','POINT'); l.energy=26 if N else 8; l.color=(1,.66,.34); l.shadow_soft_size=.25; o=bpy.data.objects.new('l',l); o.location=(x0+(x1-x0)*(i+.5)/n,-.5,z+h-.18); sc.collection.objects.link(o)
    deck(1.02,-4.7,3.0,1.25); deck(2.42,-4.4,2.3,1.15,1.2)
    box(2.35,0,4.25,1.5,1.7,.95,WH,.10); box(2.35,-.87,4.35,1.05,.05,.42,GL,.03); box(3.11,0,4.35,.05,1.2,.42,GL,.03); box(2.35,0,4.80,1.85,2.0,.12,BL,.05)
    cyl(1.0,0,4.55,.045,1.9,WH); box(.62,0,5.25,.72,.03,.40,GR,.01); box(.62,-.02,5.25,.30,.03,.20,YL,.01); cyl(-3.4,0,4.2,.22,1.1,NV); cyl(-3.4,0,4.62,.235,.18,GR)
    # cordão de luzes da proa ao mastro
    P=[(5.35,0,2.15),(1.0,0,5.5),(-4.7,0,4.0)]
    for A,B in zip(P,P[1:]):
        A,B=Vector(A),Vector(B); n=int((B-A).length/.34)
        for i in range(n+1): s=i/n; q=A.lerp(B,s); sph(q.x,q.y,q.z-.45*math.sin(math.pi*s),.050,BU)
    cam=(0,3.0); OW=12.2; RY=int(RX*.62)
else:
    cols=[(.92,.55,.10),(.05,.50,.62),(.90,.26,.30),(.86,.87,.90),(.10,.16,.80),(.10,.62,.34)]; X=-13.0
    HX=[]
    for i,(w,h) in enumerate([(3.4,2.0),(3.0,2.3),(3.8,1.9),(2.9,2.2),(3.5,2.05),(3.2,2.3)]):
        x=X+w/2; y=random.uniform(-.3,.3); z=1.05+random.uniform(-.1,.25); m=mat(f'casa{i}',cols[i],.75); HX.append((x-w/2,x+w/2)); d=2.4
        box(x,y,z+h/2,w,d,h,m,.05); 
        for q in range(1,int(h/.24)): box(x,y-d/2-.006,z+q*.24,w-.05,.012,.016,mat(f'sombra{i}',tuple(c*.45 for c in cols[i]),.9),0)
        rh=1.15; V=[(x-w/2-.35,y-d/2-.75,z+h-.12),(x+w/2+.35,y-d/2-.75,z+h-.12),(x+w/2+.35,y,z+h+rh),(x-w/2-.35,y,z+h+rh),(x-w/2-.35,y+d/2+.4,z+h-.05),(x+w/2+.35,y+d/2+.4,z+h-.05)]
        o=mesh(V,[(0,1,2,3),(3,2,5,4)],mat('telha',(.40,.115,.06),.8) if i%2==0 else mat('zinco',(.36,.42,.55),.45,.3)); o.modifiers.new('s','SOLIDIFY').thickness=.12
        for k in range(int(w/.24)+3): xx=x-w/2-.3+k*.24; V=Vector((xx,y-d/2-.75,z+h-.05)); T=Vector((xx,y,z+h+rh+.07)); c=(V+T)/2; o=cyl(c.x,c.y,c.z,.045,(T-V).length,o.data.materials[0] if False else (mat('telha',(.4,.1,.06)) if i%2==0 else mat('zinco',(.36,.42,.55))),(math.atan2((T-V).y,(T-V).z)*-1,0,0),8)
        yf=y-d/2; dx=x+(-.25 if i%2 else .25)*w; box(dx,yf-.03,z+.80,.72,.08,1.55,WD if i!=3 else mat('porta',(.05,.10,.60)),.03); sph(dx+.24,yf-.09,z+.78,.04,YL)
        for wx in ([x+.22*w,x-.02*w] if i%2 else [x-.27*w,x-.03*w+.0]):
            if abs(wx-dx)<.62: continue
            box(wx,yf-.02,z+1.18,.74,.06,.80,WH,.02); box(wx,yf-.055,z+1.18,.60,.05,.66,GL,.01); box(wx,yf-.09,z+1.18,.045,.03,.68,WH,0); box(wx,yf-.09,z+1.18,.60,.03,.045,WH,0)
            if ON: l=bpy.data.lights.new('l','AREA'); l.energy=26 if N else 6; l.color=(1,.62,.28); l.size=.8; o=bpy.data.objects.new('l',l); o.location=(wx,yf-.25,z+1.1); o.rotation_euler=(math.pi/2,0,0); sc.collection.objects.link(o)
        box(x,y-d/2-.45,z-.07,w+.3,1.1,.12,WD,.03)
        for px in(x-w/2-.05,x+w/2+.05): box(px,yf-.90,z+h/2-.05,.10,.10,h,WD,.02); box(px,yf-.9,z/2-.3,.13,.13,z+.6,WD,.02)
        for k in range(4): box(x-w/2+.3+k*(w-.6)/3,y,z/2-.3,.13,.13,z+.6,WD,.02)
        if ON: sph(x,yf-.72,z+h-.36,.085,BU); l=bpy.data.lights.new('l','POINT'); l.energy=30 if N else 8; l.color=(1,.66,.34); l.shadow_soft_size=.1; o=bpy.data.objects.new('l',l); o.location=(x,yf-.80,z+h-.5); sc.collection.objects.link(o)
        for zz in(.35,.62): 
            if abs(dx-x)>.1: s=-1 if dx>x else 1; box(x+s*w*.27,yf-.92,z+zz,w*.46,.05,.05,WH,.01)
        X+=w+1.05
    tr=mat('tronco',(.13,.07,.05),.9); fo=[mat('f1',(.015,.13,.075),.9),mat('f2',(.02,.18,.08),.9),mat('f3',(.012,.10,.085),.9)]
    for k in range(46):                                                        # mata atrás
        x=-15+30*k/45+random.uniform(-.3,.3); r=random.uniform(.9,1.7); sph(x,4+random.uniform(0,2.5),1.1+random.uniform(.3,2.3),r,fo[k%3],(1,1,random.uniform(.8,1.1)))
    for (x,h) in [(-14.0,6.2),(-9.55,7.0),(-1.6,6.4),(2.9,7.3),(7.2,6.3),(12.0,6.8),(-5.2,5.9)]:       # açaizeiros
        cyl(x,2.2,h/2,.09,h,tr)
        for a in range(9):
            an=a/9*2*math.pi+x; V=[];F=[]; Q=8
            for s in range(Q+1):
                u=s/Q; r=1.9*u; zz=h+.55*math.sin(u*2.2)-1.15*u*u; ww=.30*math.sin(math.pi*min(1,u*.92+.06)); nx,ny=-math.sin(an),math.cos(an); V+=[(x+math.cos(an)*r+nx*ww,2.2+math.sin(an)*r+ny*ww,zz-.12*abs(ww)*3),(x+math.cos(an)*r,2.2+math.sin(an)*r,zz),(x+math.cos(an)*r-nx*ww,2.2+math.sin(an)*r-ny*ww,zz-.12*abs(ww)*3)]
            for s in range(Q): q=s*3; F+=[(q,q+1,q+4,q+3),(q+1,q+2,q+5,q+4)]
            mesh(V,F,fo[1],0,True)
    box(0,1.5,-.2,34,3.5,.5,mat('barranco',(.10,.05,.035),.95),.2); print('CASAS',[(round(a,2),round(b,2)) for a,b in HX])
    cam=(0,4.05); OW=27.0; RY=int(RX*.345)
wd=bpy.data.worlds.new('w'); sc.world=wd; wd.use_nodes=True; bg=wd.node_tree.nodes['Background']; bg.inputs[0].default_value=(.10,.13,.62,1) if N else (.62,.55,.80,1); bg.inputs[1].default_value=.55 if N else .75
def sun(rot,e,c,a=.15): l=bpy.data.lights.new('s','SUN'); l.energy=e; l.color=c; l.angle=a; o=bpy.data.objects.new('s',l); o.rotation_euler=rot; sc.collection.objects.link(o)
if N: sun((math.radians(50),0,math.radians(-38)),1.5,(.55,.65,1)); sun((math.radians(60),0,math.radians(120)),1.2,(.4,.5,1))
else: sun((math.radians(62),0,math.radians(48)),3.6,(1,.72,.46)); sun((math.radians(45),0,math.radians(-50)),1.1,(.65,.7,1))
c=bpy.data.cameras.new('c'); c.type='ORTHO'; c.ortho_scale=OW; o=bpy.data.objects.new('c',c); tilt=math.radians(5); o.location=(cam[0],-40*math.cos(tilt),cam[1]+40*math.sin(tilt)); o.rotation_euler=(math.pi/2-tilt,0,math.radians(0)); sc.collection.objects.link(o); sc.camera=o
if what=='boat': o.location=(40*math.sin(math.radians(20)),-40*math.cos(math.radians(20)),cam[1]+40*math.tan(tilt)); o.rotation_euler=(math.pi/2-tilt,0,math.radians(20))
c.clip_end=200
sc.render.engine='CYCLES'; y=sc.cycles; y.samples=smp; y.use_denoising=True; y.max_bounces=5; sc.render.film_transparent=True; sc.render.resolution_x=RX; sc.render.resolution_y=RY; sc.render.image_settings.file_format='PNG'; sc.render.image_settings.color_mode='RGBA'; sc.view_settings.view_transform='AgX'; sc.view_settings.look='AgX - Punchy'; sc.view_settings.exposure=.7 if N else .4
sc.render.filepath=out; bpy.ops.render.render(write_still=True)
