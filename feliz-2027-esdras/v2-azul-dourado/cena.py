import bpy, math, random, sys
from mathutils import Vector, Matrix
a=sys.argv[sys.argv.index('--')+1:] if '--' in sys.argv else sys.argv[1:]
FMT,PASS,W,SPP,OUT=a[0],a[1],int(a[2]),int(a[3]),a[4]
H={'feed':13.5,'story':19.2}[FMT]
# 1 unidade = 100 px do layout, no plano da pessoa (y=0). origem = centro do quadro
P={'feed':dict(num_z=5.80,esc=1.0,med=[(-3.90,-.98,1.42),(3.92,-.98,1.42)],sun=(.0,-.6)),'story':dict(num_z=7.45,esc=1.18,med=[(-3.93,-.02,1.48),(3.95,-.02,1.48)],sun=(0,-.4))}[FMT]
CZ=-4.2; proj=lambda z,f: CZ+(z-CZ)*f     # altura no quadro -> altura no mundo
bpy.ops.wm.read_factory_settings(use_empty=True)
S=bpy.context.scene; C=S.collection
def link(o): C.objects.link(o); return o
def mat(name,base,metal,rough,**k):
    m=bpy.data.materials.new(name); m.use_nodes=True; b=next(n for n in m.node_tree.nodes if n.type=='BSDF_PRINCIPLED')
    b.inputs['Base Color'].default_value=(*base,1); b.inputs['Metallic'].default_value=metal; b.inputs['Roughness'].default_value=rough
    for kk,v in k.items(): b.inputs[kk.replace('_',' ')].default_value=v
    return m
ouro=mat('ouro',(1.0,.53,.10),1,.14)
ouro_f=mat('ouro_fosco',(1.0,.52,.095),1,.25)
azul=mat('azul',(.006,.045,.40),.35,.42,Coat_Weight=.35,Coat_Roughness=.2)
# textura fina escovada na placa interna
nt=ouro_f.node_tree; b=next(n for n in nt.nodes if n.type=='BSDF_PRINCIPLED')
tc=nt.nodes.new('ShaderNodeTexCoord'); mp=nt.nodes.new('ShaderNodeMapping'); mp.inputs['Scale'].default_value=(1.2,1.2,90)
nz=nt.nodes.new('ShaderNodeTexNoise'); nz.inputs['Scale'].default_value=3; nz.inputs['Detail'].default_value=4
bp=nt.nodes.new('ShaderNodeBump'); bp.inputs['Strength'].default_value=.10; bp.inputs['Distance'].default_value=.02
nt.links.new(tc.outputs['Object'],mp.inputs[0]); nt.links.new(mp.outputs[0],nz.inputs['Vector']); nt.links.new(nz.outputs[0],bp.inputs['Height']); nt.links.new(bp.outputs[0],b.inputs['Normal'])

def area(loc,to,sx,sy,power,col,cam=False):
    l=bpy.data.lights.new('a','AREA'); l.shape='RECTANGLE'; l.size=sx; l.size_y=sy; l.energy=power; l.color=col
    o=link(bpy.data.objects.new('a',l)); o.location=loc; o.rotation_euler=(Vector(to)-Vector(loc)).to_track_quat('-Z','Y').to_euler(); o.visible_camera=cam; return o

# ---------- algarismos ----------
def numeros():
    f=bpy.data.fonts.load(bpy.path.abspath('//anton.ttf') if bpy.data.filepath else __import__('os').path.abspath('anton.ttf'))
    def txt(ch,off,ext,bev,m,y):
        c=bpy.data.curves.new('t','FONT'); c.body=ch; c.font=f; c.size=1; c.align_x='CENTER'
        c.offset=off; c.extrude=ext; c.bevel_depth=bev; c.bevel_resolution=5; c.resolution_u=24; c.fill_mode='BOTH'
        o=link(bpy.data.objects.new('t',c)); o.data.materials.append(m); return o
    k=8.7                               # altura da caixa do texto
    xs=[-3.80,-1.24,1.28,3.72]; 
    for i,ch in enumerate('2027'):
        t=(xs[i])/3.72; piv=bpy.data.objects.new('p',None); link(piv)
        piv.location=(xs[i]*1.07,3.4-1.6*t*t,P['num_z']); piv.rotation_euler=(0,0,-t*.24)
        for off,ext,bev,m,dy in ((-.004,.085,.014,ouro,0),(-.034,.02,.010,ouro_f,-.098)):
            o=txt(ch,off,ext,bev,m,0); o.parent=piv; o.rotation_euler=(math.pi/2,0,0); o.scale=(k*.98,k*1.08*P['esc'],k); o.location=(0,dy*k,-.43*k*1.08-(P['esc']-1)*k*.62)

# ---------- leque de laminas ----------
def leque():
    n=40; cx,cz=P['sun']
    import bmesh
    for i in range(n):
        ang=2*math.pi*(i+.5)/n
        r0,r1=1.2,19; w0,w1=.10,2*r1*math.tan(math.pi/n)*.93; th=.16
        me=bpy.data.meshes.new('l'); bm=bmesh.new()
        v=[bm.verts.new(p) for p in ((r0,-th,-w0),(r1,-th,-w1/2),(r1,-th,w1/2),(r0,-th,w0),(r0,th,-w0),(r1,th,-w1/2),(r1,th,w1/2),(r0,th,w0))]
        for q in ((0,1,2,3),(7,6,5,4),(0,4,5,1),(1,5,6,2),(2,6,7,3),(3,7,4,0)): bm.faces.new([v[j] for j in q])
        bm.normal_update(); bm.to_mesh(me); bm.free()
        o=link(bpy.data.objects.new('l',me)); me.materials.append(azul)
        bv=o.modifiers.new('b','BEVEL'); bv.width=.04; bv.segments=3
        R=Matrix.Rotation(-ang,4,'Y')@Matrix.Rotation(math.radians(24),4,'X')
        o.matrix_world=Matrix.Translation((cx,8.5,cz))@R
        # filete de ouro na aresta que avanca
        c=bpy.data.curves.new('f','CURVE'); c.dimensions='3D'; c.bevel_depth=.045; sp=c.splines.new('POLY'); sp.points.add(1)
        sp.points[0].co=(r0,-th-.01,w0,1); sp.points[1].co=(r1,-th-.01,w1/2,1)
        sp.points[0].radius=.5; sp.points[1].radius=2.0
        e=link(bpy.data.objects.new('f',c)); c.materials.append(ouro); e.matrix_world=o.matrix_world
    l=bpy.data.lights.new('sol','POINT'); l.energy=9000; l.color=(1,.60,.22); l.shadow_soft_size=1.4
    o=link(bpy.data.objects.new('sol',l)); o.location=(cx,6.4,cz+.6); o.visible_camera=False

# ---------- faixa de cetim ----------
def faixa(frente):
    HB=-H/2
    if FMT=='feed': pts=[(-9,1.5,-1.0),(-6.4,2.6,-.5),(-4.0,3.4,-1.3),(0,3.2,-3.0),(3.8,2.6,-2.4),(5.9,.2,-1.8),(4.9,-2.0,-2.6),(1.8,-2.6,-3.60),(-1.8,-2.6,-3.84),(-5.0,-2.2,-3.1),(-8.5,-1.6,-3.0)]
    else: pts=[(-9,1.5,-.5),(-6.4,2.6,.1),(-4.0,3.4,-.8),(0,3.2,-2.8),(3.8,2.6,-2.1),(5.9,.2,-1.55),(4.9,-2.0,-2.35),(1.8,-2.6,-3.45),(-1.8,-2.6,-3.70),(-5.0,-2.2,-2.85),(-8.5,-1.6,-2.7)]
    pts=[Vector(p) for p in pts]; N=46; path=[]
    for i in range(len(pts)-1):
        p0=pts[max(i-1,0)];p1=pts[i];p2=pts[i+1];p3=pts[min(i+2,len(pts)-1)]
        for j in range(N):
            t=j/N; path.append(.5*((2*p1)+(p2-p0)*t+(2*p0-5*p1+4*p2-p3)*t*t+(3*p1-p0-3*p2+p3)*t**3))
    M=72; wd=.56; verts=[];faces=[];mi=[]
    for i,p in enumerate(path):
        T=(path[min(i+1,len(path)-1)]-path[max(i-1,0)]).normalized()
        s=i/len(path); roll=.42*math.sin(s*9.5+.6)+.10*math.sin(s*31)
        up=Vector((0,-.35,1)); side=(up-T*up.dot(T)).normalized(); nor=T.cross(side)
        side=(side*math.cos(roll)+nor*math.sin(roll)).normalized(); nor=T.cross(side)
        for j in range(M+1):
            u=j/M*2-1
            env=(1-u*u)**.5 if abs(u)<1 else 0; fold=env*(.085*math.sin(u*4.2+s*17)+.060*math.sin(u*8.5-s*23+1.1)+.032*math.sin(u*15+s*37)+.014*math.sin(u*27-s*52))
            verts.append(p+side*(u*wd)+nor*fold)
    K=M+1
    for i in range(len(path)-1):
        y=(path[i].y+path[i+1].y)/2
        if (y<0)!=frente: continue
        for j in range(M):
            faces.append((i*K+j,i*K+j+1,(i+1)*K+j+1,(i+1)*K+j)); mi.append(1 if (1<=j<=4 or M-5<=j<=M-2) else 0)
    me=bpy.data.meshes.new('fx'); me.from_pydata(verts,[],faces)
    cet=mat('cetim',(.008,.065,.50),.25,.43,Sheen_Weight=.5,Anisotropic=.6)
    me.materials.append(cet); me.materials.append(ouro)
    for p,m in zip(me.polygons,mi): p.material_index=m; p.use_smooth=True
    o=link(bpy.data.objects.new('fx',me)); sd=o.modifiers.new('s','SOLIDIFY'); sd.thickness=.03
    return o

# ---------- folhas de ouro ----------
def confete(n,ys,seed,tam,zs,evita=None):
    random.seed(seed); import bmesh
    shapes=[]
    for k in range(5):
        me=bpy.data.meshes.new('c'); vs=[];fs=[]; L=random.uniform(.5,1.5);tw=random.uniform(-1.4,1.4);cu=random.uniform(.3,1.4); q=10
        for i in range(q+1):
            t=i/q-.5; aa=t*tw
            for s in(-.5,.5): vs.append((t*L,s*.38*math.cos(aa)-0,cu*t*t+s*.38*math.sin(aa)))
        for i in range(q): fs.append((2*i,2*i+1,2*i+3,2*i+2))
        me.from_pydata(vs,[],fs); [setattr(p,'use_smooth',True) for p in me.polygons]; me.materials.append(ouro); shapes.append(me)
    c=0
    while c<n:
        y=random.uniform(*ys); f=(30+y)/30; x=random.uniform(-5.9,5.9)*f; z=random.uniform(*zs)
        if evita and evita(x/f,z): continue
        o=link(bpy.data.objects.new('c',random.choice(shapes))); o.location=(x,y,proj(z,f)); o.rotation_euler=[random.uniform(0,6.28) for _ in range(3)]
        s=tam*random.choice((.45,.6,.8,1,1.3)); o.scale=(s,s,s); c+=1

def estrelas(lista):
    import bmesh
    for x,y,z,t,rz in lista:
        me=bpy.data.meshes.new('e'); bm=bmesh.new(); f=bm.verts.new((0,-.34,0)); b=bm.verts.new((0,.34,0)); rs=[]
        for i in range(10):
            q=math.pi/2+i*math.pi/5; R=1 if i%2==0 else .42; rs.append(bm.verts.new((R*math.cos(q),0,R*math.sin(q))))
        for i in range(10): bm.faces.new((f,rs[i],rs[(i+1)%10])); bm.faces.new((b,rs[(i+1)%10],rs[i]))
        bm.normal_update(); bm.to_mesh(me); bm.free(); me.materials.append(ouro)
        o=link(bpy.data.objects.new('e',me)); k=(30+y)/30; o.location=(x*k,y,proj(z,k)); o.scale=(t,)*3; o.rotation_euler=(random.uniform(-.35,.35),rz,random.uniform(-.5,.5))
        v=o.modifiers.new('b','BEVEL'); v.width=.02; v.segments=2

def medalhoes():
    esm=mat('esmalte',(.004,.035,.34),.2,.18,Coat_Weight=1.0,Coat_Roughness=.05)
    for x,z,R in P['med']:
        y=.6; k=(30+y)/30
        def torno(perfil,m,seg=160):
            vs=[];fs=[];n=len(perfil)
            for i in range(seg):
                q=2*math.pi*i/seg
                for rr,yy in perfil: vs.append((rr*math.cos(q),yy,rr*math.sin(q)))
            for i in range(seg):
                for j in range(n): a_=i*n+j; b_=i*n+(j+1)%n; c_=((i+1)%seg)*n+(j+1)%n; d_=((i+1)%seg)*n+j; fs.append((a_,b_,c_,d_))
            me=bpy.data.meshes.new('m'); me.from_pydata(vs,[],fs); me.materials.append(m); import bmesh; bm=bmesh.new(); bm.from_mesh(me); bmesh.ops.recalc_face_normals(bm,faces=bm.faces); bm.to_mesh(me); bm.free()
            [setattr(p,'use_smooth',True) for p in me.polygons]; o=link(bpy.data.objects.new('m',me)); o.location=(x*k,y,proj(z,k)); o.scale=(k,)*3
            v=o.modifiers.new('b','BEVEL'); v.width=.014; v.segments=3; v.limit_method='ANGLE'; v.angle_limit=math.radians(25); v.harden_normals=True
        t=R*.150
        torno([(R,.10),(R,-.10),(R-t*.16,-.20),(R-t*.50,-.20),(R-t*.64,-.08),(R-t*.64,.10)],ouro)          # aro externo
        torno([(R-t*.60,.10),(R-t*.60,-.07),(R-t*1.12,-.07),(R-t*1.12,.10)],esm)            # esmalte azul
        torno([(R-t*1.06,.10),(R-t*1.06,-.13),(R-t*1.18,-.18),(R-t*1.34,-.18),(R-t*1.50,-.04),(R-t*1.50,.10)],ouro)
        for q in range(36):                                                                  # perolado de ouro no esmalte
            bpy.ops.mesh.primitive_uv_sphere_add(segments=14,ring_count=8,radius=t*.12)
            o=bpy.context.object; a_=2*math.pi*q/36; rr=(R-t*.85)*k; o.location=(x*k+rr*math.cos(a_),y-.06,proj(z,k)+rr*math.sin(a_)); o.data.materials.append(ouro); [setattr(p,'use_smooth',True) for p in o.data.polygons]
        estrelas([(x,y-.35,z+R*.93,R*.21,.0)])

# ---------- luz e mundo ----------
w=bpy.data.worlds.new('w'); S.world=w; w.use_nodes=True; nt=w.node_tree
bg=next(n for n in nt.nodes if n.type=='BACKGROUND')
tc=nt.nodes.new('ShaderNodeTexCoord'); sx=nt.nodes.new('ShaderNodeSeparateXYZ'); cr=nt.nodes.new('ShaderNodeValToRGB'); mr=nt.nodes.new('ShaderNodeMapRange')
mr.inputs[1].default_value=-1; mr.inputs[2].default_value=1
nt.links.new(tc.outputs['Generated'],sx.inputs[0]); nt.links.new(sx.outputs[2],mr.inputs[0]); nt.links.new(mr.outputs[0],cr.inputs[0]); nt.links.new(cr.outputs[0],bg.inputs[0])
e=cr.color_ramp.elements; e[0].position=.0; e[0].color=(.004,.012,.06,1); e[1].position=1; e[1].color=(.25,.33,.6,1)
for p,c in ((.40,(.02,.04,.16,1)),(.495,(.10,.09,.12,1)),(.53,(.75,.56,.34,1)),(.60,(.16,.17,.28,1))):
    x=e.new(p); x.color=c
bg.inputs[1].default_value=.55
area((0,-14,13),(0,3,2),16,5,2600,(1,.90,.74))
area((-13,-7,4),(0,3,2),2.2,14,1700,(1,.86,.66))
area((13,-7,5),(0,3,2),2.2,14,1700,(1,.93,.84))
area((0,-10,-13),(0,3,0),14,4,520,(.25,.45,1))

# pessoa como anteparo: projeta sombra nos algarismos, sem aparecer
def anteparo():
    im=bpy.data.images.load(__import__('os').path.abspath(f'pessoa_{FMT}.png'))
    me=bpy.data.meshes.new('q'); hh=H/2; me.from_pydata([(-5.4,0,-hh),(5.4,0,-hh),(5.4,0,hh),(-5.4,0,hh)],[],[(0,1,2,3)])
    uv=me.uv_layers.new(); 
    for l,c in zip(uv.data,((0,0),(1,0),(1,1),(0,1))): l.uv=c
    m=bpy.data.materials.new('q'); m.use_nodes=True; n=m.node_tree; n.nodes.clear()
    o=n.nodes.new('ShaderNodeOutputMaterial'); mx=n.nodes.new('ShaderNodeMixShader'); t=n.nodes.new('ShaderNodeBsdfTransparent'); d=n.nodes.new('ShaderNodeBsdfDiffuse'); d.inputs[0].default_value=(.02,.02,.03,1); tx=n.nodes.new('ShaderNodeTexImage'); tx.image=im
    n.links.new(tx.outputs['Alpha'],mx.inputs[0]); n.links.new(t.outputs[0],mx.inputs[1]); n.links.new(d.outputs[0],mx.inputs[2]); n.links.new(mx.outputs[0],o.inputs[0])
    me.materials.append(m); ob=link(bpy.data.objects.new('q',me)); ob.visible_camera=False; ob.visible_glossy=False

hz=H/2
if PASS=='fundo':
    leque(); numeros(); faixa(False); confete(95,(4.6,7.6),7,.34,(-hz*.5,hz))
    nz=P['num_z']; d=.78 if FMT=='story' else 0
    estrelas([(-4.75,.4,nz-4.85-d,.20,.3),(4.95,.4,nz-4.75,.22,-.25),(-2.75,.6,nz-5.2-d,.15,-.3),(2.95,.6,nz-5.05-d,.15,.4),(-.15,2.2,nz+.55,.20,.2)])
    import os
    if os.path.exists(f'pessoa_{FMT}.png'): anteparo()
elif PASS=='aro':
    area((0,-16,3),(0,0,0),9,9,900,(1,.88,.66)); medalhoes(); S.render.film_transparent=True
else:
    faixa(True)
    medz=lambda x,z: any((x-a)**2+(z-b)**2<(c+.25)**2 for a,b,c in P['med'])
    livre=lambda x,z: medz(x,z) or abs(x)<2.9 and z<P['num_z']-1.5 or z<-hz*{'feed':.36,'story':.20}[FMT] or (abs(x)<5.1 and P['num_z']-{'feed':4.4,'story':5.7}[FMT]<z<P['num_z']+.9)
    confete(26,(-6,-1.5),11,.26,(-hz*.5,hz),livre); confete({'feed':4,'story':9}[FMT],(-15,-9),23,.34,(-hz*.42,hz),lambda x,z: medz(x,z) or P['num_z']-4.6<z<P['num_z']+1.2 or (abs(x)<4.7 and z<P['num_z']))
    S.render.film_transparent=True

cam=bpy.data.cameras.new('c'); co=link(bpy.data.objects.new('c',cam)); S.camera=co
cz=CZ; co.location=(0,-30,cz); co.rotation_euler=(math.pi/2,0,0)
cam.sensor_fit='HORIZONTAL'; cam.sensor_width=36; cam.lens=36*30/10.8; cam.shift_y=-cz/10.8
if PASS=='frente': cam.dof.use_dof=True; cam.dof.focus_distance=27.5; cam.dof.aperture_fstop=.16
r=S.render; r.engine='CYCLES'; r.resolution_x=W; r.resolution_y=round(W*H/10.8); r.resolution_percentage=100
cy=S.cycles; cy.samples=SPP; cy.use_denoising=True; cy.denoiser='OPENIMAGEDENOISE'; cy.max_bounces=6; cy.use_adaptive_sampling=True; cy.adaptive_threshold=.02; cy.sample_clamp_indirect=6; cy.caustics_reflective=False
S.view_settings.view_transform='AgX'; S.view_settings.look='AgX - Medium High Contrast' ; S.view_settings.exposure=-.15
r.image_settings.file_format='PNG'; r.image_settings.color_mode='RGBA'; r.image_settings.color_depth='16'; r.filepath=__import__('os').path.abspath(OUT)
bpy.ops.render.render(write_still=True)
