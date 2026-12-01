"""V7 body/costume protection inherited from signed V6 Stage4A; no procedural body dance."""
from __future__ import annotations
import bisect, hashlib, math, re, struct
from array import array
from mathutils import Vector
class Numeric:
    @staticmethod
    def s(x):
        x=max(0.,min(1.,x))
        return x*x*(3.-2.*x)
    @staticmethod
    def mix(x,y,u):return x+(y-x)*u
ch=Numeric()


V=Vector
HAIR_BINS={'I | deep cool underwash','II | waterfall main','II | raised wave crest','III | rounded pinna bridge',
           'III | high pony overpass','III | free filigree'}

def world_rest_digest(o):
    m=o.data;h=hashlib.sha256()
    pos=array('f',[0.]*len(m.vertices)*3);m.vertices.foreach_get('co',pos);h.update(pos)
    for ff in m.polygons:
        h.update(array('I',(ff.material_index,*ff.vertices)))
    for k in m.shape_keys.key_blocks if m.shape_keys else ():
        h.update(k.name.encode());k.data.foreach_get('co',pos);h.update(pos)
    return h.hexdigest()

def current(v,o):
    return {o.vertex_groups[x.group].name:x.weight for x in v.groups if x.weight>1e-8}

def put(o,v,values):
    old=current(v,o)
    vtx=[v.index]
    for n in old:
        if n not in values or values[n]<1e-7:o.vertex_groups[n].remove(vtx)
    for n,w in values.items():
        if w<1e-7:continue
        g=o.vertex_groups.get(n)
        if g is None:g=o.vertex_groups.new(name=n)
        g.add(vtx,w,'REPLACE')

def renorm(x):
    t=sum(x.values())
    return {n:w/t for n,w in x.items()if w>1e-7}

def hair_reweight(o):
    mw=o.matrix_world;count=0;n='J_Bip_C_Head'
    for v in o.data.vertices:
        z=(mw@v.co).z
        if z>=1.448:continue
        m=current(v,o);w0=m.get(n,0.)
        sub=[k for k in m if re.fullmatch(r'J_Sec_Hair\d+_(?:09|10|11|12|13|14)',k)]
        sw=sum(m[k]for k in sub)
        if not sub or sw<1e-7:continue
        amount=ch.s((1.448-z)/.215)*.955
        if any(t in o.name for t in ('rounded pinna bridge 1','high pony overpass 08')):
            amount=max(amount,.985*ch.s((1.426-z)/.066))
        moved=w0*amount;m[n]=w0-moved
        for k in sub:m[k]+=moved*(m[k]/sw)
        put(o,v,renorm(m));count+=1
    return count

def skirt_direction(k):
    s=1 if '_R_'in k else -1
    if 'Front'in k:return V((s*.54,.83,0.)).normalized()
    if 'Back'in k:return V((s*.54,-.83,0.)).normalized()
    return V((s,0.,0.))

def skirt_reweight(o,rig):
    count=0
    names=[n for n in rig.skirt if '_end_'in n]
    for v in o.data.vertices:
        p=o.matrix_world@v.co
        if p.z>=.895:continue
        base=ch.s((.888-p.z)/.177)
        # The next-to-top pleat row needs a little more rail compliance when
        # the raised thigh actually pushes a front panel (strongest F388).
        # Top facing stays rigid. This is an angular front fabric sector, not
        # a one-frame bump, and does not alter rest vertices.
        base+=.31*ch.s((p.y-.025)/.052)*ch.s((.895-p.z)/.070)*(1.-base)
        base+=.21*ch.s((p.y-.085)/.046)*ch.s((.898-p.z)/.052)*(1.-base)
        if base<.00001:continue
        w0=min(.88,base*.90)
        d=V((p.x,p.y+.004,0.))
        if d.length<.055:continue
        d.normalize()
        weights=sorted(((max(0.,d.dot(skirt_direction(k)))**4,k)for k in names),reverse=True)[:2]
        total=sum(x for x,_ in weights)
        assert total>.20
        points={k:w0*a/total for a,k in weights}
        points['J_Bip_C_Hips']=1.-w0
        put(o,v,points);count+=1
    return count

def lookup(xs,ys,z):
    k=bisect.bisect_left(xs,z)
    if k==0:return ys[0]
    if k==len(xs):return ys[-1]
    a,b=xs[k-1],xs[k]
    return ch.mix(ys[k-1],ys[k],(z-a)/(b-a))

def knee_interior(scene):
    # Round 26.5 F274. Disclose every source index, and change only skin
    # physically below the opaque over-knee opening. Socks/heels themselves
    # keep the signed geometry, color and shoe mesh exactly.
    body=scene.objects['Body'];changed={}
    for side in 'LR':
        so=scene.objects['Step 2A second skin over-knee '+side]
        leg,shin=[f'J_Bip_{side}_{b}'for b in ('UpperLeg','LowerLeg')]
        zmap={}
        for v in so.data.vertices:
            p=so.matrix_world@v.co;m=current(v,so)
            zmap.setdefault(round(p.z,5),[]).append(m.get(shin,0.))
        zs=sorted(zmap);ws=[sum(zmap[x])/len(zmap[x])for x in zs]
        x=.078 if side=='R'else -.078
        indices=[]
        for v in body.data.vertices:
            p=body.matrix_world@v.co
            if p.x*x<=0:continue
            if .086<p.z<.119 and abs(p.x-x)<.024 and p.y<-.055:
                e=ch.s((p.z-.086)/.010)*ch.s((.119-p.z)/.011)*ch.s((-.055-p.y)/.006)
                if e>1e-6:
                    v.co=body.matrix_world.inverted()@(p+V((0,.0052*e,0)))
                    indices.append((v.index,round(.0052*e,8),'heelward internal overlap relief'))
                continue
            if not .354<p.z<.591:continue
            wp=current(v,body);sw=wp.get(leg,0.)+wp.get(shin,0.)
            if sw<.93:continue
            t=ch.s((p.z-.353)/.061)*ch.s((.592-p.z)/.013)
            s=ch.mix(wp.get(shin,0)/sw,lookup(zs,ws,p.z),t)
            keep={k:q for k,q in wp.items()if k not in (leg,shin)}
            keep.update({leg:(1.-s)*sw,shin:s*sw})
            put(body,v,renorm(keep))
            # Clearance is the short horizontal distance from the shell's
            # rest centroid toward the enclosed shin; zero on exposed thighs.
            a=V((p.x-x,p.y-lookup((.354,.44,.50,.56,.591),(-.041,-.026,-.012,-.006,-.005),p.z),0.))
            d=min(.0190,t*.0190,a.length*.43)
            if d>1e-6:v.co=body.matrix_world.inverted()@(p-d*a.normalized())
            indices.append((v.index,round(d,8),round(s,8)))
        changed[side]={'modifications':indices,'sock_frozen_top_z_m':zs[-1],
            'hidden_body_scope_z_m':[[.086,.119],[.354,.591]]}
    body.data.update()
    return changed

def bow_reweight(o):
    head='J_Bip_C_Head';bone='J_Sec_Hair1_19';changed=0
    for v in o.data.vertices:
        w=o.matrix_world@v.co
        if 'ribbon'in o.name:a=.83*ch.s((1.54-w.z)/.058)
        else:a=.69*ch.s((abs(w.y+.049)-.008)/.032)
        if a>1e-7:
            put(o,v,{head:1.-a,bone:a});changed+=1
    return changed

def hidden_thigh_lining_extension(o):
    # Raw Gate 3 thighs ended at Z=.696; the newly moving skirt could reveal
    # the existing cut seam from inside. Extend only the last concealed rows,
    # as a physically continuous leg surface above the visible thigh.
    mi=o.matrix_world.inverted();hits=[]
    for v in o.data.vertices:
        p=o.matrix_world@v.co
        if not (.655<p.z<.701 and .022<abs(p.x)<.168):continue
        weights=current(v,o)
        if sum(w for k,w in weights.items() if k.endswith('_UpperLeg'))<.94:continue
        a=ch.s((p.z-.656)/.037)
        if a<1e-6:continue
        d=.046*a
        v.co=mi@(p+V((0,0,d)))
        hits.append((v.index,round(d,8)))
    o.data.update()
    return hits

def corrective_skins(scene,skeleton):
    audit={'hair_lower_skin_vertex_counts':{},'skirt_skinned_vertex_counts':{},
           'bow_weighted_tips_vertex_counts':{},'knee_interior':knee_interior(scene)}
    audit['concealed_upper_thigh_extension']={o: hidden_thigh_lining_extension(scene.objects[o]) for o in
                   ('Body','Step 2A exposed neck, hands and legs warm hull')}
    for o in scene.objects:
        if o.type!='MESH':continue
        if o.name.startswith('V6 ')and any(n in o.name for n in HAIR_BINS):
            c=hair_reweight(o)
            if c:audit['hair_lower_skin_vertex_counts'][o.name]=c
        elif o.name.startswith(('V5 satin bow loop','V5 silk bow ribbon')):
            c=bow_reweight(o)
            if c:audit['bow_weighted_tips_vertex_counts'][o.name]=c
        elif any(n in o.name for n in ('crisp sixteen knife pleats','softly scalloped ivory underskirt','split-gold skirt rail')):
            c=skirt_reweight(o,skeleton)
            if c:audit['skirt_skinned_vertex_counts'][o.name]=c
    return audit

def stress_knee_keys(scene,positions):
    """Secondary hidden skin only. Original stocking, rim and outside thigh untouched."""
    import numpy as np
    body=scene.objects['Body'];k=body.shape_key_add(name='Basis',from_mix=False) if not body.data.shape_keys else body.data.shape_keys.key_blocks[0]
    mask={}
    z_v=(.353,.452,.515,.557,.592)
    for side,sg in (('L',-1),('R',1)):
        name='V7 hidden high-flex sock interior '+side
        kk=body.shape_key_add(name=name,from_mix=False)
        aa=[positions[f'J_Bip_{side}_{n}']for n in ('UpperLeg','LowerLeg','Foot')]
        aa0=aa[1]-aa[0];aa1=aa[2]-aa[1]
        cosine=(aa0*aa1).sum(axis=1)/(np.linalg.norm(aa0,axis=1)*np.linalg.norm(aa1,axis=1))
        flex=np.degrees(np.arccos(np.clip(cosine,-1,1)))
        w=np.asarray([ch.s((u-40.)/53.)for u in flex])
        mi=body.matrix_world.inverted();changed=[]
        for v in body.data.vertices:
            p=body.matrix_world@v.co
            if not (.352<p.z<.592 and .022<sg*p.x<.153):continue
            wp=current(v,body)
            if sum(w for n,w in wp.items()if n.startswith('J_Bip_'+side+'_') and n.endswith(('UpperLeg','LowerLeg')))<.90:continue
            cx=.0774*sg
            cy=lookup(z_v,(-.024,-.023,-.009,-.007,-.004),p.z)
            d=V((p.x-cx,p.y-cy,0))
            # Higher fold follows the interior knee hinge, not body
            # silhouette. There is no retraction above the frozen sock edge.
            blend=ch.s((p.z-.351)/.051)*ch.s((.5922-p.z)/.011)
            goal=d*(.76*blend)
            # A rare deep fold puts the upper invisible posterior rim near
            # the lower calf. This measured 0.567–0.589m strip stays below
            # the unchanged 0.59222m open edge at every neutral sample.
            rim=ch.s((p.z-.552)/.014)*ch.s((.59217-p.z)/.0016)*ch.s((-.015-p.y)/.012)
            if rim>1.e-6:
                a=d*(.94*rim)
                if a.length>goal.length:goal=a
                goal.y-=rim*.021
            if goal.length<1e-5:continue
            kk.data[v.index].co=mi@(p-goal)
            changed.append((v.index,round(goal.length,7)))
        if not changed:raise ValueError((side,'body was not scoped'))
        mask[name]={'weights':w,'visible_reference_stocking_top_m':.59222,'rest_z_bounds_m':[.352,.592],
                    'true_max_flex_degrees':float(flex.max()),'actuation_from_source_knee_dofs':True,
                    'local_vertex_indices_and_magnitude_m':changed}
    return body,mask
