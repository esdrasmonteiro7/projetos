import bpy,numpy as np,sys,math,os
n=sys.argv[1]; angs=[float(a) for a in sys.argv[2].split(',')]; smp=int(sys.argv[3]); H=int(sys.argv[4]); out=sys.argv[5]
sc=bpy.context.scene; bpy.ops.wm.read_factory_settings(use_empty=True); sc=bpy.context.scene
d=np.load(f'm_{n}.npz'); v,f=d['v'],d['f']
me=bpy.data.meshes.new('b'); me.vertices.add(len(v)); me.vertices.foreach_set('co',v.astype('f4').ravel()); me.loops.add(len(f)*3); me.loops.foreach_set('vertex_index',f[:,::-1].astype('i4').ravel()); me.polygons.add(len(f)); me.polygons.foreach_set('loop_start',np.arange(0,len(f)*3,3,dtype='i4')); me.polygons.foreach_set('use_smooth',np.ones(len(f),bool)); me.update(calc_edges=True); me.validate()
ob=bpy.data.objects.new('b',me); sc.collection.objects.link(ob)
m=bpy.data.materials.new('f'); m.use_nodes=True; p=m.node_tree.nodes['Principled BSDF']
col={'heart':(.92,.02,.06,1)}.get(n,(1.0,.56,.10,1)); p.inputs['Base Color'].default_value=col; p.inputs['Metallic'].default_value=1; p.inputs['Roughness'].default_value=.13
me.materials.append(m)
md=ob.modifiers.new('s','SMOOTH'); md.factor=.5; md.iterations=8
# mundo: estúdio com faixas de luz (equiretangular)
w,h=1024,512; E=np.zeros((h,w,4),'f4'); E[...,3]=1; yy=np.linspace(1,-1,h)[:,None]; xx=np.linspace(-1,1,w)[None]
base=np.array([.20,.17,.15]); E[...,:3]=base+np.clip(yy,0,1)[...,None]*np.array([.34,.32,.34])+np.clip(-yy,0,1)[...,None]*np.array([.10,.06,.10])
def box(cx,cy,rx,ry,c,s=.03):
    global E; dx=(np.abs((xx-cx+1)%2-1)-rx)/s; dy=(np.abs(yy-cy)-ry)/s; k=1/(1+np.exp(np.clip(dx*4,-40,40)))/(1+np.exp(np.clip(dy*4,-40,40))); E[...,:3]+=k[...,None]*np.array(c)
# centro da imagem (x=0) = direção -Y? ajustado por rotação abaixo
box(-.24,.46,.085,.30,(4.6,4.3,3.9),.05); box(.20,.38,.035,.40,(3.4,3.2,3.0),.03); box(.02,-.62,.40,.09,(1.0,.8,1.3),.06); box(-.50,.05,.05,.5,(2.2,1.6,1.6)); box(.50,.0,.07,.5,(2.6,1.6,1.0)); box(0,.95,1,.05,(2.6,2.5,2.5)); box(1.0,.2,.3,.3,(1.2,1.1,1.1)); box(0,.0,.16,.22,(.55,.52,.50),.12)
img=bpy.data.images.new('e',w,h,float_buffer=True); img.pixels.foreach_set(E[::-1].astype('f4').ravel()); 
wd=bpy.data.worlds.new('w'); sc.world=wd; wd.use_nodes=True; nt=wd.node_tree; tx=nt.nodes.new('ShaderNodeTexEnvironment'); tx.image=img; mp=nt.nodes.new('ShaderNodeMapping'); tc=nt.nodes.new('ShaderNodeTexCoord'); mp.inputs['Rotation'].default_value[2]=math.radians(-90 if len(sys.argv)<7 else float(sys.argv[6])); nt.links.new(tc.outputs['Generated'],mp.inputs[0]); nt.links.new(mp.outputs[0],tx.inputs[0]); nt.links.new(tx.outputs[0],nt.nodes['Background'].inputs[0])
cam=bpy.data.cameras.new('c'); co=bpy.data.objects.new('c',cam); sc.collection.objects.link(co); sc.camera=co; co.location=(0,-5.2,0); co.rotation_euler=(math.pi/2,0,0); cam.lens=85; W_=1.16
cam.sensor_fit='VERTICAL'; cam.sensor_height=85*1.2/5.2
sc.render.engine='CYCLES'; c=sc.cycles; c.samples=smp; c.use_denoising=True; c.denoiser='OPENIMAGEDENOISE'; c.max_bounces=5; c.use_adaptive_sampling=True
sc.render.film_transparent=True; asp={'2':.76,'0':.90,'7':.76,'heart':1.0,'star':1.0}[n]; sc.render.resolution_y=H; sc.render.resolution_x=int(H*asp/2)*2; sc.render.image_settings.file_format='PNG'; sc.render.image_settings.color_mode='RGBA'
sc.view_settings.view_transform=os.environ.get('VT','Standard'); sc.view_settings.look=os.environ.get('LK','None'); sc.view_settings.exposure=float(os.environ.get('EX','-0.32')); sc.render.use_persistent_data=True
for i,a in enumerate(angs):
    ob.rotation_euler=(math.radians(-4),0,math.radians(a)); q=out%i
    if os.path.exists(q): continue
    sc.render.filepath=q; bpy.ops.render.render(write_still=True)
