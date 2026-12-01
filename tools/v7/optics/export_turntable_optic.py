#!/usr/bin/env python3
"""Bake the exact final Blender skin and V7 natural expression for a read-only optical turntable."""
from pathlib import Path
import argparse,array,hashlib,json,struct,sys
import bpy
from mathutils import Vector
sys.path.insert(0,str(Path(__file__).parent))
from render_v7_hero_turntable import digest,dump,fingerprint_model,freeze_approved_presentation,visible_bound,LOCK

def bind_exact():
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument('--out',type=Path,required=True);p.add_argument('--expected-sha',required=True)
    p.add_argument('--rest',type=Path,required=True)
    return p.parse_args(sys.argv[sys.argv.index('--')+1:])

def main():
    a=bind_exact();source=Path(bpy.data.filepath);h=digest(source);t=source.stat().st_mtime_ns
    if h!=a.expected_sha or h==LOCK:raise RuntimeError('Exact current canonical animated Blender is required')
    s=bpy.context.scene;rest=json.loads(a.rest.read_text());fp=fingerprint_model()
    assert rest['v7_face_fingerprint']==fp
    track,expression=freeze_approved_presentation(s,rest)
    assert track=='Suzu V7 | Optical Mocap Dance'
    deps=bpy.context.evaluated_depsgraph_get()
    objects=[o for o in s.objects if o.type=='MESH' and not o.hide_render]
    orig,_=visible_bound(s)
    geo=hashlib.sha256();witness={};optics=[];points=[]
    clean=bpy.data.collections.new('Temporary aligned V7 product optics')
    s.collection.children.link(clean)
    # Use the same backface export conversion already used by the signed portable
    # V7 build; this affects only this detached optical copy in memory.
    hidden=bpy.data.materials['V6 | culled cool indigo hair rim']
    hidden.use_backface_culling=True
    n=hidden.node_tree.nodes
    hidden.node_tree.links.new(n['Principled BSDF'].outputs['BSDF'],n['Material Output'].inputs['Surface'])
    for o in objects:
        ev=o.evaluated_get(deps)
        g=bpy.data.meshes.new_from_object(ev,preserve_all_data_layers=True,depsgraph=deps)
        tone=o.name
        c=bpy.data.objects.new('Optical - '+tone,g);clean.objects.link(c);c.matrix_world=ev.matrix_world.copy()
        optics.append(c)
        bb=[c.matrix_world@Vector(v) for v in ev.bound_box];points.extend(bb)
        pack=array.array('f',[0.])*(3*len(g.vertices));g.vertices.foreach_get('co',pack)
        geo.update(tone.encode());geo.update(pack.tobytes())
        witness[tone]={'evaluated_vertex_count':len(g.vertices),
            'materials':[m.name for m in g.materials if m],
            'evaluated_position_sha256':hashlib.sha256(pack.tobytes()).hexdigest()}
    if len(optics)<150:raise RuntimeError('This is not the exact full V7 figure')
    def bounds(vec):
        return [[min(p[i] for p in vec),max(p[i] for p in vec)] for i in range(3)]
    bound=bounds(points)
    if any(abs(a-b)>1.e-6 for xx,yy in zip(bounds(orig),bound) for a,b in zip(xx,yy)):
        raise RuntimeError('Full production model extent lost in optical export')
    out=a.out.resolve();out.parent.mkdir(parents=True,exist_ok=True)
    bpy.ops.object.select_all(action='DESELECT')
    for o in optics:o.select_set(True)
    bpy.context.view_layer.objects.active=optics[0]
    tmp=out.with_name(out.stem+'.pending.glb')
    opts=dict(filepath=str(tmp),export_format='GLB',use_selection=True,export_animations=False,
       export_lights=False,export_cameras=False,export_morph=False,export_skins=False,
       export_apply=False,export_materials='EXPORT',export_extras=False,export_yup=True,
       export_vertex_color='MATERIAL',export_draco_mesh_compression_enable=False)
    allowed=bpy.ops.export_scene.gltf.get_rna_type().properties.keys()
    if bpy.ops.export_scene.gltf(**{k:v for k,v in opts.items()if k in allowed})!={'FINISHED'}:
        raise RuntimeError('Optical geometry export failed')
    raw=tmp.read_bytes();jsize=struct.unpack_from('<I',raw,12)[0];g=json.loads(raw[20:20+jsize])
    if 'animations'in g or 'skins'in g or len(g.get('meshes',[]))!=len(optics):
        raise RuntimeError('Staging GLB must contain just the actual frozen evaluated model, no motion keys')
    if any('uri'in x for x in g['buffers']+g.get('images',[])):raise RuntimeError('Offline only')
    ms={x.get('name'):x for x in g['materials']}
    for name in ('V6 | silver lavender to mist blue','V6 | cool violet underfur'):
        assert 'KHR_materials_unlit' in ms[name].get('extensions',{}),name
    assert not ms[hidden.name].get('doubleSided',False)
    assert digest(source)==h and source.stat().st_mtime_ns==t
    tmp.replace(out)
    rpt=dict(schema='suzu-v7-turntable-evaluated-optic-1',source_filename=source.name,
        source_blend_sha256=h,source_gate1_presentation_sha256=rest['model_hash'],source_action_verified=track,
        v7_face=fp,actual_expression=expression,optical_static_glb_sha256=digest(out),
        optical_only_unpublished_contains_no_motion_data=True,full_evaluated_geometry_sha256=geo.hexdigest(),
        model_bounds_blender_xyz_per_axis=bound,
        meshes_count=len(optics),textures_count=len(g.get('images',[])),objects=witness)
    dump(out.with_suffix('.json'),rpt)
    print('V7_CANONICAL_DIRECT_GEOMETRY',rpt['source_blend_sha256'],rpt['optical_static_glb_sha256'],len(optics),flush=True)
if __name__=='__main__':main()
