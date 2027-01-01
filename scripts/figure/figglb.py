"""blender -b --factory-startup -P figglb.py -- OUT.glb SHARE   all parts, thinned to SHARE of their triangles, five materials, colours in the points"""
import bpy,sys,os,glob,numpy as np
W=os.environ.get('FIGURE',os.getcwd()); a=sys.argv[sys.argv.index('--')+1:]; S=bpy.context.scene
for x in list(bpy.data.objects): bpy.data.objects.remove(x)
MT=[('cloth',.85,0,0),('leather',.52,.1,0),('plate',.42,.5,0),('bright',.35,.55,0),('glow',.5,0,2.0),('skin',.48,0,0),('hair',.42,.0,0)]; M=[]
for n,r,m,e in MT:
    q=bpy.data.materials.new(n); q.use_nodes=True; b=q.node_tree.nodes['Principled BSDF']; b.inputs['Roughness'].default_value=r; b.inputs['Metallic'].default_value=m; v=q.node_tree.nodes.new('ShaderNodeVertexColor'); v.layer_name='col'; q.node_tree.links.new(v.outputs[0],b.inputs['Base Color'])
    if e: b.inputs['Emission Color'].default_value=(1,.06,.05,1); b.inputs['Emission Strength'].default_value=e
    M.append(q)
tot=0
for f in sorted(glob.glob(W+'/parts/*.npz')):
    n=os.path.basename(f)[:-4]; d=np.load(f); V,Q=d['V'],d['Q']; k=Q.shape[1]; me=bpy.data.meshes.new(n); me.vertices.add(len(V)); me.vertices.foreach_set('co',V.ravel()); me.loops.add(Q.size); me.loops.foreach_set('vertex_index',Q.ravel()); me.polygons.add(len(Q)); me.polygons.foreach_set('loop_start',np.arange(len(Q))*k); me.polygons.foreach_set('loop_total',np.full(len(Q),k)); me.update(); me.validate()
    z=me.attributes.new('col','FLOAT_COLOR','POINT'); z.data.foreach_set('color',np.hstack([d['col'],np.ones((len(V),1),np.float32)]).ravel())
    for c,v in (('rough',d['rough']),('metal',d['metal']),('em',d['emit'].max(1))): z=me.attributes.new(c,'FLOAT','POINT'); z.data.foreach_set('value',v.astype(np.float32).ravel())
    ob=bpy.data.objects.new(n,me); S.collection.objects.link(ob); sh=__import__('json').load(open(W+'/figure.json',encoding='utf8')).get('thin',{}).get(n,.3 if n in('head','eye','hair') else .05 if n=='cape' else float(a[1])); m=ob.modifiers.new('d','DECIMATE'); m.ratio=sh; bpy.context.view_layer.objects.active=ob; ob.select_set(True); bpy.ops.object.modifier_apply(modifier='d'); ob.select_set(False); me=ob.data
    for q in M: me.materials.append(q)
    N=len(me.vertices); g=lambda c:(lambda A:(me.attributes[c].data.foreach_get('value',A),A)[1])(np.empty(N,np.float32)); ro,mt,em=g('rough'),g('metal'),g('em'); lv=np.empty(len(me.loops),np.int32); me.loops.foreach_get('vertex_index',lv); ls=np.empty(len(me.polygons),np.int32); me.polygons.foreach_get('loop_start',ls); i=lv[ls]
    k=np.where(em[i]>.15,4,np.where(mt[i]>.52,3,np.where(mt[i]>.25,2,np.where(ro[i]>.66,0,1)))); k[:]=5 if n in('head','eye') else 6 if n.startswith('hair') else k; me.polygons.foreach_set('material_index',k.astype(np.int32)); me.polygons.foreach_set('use_smooth',np.ones(len(me.polygons),bool))
    for c in ('rough','metal','em'): me.attributes.remove(me.attributes[c])
    t=sum(len(p.vertices)-2 for p in me.polygons); tot+=t; print('[glb] %-8s %7d'%(n,t))
bpy.ops.export_scene.gltf(filepath=os.path.join(W,a[0]),export_format='GLB',export_yup=True,export_vertex_color='ACTIVE',export_all_vertex_colors=False) if True else None
print('[glb] triangles',tot,'MB %.1f'%(os.path.getsize(os.path.join(W,a[0]))/1e6))
