"""Content hash for the approved 2A motion, independent of Blender container/compression metadata."""
import hashlib,struct,sys
from pathlib import Path
from array import array
import bpy

APPROVED_H_CONTENT_SHA="e8ccc66c1ea76bd714e3a8342964008be8301a3a914d728237591e87e5927fb2"

def equivalent_content_sha256():
    h=hashlib.sha256()
    def put(x):
        b=repr(x).encode('utf-8');h.update(struct.pack('<Q',len(b)));h.update(b)
    def buf(a,field,k,typ='f'):
        ar=array(typ,[0]*(len(a)*k));a.foreach_get(field,ar)
        ba=ar.tobytes();h.update(struct.pack('<Q',len(ba)));h.update(ba)
    def v1(x):
        if x is None or isinstance(x,(int,bool,float,str)):return x
        try:
            return tuple(v1(v)for v in x)
        except TypeError:
            return getattr(x,'name',type(x).__name__)
    sc=bpy.context.scene
    put((sc.frame_start,sc.frame_end,sc.render.fps,sc.render.fps_base))
    for o in sorted(sc.objects,key=lambda x:x.name):
        put((o.name,o.type,o.parent.name if o.parent else None,o.parent_bone,
             tuple(map(tuple,o.matrix_basis)),tuple(map(tuple,o.matrix_parent_inverse)),o.hide_render))
        if o.type=='ARMATURE':
            for b in o.data.bones:
                put((b.name,b.parent.name if b.parent else None,tuple(map(tuple,b.matrix_local)),b.use_deform,b.inherit_scale))
        if o.type!='MESH':continue
        m=o.data
        buf(m.vertices,'co',3)
        put((len(m.edges),len(m.loops),len(m.polygons)))
        for p in m.polygons:put((tuple(p.vertices),p.material_index,p.use_smooth))
        for u in m.uv_layers:put(u.name);buf(u.data,'uv',2)
        for l in m.color_attributes:put((l.name,l.domain,l.data_type));buf(l.data,'color',4)
        if m.has_custom_normals:buf(m.corner_normals,'vector',3)
        put(tuple(g.name for g in o.vertex_groups))
        for v in m.vertices:
            put(tuple((g.group,g.weight)for g in v.groups))
        if m.shape_keys:
            for k in m.shape_keys.key_blocks:
                put((k.name,k.relative_key.name if k.relative_key else None,k.slider_min,k.slider_max,k.vertex_group));buf(k.data,'co',3)
        for d in o.modifiers:
            put((d.name,d.type,[(k,v1(getattr(d,k)))for k in ('show_render','show_viewport','use_deform_preserve_volume','object','render_levels','thickness','offset')if hasattr(d,k)]))
        put(tuple(j.material.name if j.material else None for j in o.material_slots))
    for mat in sorted(bpy.data.materials,key=lambda x:x.name):
        put((mat.name,mat.use_nodes,mat.use_backface_culling,mat.surface_render_method,
             tuple(mat.diffuse_color),float(mat.metallic),float(mat.roughness)))
        if not mat.node_tree:continue
        for n in sorted(mat.node_tree.nodes,key=lambda v:v.name):
            put((n.type,n.name,v1(getattr(n,'image',None)),getattr(n,'attribute_name',None),
                 getattr(n,'layer_name',None),getattr(n,'uv_map',None),getattr(n,'operation',None),getattr(n,'blend_type',None),
                 getattr(n,'interpolation',None),getattr(n,'extension',None),
                tuple((j.identifier,v1(j.default_value))for j in n.inputs if hasattr(j,'default_value'))))
            if hasattr(n,'color_ramp'):
                put((n.color_ramp.interpolation,tuple((x.position,tuple(x.color))for x in n.color_ramp.elements)))
        put(sorted((l.from_node.name,l.from_socket.identifier,l.to_node.name,l.to_socket.identifier)for l in mat.node_tree.links))
    for im in sorted(bpy.data.images,key=lambda v:v.name):
        if im.packed_file:put((im.name,tuple(im.size),im.colorspace_settings.name,im.alpha_mode,hashlib.sha256(bytes(im.packed_file.data)).hexdigest()))
    for ac in sorted(bpy.data.actions,key=lambda v:v.name):
        put((ac.name,tuple(ac.frame_range)))
        for c in sorted(ac.fcurves,key=lambda q:(q.data_path,q.array_index)):
            put((c.data_path,c.array_index,c.extrapolation,tuple(p.interpolation for p in c.keyframe_points)))
            buf(c.keyframe_points,'co',2);buf(c.keyframe_points,'handle_left',2);buf(c.keyframe_points,'handle_right',2)
    return h.hexdigest()

if __name__=='__main__':
    print('SEMANTIC_SHA256='+equivalent_content_sha256(),flush=True)
