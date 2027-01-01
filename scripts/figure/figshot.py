"""blender -b --factory-startup -P figshot.py -- OUT.png VIEW [part,part,..|all] [--w 674] [--s 48] [--grey] [--crop x0,y0,x1,y1]     VIEW: ref (the drawing's own camera) front side back q (slant) face (near, from the drawing's side) faceside  or yaw,height,metres_high   crop: points of the drawing, only with ref"""
import bpy, sys, os, glob, math, numpy as np
W=os.environ.get('FIGURE',os.getcwd()); J=__import__('json').load(open(W+'/figure.json',encoding='utf8')); PPM,X0,Y0,Z0,TURN=[float(J[k]) for k in ('ppm','x0','y0','z0','turn')]; PW,PH=J['size']; os.makedirs(W+'/out',exist_ok=True); a=sys.argv[sys.argv.index('--')+1:]; o=lambda k,d:a[a.index(k)+1] if k in a else d
out,view=a[0],a[1]; names=a[2] if len(a)>2 and not a[2].startswith('--') else 'all'
S=bpy.context.scene
for x in list(bpy.data.objects): bpy.data.objects.remove(x)
def mat(grey):
    m=bpy.data.materials.new('m'); m.use_nodes=True; t=m.node_tree; b=t.nodes['Principled BSDF']
    def at(n): q=t.nodes.new('ShaderNodeAttribute'); q.attribute_name=n; return q
    if grey: b.inputs['Base Color'].default_value=(.35,.35,.35,1); b.inputs['Roughness'].default_value=.6; return m
    t.links.new(at('col').outputs['Color'],b.inputs['Base Color']); t.links.new(at('rough').outputs['Fac'],b.inputs['Roughness']); t.links.new(at('metal').outputs['Fac'],b.inputs['Metallic']); t.links.new(at('emit').outputs['Color'],b.inputs['Emission Color']); b.inputs['Emission Strength'].default_value=1.; return m
M=mat('--grey' in a)
L=sorted(os.path.basename(f)[:-4] for f in glob.glob(W+'/parts/*.npz')) if names=='all' else names.split(',')
tri=0
for n in L:
    d=np.load(W+'/parts/%s.npz'%n); V,Q=d['V'],d['Q']; me=bpy.data.meshes.new(n); k=Q.shape[1]; me.vertices.add(len(V)); me.vertices.foreach_set('co',V.ravel()); me.loops.add(Q.size); me.loops.foreach_set('vertex_index',Q.ravel()); me.polygons.add(len(Q)); me.polygons.foreach_set('loop_start',np.arange(len(Q))*k); me.polygons.foreach_set('loop_total',np.full(len(Q),k)); me.update(); me.validate(); me.polygons.foreach_set('use_smooth',np.ones(len(me.polygons),bool)); tri+=len(Q)*(k-2)
    for c,t in (('col','FLOAT_COLOR'),('emit','FLOAT_COLOR')): z=me.attributes.new(c,t,'POINT'); z.data.foreach_set('color',np.hstack([d[c],np.ones((len(V),1),np.float32)]).ravel())
    for c in ('rough','metal'): z=me.attributes.new(c,'FLOAT','POINT'); z.data.foreach_set('value',d[c].ravel())
    ob=bpy.data.objects.new(n,me); me.materials.append(M); S.collection.objects.link(ob)
if '--noink' not in a:          # the drawing's black line: every part once more, a little larger, turned inside out, seen only from behind (figure.json "ink": {part: metres})
    K=bpy.data.materials.new('ink'); K.use_nodes=True; t=K.node_tree; t.nodes.clear(); g=t.nodes.new('ShaderNodeNewGeometry'); e=t.nodes.new('ShaderNodeEmission'); e.inputs[0].default_value=(.006,.006,.009,1); q=t.nodes.new('ShaderNodeBsdfTransparent'); m=t.nodes.new('ShaderNodeMixShader'); u=t.nodes.new('ShaderNodeOutputMaterial'); lp=t.nodes.new('ShaderNodeLightPath'); mu=t.nodes.new('ShaderNodeMath'); mu.operation='MULTIPLY'
    t.links.new(g.outputs['Backfacing'],mu.inputs[0]); t.links.new(lp.outputs['Is Camera Ray'],mu.inputs[1]); t.links.new(mu.outputs[0],m.inputs[0]); t.links.new(q.outputs[0],m.inputs[1]); t.links.new(e.outputs[0],m.inputs[2]); t.links.new(m.outputs[0],u.inputs[0])
    for n in L:
        wd_=J.get('ink',{}).get(n,0 if 'tips' in n or 'eye' in n else .0005 if 'hair' in n else .0007 if 'head' in n else .0012)
        if not wd_: continue
        me=bpy.data.objects[n].data.copy(); c=np.empty(len(me.vertices)*3,np.float32); me.vertices.foreach_get('co',c); w=np.empty_like(c); me.vertices.foreach_get('normal',w); me.vertices.foreach_set('co',c+w*wd_); me.materials.clear(); me.materials.append(K); ob=bpy.data.objects.new(n+'_ink',me); S.collection.objects.link(ob)
print('[render] %d parts, %d triangles'%(len(L),tri))
HF=Z0*1.11; ZF=Z0*.513; HE=Z0-.12; V={'ref':(TURN,Z0-(PH/2-Y0)/PPM,PH/PPM),'front':(0,ZF,HF),'side':(90,ZF,HF),'back':(180,ZF,HF),'q':(-40,ZF,HF),'qb':(150,ZF,HF),'face':(20,HE,.36),'facefront':(2,HE,.36),'faceside':(92,HE,.36),'faceq':(-25,HE,.36)}
yaw,zc,hi=V[view] if view in V else [float(v) for v in view.split(',')]; w=int(o('--w',674)); ar=PW/PH if view=='ref' else (.62 if hi>1.5 else 1.)
ya=math.radians(yaw); r=np.array([math.cos(ya),math.sin(ya),0]); f=np.array([-math.sin(ya),math.cos(ya),0]); off=(PW/2-X0)/PPM if view=='ref' else (.0 if hi>.5 else .012)
if view=='ref' and '--crop' in a:
    x0,y0,x1,y1=[float(v) for v in o('--crop','').split(',')]; off=((x0+x1)/2-X0)/PPM; zc=Z0-((y0+y1)/2-Y0)/PPM; hi=(y1-y0)/PPM; ar=(x1-x0)/(y1-y0)
cd=bpy.data.cameras.new('c'); cam=bpy.data.objects.new('c',cd); S.collection.objects.link(cam); S.camera=cam; cd.type='ORTHO'; cd.ortho_scale=max(hi,hi*ar); cam.location=r*off-f*6+np.array([0,0,zc]); cam.rotation_euler=(math.pi/2,0,ya); cd.clip_end=50
S.render.resolution_x=w; S.render.resolution_y=int(round(w/ar)); S.render.resolution_percentage=100
def area(az,el,dist,size,power,col=(1,1,1)):          # az: degrees from the camera, + = viewer's right
    b=ya+math.radians(az); p=np.array([math.sin(b)*math.cos(math.radians(el)),-math.cos(b)*math.cos(math.radians(el)),math.sin(math.radians(el))])*dist+np.array([0,0,1.3]); l=bpy.data.lights.new('l','AREA'); l.size=size; l.energy=power; l.color=col; q=bpy.data.objects.new('l',l); S.collection.objects.link(q); q.location=p
    import mathutils; q.rotation_euler=mathutils.Vector(p-np.array([0,0,1.3])).to_track_quat('Z','Y').to_euler()
area(35,48,3.2,1.2,165,(1,.97,.94)); area(-50,25,3.5,2.,45,(.86,.92,1)); area(150,40,3,1.2,120,(.9,.95,1)); area(-140,35,3,1.,90,(.9,.95,1))
wd=bpy.data.worlds.new('w'); S.world=wd; wd.use_nodes=True; nt=wd.node_tree; bg=nt.nodes['Background']; bg.inputs[0].default_value=(.62,.63,.65,1); bg.inputs[1].default_value=.42
S.render.engine='CYCLES'; S.cycles.samples=int(o('--s',48)); S.cycles.use_denoising=True; S.cycles.max_bounces=4; S.cycles.transparent_max_bounces=24; S.render.film_transparent=True
p=bpy.context.preferences.addons['cycles'].preferences
if '--cpu' not in a:
    for ty in ('OPTIX','CUDA','HIP','METAL','ONEAPI'):          # the first kind of graphics card there is, else the processor
        try: p.compute_device_type=ty
        except TypeError: continue
        p.get_devices(); g_=[d for d in p.devices if d.type==ty]
        if g_:
            for d in p.devices: d.use=d.type==ty
            S.cycles.device='GPU'; break
S.view_settings.view_transform='Standard'; S.render.image_settings.file_format='PNG'; S.render.image_settings.color_mode='RGBA'; S.render.filepath=os.path.join(W,'out',out)
if os.path.exists(S.render.filepath): os.remove(S.render.filepath)
if '--turn' in a:          # N pictures round the figure, the light stays with the camera
    N=int(o('--turn','48')); E=bpy.data.objects.new('E',None); S.collection.objects.link(E)
    for q in S.collection.objects:
        if q.type=='MESH': q.parent=E
    for i in range(N): E.rotation_euler=(0,0,2*math.pi*i/N); S.render.filepath=os.path.join(W,'out','turn','%03d.png'%i); bpy.ops.render.render(write_still=True)
else: bpy.ops.render.render(write_still=True)
