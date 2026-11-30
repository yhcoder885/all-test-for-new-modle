"""Topology-first eye ratios and ray-tested actual native eyelid closure, in metres."""
from __future__ import annotations
import argparse
from collections import Counter,defaultdict
import json
import math
import sys
from pathlib import Path

sys.path.insert(0,str(Path(__file__).resolve().parent))
from render_gate3_face import sha,set_expression
from gate2_sections import split_cast

APERTURE_POINT_COUNT=24
CHEEK_Z_M=1.414
CHEEK_FORWARD_Y_MIN_M=0.
CHEEK_AUDIT_ALTERNATIVE_Y_M=.025
LID_TEST_WORLDPITCH_M=.00055
YAW_DEG=(-55,-35,-18,0,18,35,55)
IRIS_DEFAULT_UV={-1:(.750,.50),1:(.250,.50)}
PROTECTED_EYE_MATERIALS=('EyeIris','EyeHighlight','EyeWhite','FaceBrow','FaceEyelash','FaceEyeline')

def aperture_ratios(a,b,dp,cheek):
    wa,wb=a[1]-a[0],b[1]-b[0];ha,hb=a[3]-a[2],b[3]-b[2]
    return {'inner_gap_mm':1000*(b[0]-a[1]),'eye_width_each_mm':[1000*wa,1000*wb],
      'eye_height_each_mm':[1000*ha,1000*hb],'inner_gap_to_average_width':(b[0]-a[1])/(.5*(wa+wb)),
      'inner_gap_to_width_each':[(b[0]-a[1])/wa,(b[0]-a[1])/wb],
      'pupil_distance_mm':1000*dp,'cheek_width_mm':1000*cheek,'pupil_distance_to_cheek_width':dp/cheek,
      'width_to_height_each':[wa/ha,wb/hb]}

def material_role(name):
    for role in ('EyeIris','EyeHighlight','EyeWhite','FaceBrow','FaceEyelash','FaceEyeline','FaceMouth'):
        if role in name:return role
    if 'Face_00_SKIN' in name:return 'skin'
    return name

def boundaries(mesh,mat_roles):
    counts=Counter(tuple(sorted(e))for f in mesh.polygons if mat_roles[f.material_index]=='skin' for e in f.edge_keys)
    adj=defaultdict(set)
    for (a,b),n in counts.items():
        if n==1:adj[a].add(b);adj[b].add(a)
    out=[]
    while adj:
        todo=[next(iter(adj))];grp=[]
        while todo:
            i=todo.pop()
            if i in adj:grp.append(i);todo.extend(sorted(adj.pop(i)))
        out.append(sorted(grp))
    return out

def bbox(v):
    return [[min(x[a]for x in v),max(x[a]for x in v)]for a in range(3)]

def slots_and_data(bpy):
    o=bpy.data.objects['Face']; dg=bpy.context.evaluated_depsgraph_get()
    q=o.evaluated_get(dg);m=q.to_mesh()
    m.calc_loop_triangles()
    return q,m,[material_role(v.name)for v in m.materials],[tuple(q.matrix_world@v.co)for v in m.vertices]

def triangle_geometry(m,role):
    return [tuple(t.vertices)for t in m.loop_triangles if role[m.polygons[t.polygon_index].material_index]=='skin']

def aperture_loops(m,roles,v):
    loops=[]
    for ii in boundaries(m,roles):
        b=bbox([v[i]for i in ii])
        if len(ii)==APERTURE_POINT_COUNT and b[1][0]>.025 and 1.39<b[2][0]<b[2][1]<1.49:
            loops.append((b,ii))
    loops.sort(key=lambda p:p[0][0][0])
    if len(loops)!=2 or not loops[0][0][0][1]<0<loops[1][0][0][0]:
        raise ValueError('Native skin apertures not found; this does not prove an expected eye size.')
    return loops

def uv_bary(p,a,b,c):
    x,y=p;ax,ay=a;bx,by=b;cx,cy=c
    den=(by-cy)*(ax-cx)+(cx-bx)*(ay-cy)
    if abs(den)<1e-12:return None
    uu=((by-cy)*(x-cx)+(cx-bx)*(y-cy))/den
    vv=((cy-ay)*(x-cx)+(ax-cx)*(y-cy))/den
    return (uu,vv,1-uu-vv)

def pupil_worlds(m,role,v,uvmap):
    uv=m.uv_layers.active.data
    p=[]
    for side,uvxy in uvmap.items():
        candidates=[]
        for t in m.loop_triangles:
            if role[m.polygons[t.polygon_index].material_index]!='EyeIris':continue
            p0,p1,p2=[v[i]for i in t.vertices]
            if (p0[0]+p1[0]+p2[0])*side<=0:continue
            w=uv_bary(uvxy,*[tuple(uv[i].uv)for i in t.loops])
            if not w or min(w)<-.00001:continue
            x=tuple(sum(a[j]*b for a,b in zip((p0,p1,p2),w))for j in range(3))
            candidates.append(x)
        if not candidates:raise ValueError('Stated pupil anchor UV is absent from actual iris mesh '+str(uvxy))
        p.append({'world_x_side':side, 'pupil_atlas_uv':uvxy,'world_projection_center_xyz_m':max(candidates,key=lambda x:x[1])})
    return sorted(p,key=lambda q:q['world_x_side'])

def measure_neutral(bpy,uvmap):
    q,m,role,v=slots_and_data(bpy)
    try:
        loops=aperture_loops(m,role,v);pup=pupil_worlds(m,role,v,uvmap)
        section=split_cast([('skin',v,triangle_geometry(m,role))],CHEEK_Z_M,lambda v:v[2])
        s=[xyz for _,xyz in section if xyz[1]>=CHEEK_FORWARD_Y_MIN_M]
        backup=[xyz for _,xyz in section if xyz[1]>=CHEEK_AUDIT_ALTERNATIVE_Y_M]
        bb=bbox(s); backup_width=bbox(backup)[0][1]-bbox(backup)[0][0]
        lm=[(z[0][0],z[0][1],z[2][0],z[2][1])for z,ids in loops]
        ratio=aperture_ratios(*lm,pup[1]['world_projection_center_xyz_m'][0]-pup[0]['world_projection_center_xyz_m'][0],bb[0][1]-bb[0][0])
        return {'ratios':ratio,'actual_eye_aperture_skin_vertex_indices':[ids for z,ids in loops],
          'eye_aperture_bboxes_world_xyz_m':[z for z,ids in loops], 'pupil_anchors':pup,
          'cheek_plane_m':{'z':CHEEK_Z_M,'minimum_y':CHEEK_FORWARD_Y_MIN_M},
          'cheek_slice_bbox_world_m':bb,'conservative_visible_cheek_cut_y_ge_25mm_width_m':backup_width}
    finally:q.to_mesh_clear()

def alpha_maps(m,role):
    import numpy as np
    out={}
    for i,ma in enumerate(m.materials):
        key=role[i]
        if key not in {'EyeIris','EyeHighlight','EyeWhite','FaceBrow','FaceEyelash','FaceEyeline','FaceMouth'} or not ma.use_nodes:continue
        nodes=[n for n in ma.node_tree.nodes if n.type=='TEX_IMAGE' and n.image]
        if not nodes:continue
        node=nodes[0]
        img=node.image;w,h=img.size
        # Alpha is independent of Blender colour management; the memory read
        # copies the actual packed source tile. Hair is deliberately not an occluder.
        data=np.empty(w*h*4,dtype=np.float32);img.pixels.foreach_get(data)
        a=data.reshape(h,w,4)[:,:,3].copy()
        out[i]=(a,w,h,node.extension,node.interpolation)
    return out

def alpha_at(info,uv):
    if info is None:return 1.
    a,w,h,ext,interp=info
    x,y=uv
    if ext=='REPEAT':x%=1.;y%=1.
    else:x=min(1,max(0,x));y=min(1,max(0,y))
    x=x*w-.5;y=y*h-.5
    i=int(math.floor(x));j=int(math.floor(y));u=x-i;v=y-j
    if interp=='Closest':
        return float(a[min(h-1,max(0,round(y))),min(w-1,max(0,round(x)))])
    i1=min(max(i,0),w-1);i2=min(max(i+1,0),w-1)
    j1=min(max(j,0),h-1);j2=min(max(j+1,0),h-1)
    return float((1-v)*((1-u)*a[j1,i1]+u*a[j1,i2])+v*((1-u)*a[j2,i1]+u*a[j2,i2]))

def sample_eye_visibility(bpy,angles,texture_maps=None,pitch=LID_TEST_WORLDPITCH_M):
    from mathutils import Vector
    from mathutils.bvhtree import BVHTree
    q,m,ro,v=slots_and_data(bpy)
    try:
        if texture_maps is None:texture_maps=alpha_maps(m,ro)
        triangles=[tuple(t.vertices)for t in m.loop_triangles]; mats=[m.polygons[t.polygon_index].material_index for t in m.loop_triangles]
        uv=m.uv_layers.active.data
        uvtris=[tuple(tuple(uv[i].uv)for i in t.loops)for t in m.loop_triangles]
        verts=[Vector(pt)for pt in v]
        tree=BVHTree.FromPolygons(verts,triangles,all_triangles=True)
        back=[bool(x.use_backface_culling)for x in m.materials]
        face_verts_indices={i for j,t in enumerate(triangles) if ro[mats[j]] in ('EyeIris','EyeWhite') for i in t}
        box_eye=[verts[i]for i in face_verts_indices if 1.403<=verts[i].z<=1.495]
        audit={}
        for angle in angles:
            th=math.radians(angle);n=Vector((math.sin(th),math.cos(th),0))
            hv=Vector((-n.y,n.x,0));front=-n
            lx=min(p.dot(hv)for p in box_eye)-.003; rx=max(p.dot(hv)for p in box_eye)+.003
            bottom=1.408;top=1.475
            visible=Counter();by_side=defaultdict(Counter);samples=[];loops=0;near_thin_alpha=Counter()
            for iz in range(math.ceil((top-bottom)/pitch)+1):
                z=bottom+iz*pitch
                for iu in range(math.ceil((rx-lx)/pitch)+1):
                    u=lx+iu*pitch
                    location=n*3+hv*u+Vector((0.,0.,z));loops+=1
                    for _ in range(12):
                        touch,normal,t,dd=tree.ray_cast(location,front,7.)
                        if touch is None:break
                        mid=mats[t];group=ro[mid]
                        if back[mid] and normal.dot(front)>0:
                            location=touch+front*5.e-6;continue
                        al=1.
                        if mid in texture_maps:
                            a,b,c=(verts[i]for i in triangles[t])
                            u0=b-a;v0=c-a;k=touch-a
                            d00=u0.dot(u0);d01=u0.dot(v0);d11=v0.dot(v0);d20=k.dot(u0);d21=k.dot(v0)
                            z0=d00*d11-d01*d01
                            if z0>1.e-16:
                                b1=(d11*d20-d01*d21)/z0
                                b2=(d00*d21-d01*d20)/z0
                                w=(1-b1-b2,b1,b2)
                                uvxy=tuple(sum(ww*p[i]for ww,p in zip(w,uvtris[t]))for i in (0,1))
                                al=alpha_at(texture_maps[mid],uvxy)
                        if al<.5:
                            if .08<=al<.5 and group in ('EyeIris','EyeHighlight','EyeWhite'):
                                near_thin_alpha[group]+=1
                            location=touch+front*5.e-6;continue
                        visible[group]+=1
                        by_side['negative_x' if touch.x<0 else 'positive_x'][group]+=1
                        if group in ('EyeIris','EyeWhite','EyeHighlight') and len(samples)<12:
                            samples.append([group,[round(float(x),6)for x in touch],round(al,4)])
                        break
            audit[str(angle)]={'sampled_rays':loops,'first_opaque_surfaces':dict(visible),
                   'per_eye_side_first_opaque_surfaces':dict(by_side),
                   'partial_alpha_eye_surface_before_opaque_lid_diagnostics':dict(near_thin_alpha),
                   'first_12_eye_surface_hits':samples}
        return audit
    finally:q.to_mesh_clear()

def main():
    import bpy
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument('--out',type=Path,required=True)
    p.add_argument('--baseline',type=Path,help='Prior neutral geometry report for aperture increase comparison.')
    p.add_argument('--pupil-uv',type=Path,help='Actual authored pupil centres as JSON keys "-1" and "1".')
    p.add_argument('--angles',default=','.join(str(x)for x in YAW_DEG))
    p.add_argument('--pitch-mm',type=float,default=1000*LID_TEST_WORLDPITCH_M,help='Physical front-grid separation, .16–1.2mm.')
    a=p.parse_args(sys.argv[sys.argv.index('--')+1:])
    angles=[int(x)for x in a.angles.split(',')]
    if not .16<=a.pitch_mm<=1.2 or len(set(angles))!=len(angles) or any(not -82<=x<=82 for x in angles):
        raise ValueError('Unsafe or nonliteral test grid.')
    source=Path(bpy.data.filepath);hs=sha(source)
    bpy.context.scene.frame_set(1);bpy.context.view_layer.update()
    uv=IRIS_DEFAULT_UV if a.pupil_uv is None else {int(k):v for k,v in json.loads(a.pupil_uv.read_text()).items()};assert set(uv)=={-1,1}
    set_expression(bpy,{})
    result={'source_blend_sha256':hs,'frame':1,
        'method':'Visible rays through actual Blender Face RGBA alpha via UV; physical aperture uses original 24-point skin boundary of each eye; cheek is locked world section, no hair can hide a leaked iris.',
        'pupil_method':'UV atlas pupil-derived centers projected through actual triangular iris geometry. Supply true authored UVs if center is moved from standard paired islands.',
        'raster_orthographic_world_pitch_mm':a.pitch_mm,'angles_from_front_degrees':angles,
        'alpha_cutoff_for_first_visible_surface':.5, 'neutral':measure_neutral(bpy,uv),
        'native_closure_masks':{}}
    z,m,k,v=slots_and_data(bpy)
    try:maps=alpha_maps(m,k)
    finally:z.to_mesh_clear()
    for name,keys in (('natural',{}),('complete_close',{'Fcl_EYE_Close':1.0}),('closed_joy',{'Fcl_EYE_Joy':1.0})):
        set_expression(bpy,keys)
        current=sample_eye_visibility(bpy,[0]if name=='natural'else angles,maps,pitch=.001*a.pitch_mm)
        iris=sum(x['first_opaque_surfaces'].get('EyeIris',0)for x in current.values())
        sclera=sum(x['first_opaque_surfaces'].get('EyeWhite',0)for x in current.values())
        result['native_closure_masks'][name]={'active_native_keys':keys,'metrics_per_angle':current,
         'visible_total_iris_rays':iris,'visible_total_sclera_rays':sclera}
        print('GATE3_EYE_VISIBLE',name,iris,sclera,flush=True)
    if a.baseline:
        d=json.loads(a.baseline.read_text()); r=d['neutral']['ratios'];n=result['neutral']['ratios']
        result['direct_prior_gate2_aperture_geometry_differences_percent']={'prior_asset_sha256':d['source_blend_sha256'],
          'width_each':[(x/y-1)*100 for x,y in zip(n['eye_width_each_mm'],r['eye_width_each_mm'])],
          'height_each':[(x/y-1)*100 for x,y in zip(n['eye_height_each_mm'],r['eye_height_each_mm'])],
          'effective_linear_diameter_each':[(math.sqrt(x*z/(y*w))-1)*100 for x,y,z,w in zip(n['eye_width_each_mm'],r['eye_width_each_mm'],
                                     n['eye_height_each_mm'],r['eye_height_each_mm'])]}
    a.out.parent.mkdir(parents=True,exist_ok=True);a.out.write_text(json.dumps(result,indent=2)+'\n')
    print('GATE3_RATIOS',json.dumps(result['neutral']['ratios']),flush=True)

if __name__=='__main__':main()
