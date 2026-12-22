#!/usr/bin/env python3
"""Stage67: Quaternius Universal Base Superhero Female (CC0) body, no armor,
blue dress only, JustNerro head + current hands kept, Danny skeleton.
Staged only, nothing PS3. Credit Quaternius CC0, JustNerro CC-BY head."""
import json,math,os,sys,hashlib
sys.path.insert(0,os.path.expanduser('~/workspace/manhunt2-saber-20261220/model-swap'))
sys.path.insert(0,os.path.expanduser('~/workspace/manhunt2-stage59-20261221'))
sys.path.insert(0,os.path.expanduser('~/workspace/manhunt2-quaternius-20261221'))
import danny_parse as d, stage59_core as c, geometry_writer as gw
from build_qbody import transform
W=os.path.expanduser('~/workspace/manhunt2-quaternius-20261221')
QUAD={'cloth':(2,34,30,62),'skin':(22,2,30,30),'navy':(34,2,62,30),'gold':(2,62,30,63)}
def uvq(q,u,v):
    x0,y0,x1,y1=QUAD[q];return (round(x0+(x1-x0)*min(1,max(0,u))),round(y0+(y1-y0)*min(1,max(0,v))))

def make_mesh(ratio):
    verts,faces,infl,region=transform(ratio)
    mesh=[]
    for (dep,up,lat),inf,reg in zip(verts,infl,region):
        if 'foot' in reg or 'ball' in reg: q='navy'
        elif 'thigh' in reg or 'calf' in reg or 'neck' in reg or 'Head' in reg: q='skin'
        else: q='cloth'
        mesh.append({'pos':(dep,up,lat),'uv_raw':uvq(q,.5,.5 if q in('skin','navy') else up/1.6),
                     'infl':inf,'slots':set()})  # slots filled per-container
    faces=[list(f) for f in faces]
    # skirt (dress, no armor) + gold hem + gold collar band
    def ring(up,rlat,rdep,q,weights_fn,seg=24):
        ids=[]
        for i in range(seg):
            a=2*math.pi*i/seg;dep=rdep*math.cos(a);lat=rlat*math.sin(a)
            mesh.append({'pos':(dep,up,lat),'uv_raw':uvq(q,i/seg,up/1.6),
                         'infl':weights_fn(lat,dep),'slots':set()});ids.append(len(mesh)-1)
        return ids
    def skirt_w(lat,dep):
        side=1023 if lat<0 else 1077
        return [(1045,.65),(side,.35)]
    rings=[ring(1.08,.175,.125,'cloth',lambda la,de:[(1045,.5),(1094,.5)]),
           ring(.94,.215,.155,'cloth',skirt_w),ring(.80,.25,.18,'cloth',skirt_w),
           ring(.68,.275,.195,'cloth',skirt_w),ring(.645,.28,.20,'gold',skirt_w)]
    for r in range(len(rings)-1):
        for i in range(24):
            j=(i+1)%24;a,b,cc,dd=rings[r][i],rings[r][j],rings[r+1][j],rings[r+1][i]
            faces.append([a,dd,cc]);faces.append([a,cc,b])
    # collar gold band
    cr=[ring(1.44,.085,.065,'gold',lambda la,de:[(1096,.6),(1040,.4)],seg=16),
        ring(1.50,.07,.055,'gold',lambda la,de:[(1040,.7),(1096,.3)],seg=16)]
    for i in range(16):
        j=(i+1)%16;a,b,cc,dd=cr[0][i],cr[0][j],cr[1][j],cr[1][i]
        faces.append([a,dd,cc]);faces.append([a,cc,b])
    c.smooth_normals(mesh,faces)
    return mesh,faces

_BATCH_CACHE={}
def relaxed_batches(mesh,faces):
    key=id(mesh)
    if key in _BATCH_CACHE:return _BATCH_CACHE[key]
    # weld verts by pos, average infl
    weld={};verts=[];remap=[]
    for v in mesh:
        k=tuple(round(x,4) for x in v['pos'])
        if k not in weld:
            weld[k]=len(verts);verts.append({'pos':v['pos'],'uv_raw':v['uv_raw'],'normal':v['normal'],'infl':list(v['infl'])})
        remap.append(weld[k])
    wfaces=[]
    seen=set()
    for f in faces:
        wf=tuple(remap[i] for i in f)
        if len(set(wf))==3 and wf not in seen:seen.add(wf);wfaces.append(list(wf))
    # quantize infl: drop <0.2, round to .25
    for v in verts:
        inf=[(b,round(w*4)/4) for b,w in v['infl'] if w>=0.2] or [max(v['infl'],key=lambda t:t[1])]
        s=sum(w for _,w in inf);v['infl']=[(b,w/s) for b,w in inf]
        v['slots']={b for b,_ in inf}
    def gname(b):
        if b in (1003,1039,1020,1021):return 'armL'
        if b in (1057,1093,1074,1075):return 'armR'
        if b in (1023,1002,1019,1024):return 'legL'
        if b in (1077,1056,1073,1078):return 'legR'
        return 'torso'
    groups={}
    for f in wfaces:
        gs=[gname(max(verts[i]['infl'],key=lambda t:t[1])[0]) for i in f]
        groups.setdefault(max(set(gs),key=gs.count),[]).append(f)
    batches=[];cost=0
    for g,gfaces in groups.items():
        # stripify with slots=bone ids; seam relax
        cst,_,gb=c.stripify(verts,gfaces,tries=8,seam_relax=True)
        batches.extend(gb);cost+=cst
        print('  group',g,'faces',len(gfaces),'stripverts',cst,'batches',len(gb),flush=True)
    _BATCH_CACHE[key]=(verts,batches,cost)
    return verts,batches,cost

def new_parts(mesh,faces,slot_of,bod_mat,desc,scale,trans,perm):
    wverts,batches,cost=relaxed_batches(mesh,faces)
    vs=[]
    for v in wverts:
        inf=[(slot_of[b],w) for b,w in v['infl'] if b in slot_of] or [(slot_of.get(1045,2),1.0)]
        s=sum(w for _,w in inf);inf=[(x,w/s) for x,w in inf]
        vs.append({'pos':v['pos'],'uv_raw':v['uv_raw'],'normal':v['normal'],'infl':inf,'slots':{x for x,_ in inf}})
    # group batches into parts with <=8 slot union
    parts=[]
    for b in batches:
        slots=set()
        for i in b:slots|=vs[i]['slots']
        placed=False
        for p in parts:
            if len(p['slots']|slots)<=8 and len(p['batches'])<24:
                p['batches'].append(b);p['slots']|=slots;placed=True;break
        if not placed:parts.append({'batches':[b],'slots':set(slots)})
    out=[]
    for p in parts:
        enc=[[c.encode_vert(vs[i],scale,trans,perm) for i in b] for b in p['batches']]
        out.append({'material':bod_mat,'uv_scale':(2.0,2.0),'batches':enc,'descriptor':desc})
    return out,cost

def edit_dff(data,label,mesh,faces):
    packed=data[:4]==b'Z2HM';raw=c.unpack(data)
    entries=d.parse_model(d.PMLC(raw));targets=[]
    for ei,e in enumerate(entries):
        mats=[m['name'] for o in e['objects'] for m in o['materials']]
        if not any('player_' in x for x in mats):continue
        if any('Photo' in x for x in mats):continue
        for oi,o in enumerate(e['objects']):
            names=[m['name'] for m in o['materials']]
            if o['geometry'] and any('player_' in x for x in names) and len(o['geometry']['parts'])>3:
                targets.append((ei,oi))
    stats={'label':label,'targets':targets,'objects':[]}
    for ei,oi in targets:
        entries=d.parse_model(d.PMLC(raw));e=entries[ei];o=e['objects'][oi]
        names=[m['name'] for m in o['materials']];g=o['geometry']
        scale,trans=g['scale'],g['translation'];perm=0.5<scale[0]<1.5
        pal={p['index']:p['bone_id'] for p in e['palette']}
        slot_of={v:k for k,v in pal.items() if v>0}
        if 1045 not in slot_of:  # A14 merged: DASY slot order
            slot_of={1045:2,1094:14,1095:15,1096:16,1040:17,1001:18,1003:26,1039:27,1020:28,1021:29,
                     1057:36,1093:37,1074:38,1075:39,1023:3,1002:4,1019:5,1024:6,1077:7,1056:8,1073:9,1078:10,1000:1}
            pal={v:k for k,v in slot_of.items()}
        hand_slots={slot_of.get(1021),slot_of.get(1075)}
        template=raw[g['geom_off']:g['geom_off']+g['size']]
        bod_mat=None
        for part in g['parts']:
            mn=names[part['material']]
            if 'player_' in mn and 'hed' not in mn:bod_mat=part['material']
        parts_out=[];replaced=False;kept=0
        for pi,part in enumerate(g['parts']):
            mn=names[part['material']];desc=template[80+pi*48:80+(pi+1)*48]
            is_head='hed' in mn
            dom_hand=sum(1 for v in part['vertices'] if v.get('influences') and max(v['influences'],key=lambda x:x[1])[0] in hand_slots)
            is_hand=dom_hand>len(part['vertices'])*0.5
            if 'player_' not in mn or is_head or is_hand:
                batches=[];base=0
                for n in part['batches']:
                    bb=[]
                    for v in part['vertices'][base:base+n]:
                        uv=tuple(v['uv_raw'])
                        if is_hand:uv=(round(22+(uv[0]%32)/32*8),round(2+(uv[1]%32)/32*28))  # hands -> skin quadrant
                        bb.append(c.encode_vert({'pos_raw_exact':v['pos_raw'],'uv_raw':uv,
                            'normal_raw_exact':v['normal_raw'],'color_raw':v.get('color_raw',(0,0,0,128)),
                            'skin_words_exact':v['skin_words']},scale,trans,perm))
                    batches.append(bb);base+=n
                parts_out.append({'material':part['material'],'uv_scale':part['uv_scale'],'batches':batches,'descriptor':desc});kept+=1
            elif not replaced:
                np_,cost=new_parts(mesh,faces,slot_of,bod_mat,desc,scale,trans,perm)
                parts_out.extend(np_);replaced=True
                stats['objects'].append({'ei':ei,'oi':oi,'new_parts':len(np_),'strip_verts':cost})
            # other bod parts dropped (replaced by new mesh)
        new_geom=c.build_geometry_preserve(parts_out,template,scale,trans)
        raw=gw.replace_geometry(raw,g['geom_off'],g['size'],new_geom)
        stats['objects'][-1].update({'kept_parts':kept,'geom_old':g['size'],'geom_new':len(new_geom)})
    p=d.PMLC(raw);d.parse_model(p);assert p.rebuild()==raw
    out=c.pack(raw) if packed else raw
    stats['old']=len(data);stats['new']=len(out)
    return out,stats

if __name__=='__main__':
    meta=json.load(open(f'{W}/dffs/meta.json'))
    files=['GLOBAL/DASY.DFF','GLOBAL/DSFE.DFF','GLOBAL/BROKEN.DFF','GLOBAL/DBKN.DFF',
           'LEVELS/A02_TH/MODELS.DFF','LEVELS/A04_SM/MODELS.DFF','LEVELS/A05_HI/MODELS.DFF',
           'LEVELS/A06_CI/MODELS.DFF','LEVELS/A07_2T/MODELS.DFF','LEVELS/A08_SO/MODELS.DFF',
           'LEVELS/A14_SU/MODELS.DFF','LEVELS/A15_CE/MODELS.DFF','LEVELS/A18_MA/MODELS.DFF',
           'LEVELS/A22_BO/MODELS.DFF']
    for ratio in (0.065,):
        mesh,faces=make_mesh(ratio);print('ratio',ratio,'verts',len(mesh),'faces',len(faces),flush=True)
        ok=True;results={}
        for rel in files:
            data=open(f'{W}/dffs/{rel}','rb').read()
            out,stats=edit_dff(data,rel,mesh,faces)
            cap=meta[rel+';1']['cap']
            if len(out)>cap and 'A14' in rel:
                m2,f2=make_mesh(0.045);out,stats=edit_dff(data,rel,m2,f2);print(rel,'A14 fallback .045',len(out),cap,flush=True)
            print(rel,len(data),'->',len(out),'cap',cap,'fit',len(out)<=cap,stats['objects'],flush=True)
            results[rel]=(out,stats)
            if len(out)>cap:ok=False
        if ok:
            os.makedirs(f'{W}/stage68_files',exist_ok=True)
            rep={}
            for rel,(out,stats) in results.items():
                dest=f'{W}/stage68_files/'+rel.replace('/','_')
                open(dest,'wb').write(out)
                rep[rel]={'size':len(out),'cap':meta[rel+';1']['cap'],'sha256':hashlib.sha256(out).hexdigest(),'stats':stats}
            json.dump({'ratio':ratio,'files':rep,'credit':'Quaternius CC0 body; JustNerro CC-BY head'},open(f'{W}/stage68_report.json','w'),indent=1)
            print('OK ratio',ratio);break
    else:print('NO RATIO FITS')
