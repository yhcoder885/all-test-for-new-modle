"""Suzu V6 Gate 3: original topology, eye-only local morph propagation and artwork."""
from __future__ import annotations
import argparse,hashlib,json,math,os,struct,sys
from collections import Counter,defaultdict
from pathlib import Path
import bpy
from mathutils import Vector
from mathutils.bvhtree import BVHTree
sys.path.insert(0,str(Path(__file__).resolve().parent))
from sculpt_hair import actions_hash,channels,geom_hash,read_glb,rig_hash
from iris_atlas import bake
from face_palette import paint

INPUT_SHA='6f78602ba1d463be2546ead9571f1172c0fbec68601a1812abc9d6b83e599182'
SIGNED_GLTF='1a03c6010d6f4fff243c5826d10882ed55b15b96afdeb669e0e10a288a37a927'
ARTIFACT='suzu_v6_gate3'
BELOW=.040
LID_Z=(1.416,1.474)
LID_X=(.0221,.077)
X_SCALE=1.085; Z_SCALE=1.151
EYE_OLD_X=.045895
EYE_NEW_X=.04220
EYE_Z=1.43987
LID_LIFT=.00570
IRIS_OLD_X=.04191
IRIS_NEW_X=.04375
IRIS_X_SCALE=1.207
IRIS_Z=1.44205
IRIS_Z_SCALE=1.133
ROLE_NAMES=('FaceMouth','EyeIris','EyeHighlight','Face_00_SKIN','EyeWhite','FaceBrow','FaceEyelash','FaceEyeline')

def sha(p):
    with Path(p).open('rb') as d:return hashlib.file_digest(d,'sha256').hexdigest()

def material_regions(o):
    ms=o.data
    names=[x.name for x in ms.materials]
    assert len(names)==8 and all(k in n for k,n in zip(ROLE_NAMES,names)),names
    polys=[[]for n in names];masks=[set()for n in names]
    for p in ms.polygons:
        ids=tuple(p.vertices);polys[p.material_index].append(ids);masks[p.material_index].update(ids)
    assert sum(map(len,masks))==len(o.data.vertices)==4167
    return names,polys,masks

def skin_holes(p,vs):
    counted=Counter(tuple(sorted((x,y)))for face in p for (x,y) in zip(face,face[1:]+face[:1]))
    all_adj=defaultdict(set);border=defaultdict(set)
    for (x,y),n in counted.items():
        all_adj[x].add(y);all_adj[y].add(x)
        if n==1:border[x].add(y);border[y].add(x)
    done=set();loops={}
    for k in sorted(border):
        if k in done:continue
        todo=[k];done.add(k)
        for i in todo:
            for q in sorted(border[i]):
                if q not in done:done.add(q);todo.append(q)
        if len(todo)!=24 or not all(.025<abs(vs[i][0])<.067 and vs[i][1]>.044-1e-5
                                    and 1.4245<vs[i][2]<1.4551 for i in todo):
            continue
        sign=1 if vs[k][0]>0 else -1
        order=[min(todo)]
        prev=None
        while len(order)<24:
            i=order[-1];q=next(x for x in sorted(border[i])if x!=prev and x not in order)
            order.append(q);prev=i
        loops[sign]=order
    if set(loops)!={-1,1}:raise ValueError('Missing native 24-vertex eyelid opening')
    return all_adj,loops

def mask(o):
    names,polys,masks=material_regions(o)
    basis=o.data.shape_keys.key_blocks[0]
    vs=[tuple(v.co)for v in basis.data]
    adj,loops=skin_holes(polys[3],vs)
    found={}
    def record(i,mid,q,r):
        x,y,z=vs[i]
        assert abs(x)>0.012 and z>1.410
        found[i]={'vertex_id':i,'material_index':mid,'material':names[mid],
                  'basis_rest_xyz_m':list(vs[i]),'influence_weight':q,'boundary_region':r,
                  'side_x_sign':1 if x>0 else -1}
    for sign,rim in loops.items():
        active=set(rim);known=set(rim)
        start=min(range(24),key=lambda j:abs(vs[rim[j]][0]))
        cyc=rim[start:]+rim[:start]
        end=max(range(24),key=lambda j:abs(vs[cyc[j]][0]))
        arcs=[cyc[1:end],cyc[end+1:]]
        upper=max(arcs,key=lambda seq:sum(vs[i][2] for i in seq)/len(seq))
        for i in rim:
            record(i,3,1.,'skin true eyelid aperture edge')
            if i not in (cyc[0],cyc[end]):found[i]['aperture_rim_class']='upper' if i in upper else 'lower'
        for level,w in ((1,.59),(2,.19)):
            nxt=set()
            for g in active:
                for i in adj[g]:
                    if i in known:continue
                    x,y,z=vs[i]
                    if (LID_X[0]<x*sign<LID_X[1] and LID_Z[0]<z<LID_Z[1] and y>BELOW):
                        record(i,3,w,'skin one-ring eyelid transition' if level==1 else 'skin two-ring eyelid transition')
                        nxt.add(i)
            active=nxt;known|=nxt
    for mid in (1,2,4,5,6,7):
        for i in sorted(masks[mid]):
            record(i,mid,.43 if mid==5 else 1.,ROLE_NAMES[mid])
    return found,loops,vs

def deformed(p,zref,key,row):
    x,y,z=p
    sign=row['side_x_sign'];w=row['influence_weight'];c=row['material_index']
    u=x*sign
    if c in (1,2):
        nx=IRIS_NEW_X+(u-IRIS_OLD_X)*IRIS_X_SCALE
        nz=IRIS_Z+(z-IRIS_Z)*IRIS_Z_SCALE
        py=y-(nx-u)*.35
    elif c==5:
        nx=EYE_NEW_X+(u-EYE_OLD_X)*1.05
        nz=z+.0013
        py=y-(nx-u)*.24
    else:
        nx=EYE_NEW_X+(u-EYE_OLD_X)*X_SCALE
        nz=EYE_Z+(z-EYE_Z)*Z_SCALE
        py=y-(nx-u)*.24
    if c!=5:
        # Take the entire close-fitting complex up together, keeping the
        # closed seam and normalized aperture aspect; never move camera/crown.
        z0=row['basis_rest_xyz_m'][2]
        gain=1-.40*min(1.,max(0.,(z0-1.462)/.012)) if c==7 else 1.
        nz+=LID_LIFT*gain
    if c==7:
        z0=row['basis_rest_xyz_m'][2]
        # Keep the original upper lash obstructing the expanded globe,
        # rather than letting the iris cut the middle of the black curve.
        py+=.00175 if z0>1.438 else .00051
        # Keep the black lash tangent to the actual open lid, and leave
        # the delicate upper crease spaced separately.
        near=min(1.,max(0.,(z0-1.434)/.010))
        high=min(1.,max(0.,(1.471-z0)/.010))
        nz-=.0020*near*high
    if key in ('Fcl_EYE_Close','Fcl_EYE_Close_R','Fcl_EYE_Close_L'):
        affected=key=='Fcl_EYE_Close' or (key.endswith('_R') and sign>0) or (key.endswith('_L') and sign<0)
        if affected and c in (1,2,4):
            py-=.0147 if c in (1,2) else .01305
        if affected and c==3 and 'aperture_rim_class' in row:
            spread=min(1.,max(0.,(abs(row['basis_rest_xyz_m'][0])-.040)/.016))
            # A submillimetre overlap on the true rim, not a transparent
            # mask or a second emergency expression mixed into the blink.
            nz+=(-.00068 if row['aperture_rim_class']=='upper' else .00043)*spread
            py+=.00028*spread
    if c in (1,2,4) and key in ('Fcl_EYE_Joy','Fcl_ALL_Joy'):
        py-=.00685 if c in (1,2) else .00555
    return (x+(sign*nx-x)*w,y+(py-y)*w,z+(nz-z)*w)

def reseat_eyeline(o, key, entries, polys):
    # Re-fit the existing 122-vertex Line layer to the *actual* retargeted
    # skin/rim for that expression. No new mesh, viewport-only covering strip,
    # UV remap, or duplicated morph. Tight without being swallowed at the
    # now higher upper eyelid; seed corners and old lash art are kept.
    pts=[v.co.copy() for v in key.data]
    outer=BVHTree.FromPolygons(pts,polys[3],epsilon=0.)
    eye=BVHTree.FromPolygons(pts,polys[1]+polys[2]+polys[4],epsilon=0.)
    moved=[]
    for i,row in entries.items():
        if row['material_index']!=7:continue
        q=key.data[i].co
        origin=Vector((q.x,.335,q.z));dr=Vector((0.,-1.,0.))
        hu=outer.ray_cast(origin,dr)[0]
        eu=eye.ray_cast(origin,dr)[0]
        z0=row['basis_rest_xyz_m'][2]
        clearance=.00168 if z0>1.4335 else .00072
        best=max([q.y]+[p.y+clearance for p in (hu,eu) if p is not None and p.y>.021])
        if best>q.y:
            moved.append(best-q.y)
            q.y=best
    return {'re_seated_native_existing_eyeline_vertices':len(moved),
            'max_vertex_seating_adjustment_m':max(moved,default=0.)}

def shape_lock(o):
    k=o.data.shape_keys
    assert len(o.data.vertices)==4167 and len(k.key_blocks)==58
    entries,loops,vs=mask(o)
    before={n.name:[tuple(v.co) for v in n.data]for n in k.key_blocks}
    profile={}
    _,faces,_=material_regions(o)
    for key in k.key_blocks:
        for i,row in entries.items():
            v=key.data[i];v.co=deformed(before[key.name][i],vs[i][2],key.name,row)
        fit=reseat_eyeline(o,key,entries,faces)
        p=[tuple(v.co) for v in key.data];c=[i for i,(a,b)in enumerate(zip(before[key.name],p))if a!=b]
        assert set(c)<=set(entries)
        profile[key.name]={'changed_vertices':len(c),'unchanged_vertices_exact':len(p)-len(c),
                           'max_displacement_m':max((math.dist(before[key.name][i],p[i])for i in c),default=0.),**fit}
    # Blender stores the raw Basis mesh separately from shape keys.
    for i in entries:o.data.vertices[i].co=k.key_blocks[0].data[i].co
    o.data.update()
    r={}
    for side,t in loops.items():
        p0=[vs[i] for i in t];p1=[tuple(k.key_blocks[0].data[i].co) for i in t]
        def mm(p):
            xs=[a[0]*side for a in p];zs=[a[2]for a in p]
            area=.5*abs(sum(x*y2-x2*y for x,x2,y,y2 in zip(xs,xs[1:]+xs[:1],zs,zs[1:]+zs[:1])))
            return {'inner_x_m':min(xs),'outer_x_m':max(xs),'width_m':max(xs)-min(xs),'height_m':max(zs)-min(zs),'area_m2':area}
        a,b=mm(p0),mm(p1)
        r[str(side)]={'before':a,'after':b,
                      'linear_equivalent_growth_percent':(math.sqrt(b['area_m2']/a['area_m2'])-1)*100,
                      'axis_growth_percent_x_z':[(b[k]/a[k]-1)*100 for k in ('width_m','height_m')],
                      'inner_corner_gap_over_width':2*b['inner_x_m']/b['width_m'],'width_over_height':b['width_m']/b['height_m']}
    return entries,profile,r,loops

def swap_texture(m,p):
    n=next(n for n in m.node_tree.nodes if n.type=='TEX_IMAGE')
    im=bpy.data.images.load(str(p.resolve()),check_existing=False)
    im.name=p.name;im.alpha_mode='STRAIGHT';im.colorspace_settings.name='sRGB';im.pack()
    n.image=im
    return im.name

def portable(dest,reference):
    refsha=sha(reference)
    if refsha!=SIGNED_GLTF:raise ValueError(f'Wrong Gate 2 portable animation reference {refsha}')
    raw=dest/(ARTIFACT+'_working.glb')
    dst=dest/(ARTIFACT+'.glb')
    ink=bpy.data.materials['V6 | culled cool indigo hair rim']
    ink.use_backface_culling=True
    ns=ink.node_tree.nodes
    ink.node_tree.links.new(ns.get('Principled BSDF').outputs['BSDF'],ns.get('Material Output').inputs['Surface'])
    result=bpy.ops.export_scene.gltf(filepath=str(raw),export_format='GLB',export_apply=False,export_animations=True,
       export_cameras=False,export_lights=False,export_vertex_color='MATERIAL',export_skins=True,
       export_morph=True,export_all_influences=False,export_materials='EXPORT',export_extras=True)
    if result!={'FINISHED'} or not raw.exists():raise RuntimeError(result)
    nj,nb=read_glb(raw);oj,ob=read_glb(reference)
    earlier,here=channels(oj,ob),channels(nj,nb)
    if len(earlier)!=559 or set(earlier)!=set(here):raise ValueError('Original 559 motion channels not present')
    new_s=[];new_c=[];h=hashlib.sha256()
    for key,(_,s,*old_a) in earlier.items():
        c,n,*new_a=here[key]
        if old_a!=new_a:raise ValueError(f'Original portable motion values were changed for {key}')
        sm={k:v for k,v in n.items() if k!='interpolation'}
        if 'interpolation' in s:sm['interpolation']=s['interpolation']
        new_s.append(sm);ch=dict(c);ch['sampler']=len(new_c);new_c.append(ch)
        h.update(repr((key,s.get('interpolation','LINEAR'),old_a)).encode())
    clip={k:v for k,v in oj['animations'][0].items()if k not in ('channels','samplers')}
    clip['channels']=new_c;clip['samplers']=new_s;nj['animations']=[clip]
    current_face=next(m for m in nj['meshes'] if m.get('extras',{}).get('targetNames'))
    primary_face=next(m for m in oj['meshes'] if m.get('extras',{}).get('targetNames'))
    native_labels=current_face['extras']['targetNames']
    if len(native_labels)!=57 or native_labels!=primary_face['extras']['targetNames']:
        raise ValueError('A native expression is out of order or missing on GLB')
    p=json.dumps(nj,ensure_ascii=False,separators=(',',':')).encode()
    p+=b' '*((-len(p))%4)
    temp=dst.with_suffix('.pending')
    temp.write_bytes(struct.pack('<4sIIII',b'glTF',2,28+len(p)+len(nb),len(p),0x4e4f534a)
                     +p+struct.pack('<II',len(nb),0x004e4942)+nb)
    os.replace(temp,dst);raw.unlink()
    proof={'signed_Gate2_glb_sha256':refsha,'candidate_glb_sha256':sha(dst),'clip_name':clip['name'],
           'original_portable_animation_exact_channel_count':len(new_c),
           'all_sample_times_values_and_interpolation_bits_sha256':h.hexdigest(),
           'native_morph_names_plus_basis':['Basis']+native_labels,
           'same_native_skeleton_joint_count':len(nj['skins'][0]['joints'])}
    assert len(nj['skins'][0]['joints'])==len(oj['skins'][0]['joints'])==186
    (dest/'gate3_glb_proof.json').write_text(json.dumps(proof,indent=2,ensure_ascii=False)+'\n')
    print('GATE3 GLB',dst,dst.stat().st_size,proof['candidate_glb_sha256'],flush=True)

def build(args):
    f=Path(args.input).resolve()
    if sha(f)!=INPUT_SHA:raise ValueError('Face source must be the signed Gate 2 Blender')
    bpy.ops.wm.open_mainfile(filepath=str(f))
    scene=bpy.context.scene;scene.frame_set(1)
    rig=next(o for o in scene.objects if o.type=='ARMATURE')
    a=actions_hash();b=rig_hash(rig)
    o=scene.objects['Face']
    other={n.name:geom_hash(n) for n in scene.objects if n.type=='MESH' and n!=o}
    dest=Path(args.out_dir).resolve();dest.mkdir(parents=True,exist_ok=True)
    t=dest/'textures'
    refs=bake(t)
    atlas={str(i):{'source_material':o.data.materials[i].name,
                   'source_native_atlas':next(n.image.name for n in o.data.materials[i].node_tree.nodes if n.type=='TEX_IMAGE'),
                   'replacement':swap_texture(o.data.materials[i],p),'sha256':sha(p),'actual_resolution':[2048,2048],
                   'native_uv_loops_preserved':True}for i,p in zip((1,2),refs)}
    original_basis=[tuple(v.co)for v in o.data.shape_keys.key_blocks[0].data]
    face_images,patches=paint(t,o,original_basis)
    for i,p,source in face_images:
        atlas[str(i)]={'source_material':o.data.materials[i].name,'source_native_atlas':source,
           'replacement':swap_texture(o.data.materials[i],p),'sha256':sha(p),'actual_resolution':[2048,2048],
           'native_uv_loops_preserved':True}
    v,k,g,h=shape_lock(o)
    assert a==actions_hash() and b==rig_hash(rig)
    assert all(geom_hash(scene.objects[n])==digest for n,digest in other.items())
    (dest/'gate3_eye_vertex_region.json').write_text(json.dumps({'basis_voxel_guard':{'skin_floor_y':BELOW,'skin_z_bounds':LID_Z,'skin_abs_x_bounds':LID_X,
           'topological_rim_radius_steps':2},'original_material_ids_unchanged':True,'skin_opening_vertex_ids_by_side_x':h,
           'vertex_weights':[v[i]for i in sorted(v)]},ensure_ascii=False,indent=2)+'\n')
    report={'signed_Gate2_SHA256':INPUT_SHA,'all_other_meshes_unchanged':len(other),'old_rig_sha256':b,'old_action_sha256':a,
            'iris_image_atlas':atlas,'skin_uv_paint_anchors':patches,'eye_local_lift_m':LID_LIFT,
            'bilateral_pupil_center_native_uv':[[.250244,.4880],[.749756,.4880]],
            '2K_full_composite_Iris_attachment_sha256':sha(refs[2]),'non_eye_vertices_unchanged_in_every_key':4167-len(v),
            'all_58_native_morphs':k,'actual_mesh_aperture_measurements':g}
    (dest/'gate3_sculpt_proof.json').write_text(json.dumps(report,indent=2,ensure_ascii=False)+'\n')
    out=dest/(ARTIFACT+'.blend')
    bpy.context.preferences.filepaths.save_version=0
    bpy.ops.wm.save_as_mainfile(filepath=str(out),compress=True)
    print('EYE BLEND',out,sha(out),json.dumps(g),flush=True)
    if not args.blend_only:portable(dest,Path(args.reference_glb).resolve() if args.reference_glb else f.with_suffix('.glb'))

if __name__=='__main__':
    ap=argparse.ArgumentParser(description=__doc__)
    ap.add_argument('--input',required=True);ap.add_argument('--out-dir',required=True)
    ap.add_argument('--reference-glb',help='signed Gate 2 GLB; rebuild uses sibling of original input by default')
    mode=ap.add_mutually_exclusive_group()
    mode.add_argument('--blend-only',action='store_true')
    mode.add_argument('--export-existing',action='store_true',help='export exact completed Gate 3 candidate without resaving the blend')
    args=ap.parse_args(sys.argv[sys.argv.index('--')+1:] if '--' in sys.argv else [])
    if args.export_existing:
        if not args.reference_glb:ap.error('--export-existing needs the signed Gate 2 reference')
        dest=Path(args.out_dir).resolve();dest.mkdir(parents=True,exist_ok=True)
        bpy.ops.wm.open_mainfile(filepath=str(Path(args.input).resolve()))
        portable(dest,Path(args.reference_glb).resolve())
    else:build(args)
