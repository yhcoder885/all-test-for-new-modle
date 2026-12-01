"""Close native skin rims geometrically and seat the eyeballs behind the closed lids only."""
from collections import Counter, defaultdict
import numpy as np

CLOSE_KEYS={'Fcl_EYE_Close':(-1,1),'Fcl_EYE_Close_R':(1,),'Fcl_EYE_Close_L':(-1,),
            'Fcl_EYE_Joy':(-1,1),'Fcl_EYE_Joy_R':(1,),'Fcl_EYE_Joy_L':(-1,)}

def step(v):
    v=max(0.,min(1.,v));return v*v*(3.-2.*v)

def native_rims(mesh,base):
    links=Counter(tuple(sorted(e))for p in mesh.polygons if p.material_index==3 for e in p.edge_keys)
    adj=defaultdict(set)
    for (p,q),n in links.items():
        if n==1:adj[p].add(q);adj[q].add(p)
    components=[]
    todo=set(adj)
    while todo:
        q=[min(todo)];vs=set()
        while q:
            p=q.pop()
            if p in todo: todo.remove(p);vs.add(p);q.extend(adj[p]&todo)
        if len(vs)!=24:continue
        pts=base[list(vs)]
        if pts[:,1].min()<.025 or not 1.39<pts[:,2].min()<pts[:,2].max()<1.49:continue
        assert all(len(adj[p])==2 for p in vs)
        # Two native chains of the same rim between the anatomic inner and outer corner.
        inner=min(vs,key=lambda p:abs(base[p,0]));outer=max(vs,key=lambda p:abs(base[p,0]))
        groups=[]
        for child in sorted(adj[inner]):
            chain=[inner,child]
            while chain[-1]!=outer:
                chain.append(next(p for p in adj[chain[-1]] if p!=chain[-2]))
            groups.append(chain)
        upper,lower=sorted(groups,key=lambda a:float(np.mean(base[a,2])),reverse=True)
        components.append((int(np.sign(pts[:,0].mean())),upper,lower))
    if sorted(x[0]for x in components)!=[-1,1]:raise ValueError('Expected two signed 24-index native eyelid rims')
    return components

def repair(face,sil):
    mesh=face.data;keys=mesh.shape_keys.key_blocks;neutral=keys['Basis']
    base=np.array([tuple(v.co)for v in neutral.data]);inv=face.matrix_world.inverted()
    if max(abs((face.matrix_world@p.co).z-p.co.z)for p in neutral.data)>1e-6:
        raise ValueError('Expected native face coordinates')
    role_by=defaultdict(set)
    for poly in mesh.polygons:
        for p in poly.vertices:role_by[p].add(poly.material_index)
    ocular={i for i,v in role_by.items() if v and v<={1,2,4}}
    chains=native_rims(mesh,base)
    rows=[]
    for key,allowed in CLOSE_KEYS.items():
        k=keys[key];joy='Joy' in key;old=np.array([tuple(v.co)for v in k.data])
        for side in allowed:
            # Actual morph seating under the closed skin. No UV, visibility,
            # opacity or shader changes are made by this function.
            for i in sorted(ocular):
                x,y,z=base[i]
                if x*side<=0:continue
                p=k.data[i].co
                if joy:
                    inner=1.-step((abs(x)-.030)/.013)
                    depth=.0027+.0034*inner+(.0028 if role_by[i]=={4} else 0.)
                    collect=.056+.020*inner
                else:
                    rim=step((abs(x)-.053)/.011)
                    corner=1.-step((abs(abs(x)-.038)-.003)/.010)
                    depth=.0059+.0010*rim+(.0022*corner if key=='Fcl_EYE_Close' else 0.)
                    collect=.101+.014*rim
                    if key=='Fcl_EYE_Close':
                        depth+=.0032
                        collect+=.018
                p.y-=depth
                p.x=(1.-collect)*p.x+(side*.043)*collect
            for sig,upper,lower in chains:
                if sig!=side:continue
                if key=='Fcl_EYE_Close' or joy:
                    # In the source closed poses the canthal tip retreats
                    # laterally. Oblique rays can enter through that side
                    # behind the bridge even when the front rims overlap.
                    # Bring that *skin geometry* inward around the relaxed
                    # nose-side corner so the two covered chains overlap at
                    # the actual ray's closest depth, not merely in Z.
                    center=.0264 if joy else .0280
                    amp=.00216 if joy else .00240
                    for vi in sorted(set(upper+lower)):
                        p=k.data[vi].co
                        phi=1.-step((abs(p.x)-center)/.010)
                        p.x-=side*amp*phi
                        p.y+=.00034*phi
                for sign,chain in [(-1,upper),(1,lower)]:
                    for i in chain[1:-1]:   # shared physical turnarounds stay attached
                        p=k.data[i].co
                        ax=abs(p.x)
                        inner=1.-step((ax-(.0275 if joy else .0305))/(.009 if joy else .015))
                        outer=step((ax-.051)/.011)
                        # Central native closed lids already overlap. Only the
                        # tips need a narrow geometric seal (nonzero margins).
                        change=inner if joy else max(inner,outer)
                        amp=(.00112 if joy else .00098) if sign<0 else (.00071 if joy else .00049)
                        reserve=0. if joy else .00046*outer*step((ax-.054)/.007)
                        if key=='Fcl_EYE_Close':
                            reserve+=.00072*(1.-step((abs(ax-.0375)-.003)/.008))
                        p.z+=sign*(amp*change+reserve)
                        p.y+=.00034*change
                if key=='Fcl_EYE_Close' or joy:
                    # The lower skin meets the upper lid at the same axial X,
                    # not just on top of it in a head-on image. Maintain a
                    # shallow true overlap margin without disturbing the lash.
                    under=sorted((abs(k.data[q].co.x),k.data[q].co.y,k.data[q].co.z)for q in lower)
                    ux,uy,uz=map(np.asarray,zip(*under))
                    for vi in upper[1:-1]:
                        p=k.data[vi].co
                        x=abs(p.x)
                        if not ux[0]+.00045<x<ux[-1]-.00042:continue
                        z_target=float(np.interp(x,ux,uz))-(.00055 if joy else .00079)
                        p.z=min(p.z,z_target)
                        inner_depth=float(np.interp(x,ux,uy))+.00031
                        p.y+=min(.00046 if joy else .00072,max(0.,inner_depth-p.y))
        new=np.array([tuple(v.co)for v in k.data]);delta=new-old;ids=np.flatnonzero(np.max(np.abs(delta),axis=1)>0)
        rows.append({'native_key':key,'anatomical_sides_world_sign':allowed,'changed_positions':len(ids),
          'max_delta_m':float(np.linalg.norm(delta,axis=1).max()),
          'vertex_changes':[{'vertex':int(i),'material_slots':sorted(role_by[i]),'basis_xyz_m':base[i].tolist(),
                             'delta_xyz_m':delta[i].tolist()} for i in ids]})
    liner=[]
    # A legacy silhouette shell intersects its own skin near the mouth in
    # the signed neutral frame. Seat only these front-shell verts below the
    # face: the structural chin/external cheek and their edges are untouched.
    for vert in sil.data.vertices:
        x,y,z=vert.co
        px=abs(x)
        if y<.047:continue
        f=1-step((abs(px-.0142)-.00295)/.0063)
        f*=1-step((abs(z-1.384)-.00225)/.0064)
        # At the lower lash this front-only inner shell can form stair dots.
        g=step((px-.025)/.007)*(1-step((px-.058)/.008))
        g*=1-step((abs(z-1.4264)-.0032)/.0051)
        retraction=max(f*.0054,g*.0033)
        if retraction>1e-7:
            orig=list(vert.co);vert.co.y-=retraction
            liner.append({'index':vert.index,'signed_xyz_m':orig,'final_xyz_m':list(vert.co)})
    sil.data.update();mesh.update()
    return {'existing_native_keys_only':rows,'no_closure_via_hidden_keys_alpha_or_blend_visibility':True,
       'unchanged_rim_geometry_in_Basis':True,'legacy_face_silhouette_front_shell_local_vertices':liner,
       'native_rim_chains':[{ 'world_x_sign':s,'upper':u,'lower':d}for s,u,d in chains]}
