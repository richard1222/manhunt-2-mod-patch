#!/usr/bin/env python3
"""Stage69: enlarge Saber head/hair only, in-place pos/normal patch of
Stage68 DFFs. Full copies normalized lat width 0.46, top 1.72, hair
bottom anchored; dep capped by container range. Head-only facial
copies (retail Danny-scale, top already 1.716, lat 0.177) get the same
relative 1.42x lat / 1.28x dep / top 1.74 with geometry decode
scale/trans enlarged to encode it -- 0.46 absolute would be a 2.6x
bobble. Everything else byte-preserved in unpacked raw.
Credit: Quaternius CC0 body; JustNerro CC-BY head. Retail only."""
import os,sys,json,math,struct,hashlib
sys.path.insert(0,os.path.expanduser('~/workspace/manhunt2-saber-20261220/model-swap'))
sys.path.insert(0,os.path.expanduser('~/workspace/manhunt2-stage59-20261221'))
import danny_parse as d, stage59_core as c
W=os.path.expanduser('~/workspace/manhunt2-quaternius-20261221')
meta=json.load(open(f'{W}/dffs/meta.json'))
rep68=json.load(open(f'{W}/stage68_report.json'))

def bounds(pts):
    return ([min(p[a] for p in pts) for a in range(3)],[max(p[a] for p in pts) for a in range(3)])

os.makedirs(f'{W}/stage69_files',exist_ok=True)
report={}
for rel in rep68['files']:
    fn=rel.replace('/','_')
    data=open(f'{W}/stage68_files/{fn}','rb').read()
    assert hashlib.sha256(data).hexdigest()==rep68['files'][rel]['sha256'],rel
    packed=data[:4]==b'Z2HM'; raw=bytearray(c.unpack(data)); orig=bytes(raw)
    entries=d.parse_model(d.PMLC(bytes(raw)))
    objs=[]
    for ei,e in enumerate(entries):
        if any('Photo' in m['name'] for o in e['objects'] for m in o['materials']): 
            # still process other objects in entry? photo is own entry; skip only photo objects below
            pass
        for oi,o in enumerate(e['objects']):
            names=[m['name'] for m in o['materials']]
            if not o['geometry']: continue
            head_parts=[p for p in o['geometry']['parts'] if 'player_' in names[p['material']] and 'hed' in names[p['material']]]
            if not head_parts: continue
            if any('Photo' in x for x in names): continue
            g=o['geometry']; scale=list(g['scale']); trans=list(g['translation'])
            perm=0.5<scale[0]<1.5
            def conv(p): return (p[2],p[1],p[0]) if perm else tuple(p)
            def unconv(p): return (p[2],p[1],p[0]) if perm else tuple(p)
            pts=[conv(v['pos']) for p in head_parts for v in p['vertices']]
            lo,hi=bounds(pts)
            head_only=len(head_parts)==len(g['parts'])
            if head_only:
                f_lat,f_dep=1.42,1.28; up_lo_new,up_hi_new=1.53,1.74
            else:
                f_lat=0.46/(hi[2]-lo[2]); f_dep=1.30
                up_lo_new,up_hi_new=lo[1],1.72
            f_up=(up_hi_new-up_lo_new)/(hi[1]-lo[1])
            clamped=sum(1 for q in pts if q[1]>hi[1]-0.001)>0.05*len(pts)
            half_lat=max(abs(lo[2]),abs(hi[2]))*f_lat or 0.23
            def xf(p):
                dep,lat=p[0]*f_dep,p[2]*f_lat
                up=up_lo_new+(p[1]-lo[1])*f_up
                if clamped:  # dome the flat clamped crown
                    t=min(1.0,max(0.0,(p[1]-(hi[1]-0.10))/0.10)); t=t*t*(3-2*t)
                    r2=(lat/half_lat)**2+0.35*(dep/0.17)**2
                    up-=0.10*t*min(1.0,r2)
                return (dep,up,lat)
            # expand decode scale/trans if target exceeds container
            # (level copies clamp up at ~1.62); re-encode all verts in
            # object, body positions identity within quantization.
            head_ids={id(v) for p in head_parts for v in p['vertices']}
            all_new=[]
            for p in g['parts']:
                for v in p['vertices']:
                    q=conv(v['pos'])
                    all_new.append(unconv(xf(q) if id(v) in head_ids else q))
            alo,ahi=bounds(all_new); expanded=False
            for a in range(3):
                need=max(trans[a]-alo[a],ahi[a]-trans[a])*1.005
                if need>scale[a]*1.001:
                    scale[a]=need; expanded=True
            if expanded:
                struct.pack_into('<3f',raw,g['geom_off']+40,*scale)
                struct.pack_into('<3f',raw,g['geom_off']+52,*trans)
            npos=nnorm=0; max_body_err=0.0
            idx=0
            for p in g['parts']:
                for v in p['vertices']:
                    np_=all_new[idx]; idx+=1
                    rawpos=tuple(max(-32768,min(32767,round((np_[a]-trans[a])/scale[a]*32768.0))) for a in range(3))
                    assert all(abs(x)<32760 for x in rawpos),(rel,ei,oi,rawpos)
                    struct.pack_into('<3h',raw,v['pos_src'],*rawpos)
                    if id(v) in head_ids:
                        npos+=1
                        if 'normal_raw' in v:
                            n=conv(tuple(x/128.0 for x in v['normal_raw']))
                            n=(n[0]/f_dep,n[1]/f_up,n[2]/f_lat); ln=math.sqrt(sum(x*x for x in n)) or 1
                            nn=unconv(tuple(x/ln for x in n))
                            struct.pack_into('<3b',raw,v['normal_src'],*[max(-127,min(127,round(x*127))) for x in nn]); nnorm+=1
                    else:
                        dec=tuple(rawpos[a]/32768.0*scale[a]+trans[a] for a in range(3))
                        max_body_err=max(max_body_err,max(abs(dec[a]-v['pos'][a]) for a in range(3)))
            newpts=[xf(p) for p in pts]; nlo,nhi=bounds(newpts)
            bs=g['bounds_sphere']
            # grow bounds-sphere radius to cover enlarged head (culling)
            need_r=max(math.sqrt(sum((q[a]-bs[a])**2 for a in range(3))) for q in all_new)
            if need_r>bs[3]:
                struct.pack_into('<f',raw,g['geom_off']+12,need_r)
            objs.append({'ei':ei,'oi':oi,'entry':e['name'],'head_only':head_only,
                'parts':len(head_parts),'verts':npos,'normals':nnorm,
                'old_lo':[round(x,3) for x in lo],'old_hi':[round(x,3) for x in hi],
                'new_lo':[round(x,3) for x in nlo],'new_hi':[round(x,3) for x in nhi],
                'f_dep':round(f_dep,3),'f_up':round(f_up,3),'f_lat':round(f_lat,3),
                'bounds_sphere_old':[round(x,3) for x in bs],'bounds_r_new':round(max(bs[3],need_r),3),'clamped_crown_domed':clamped,'decode_expanded':expanded,'scale_new':[round(x,4) for x in scale],'max_body_pos_err':max_body_err})
            print(rel,f'e{ei}o{oi}','headonly' if head_only else 'full',
                  'old up',round(lo[1],3),round(hi[1],3),'latw',round(hi[2]-lo[2],3),
                  '-> up',round(nlo[1],3),round(nhi[1],3),'latw',round(nhi[2]-nlo[2],3),
                  'depw',round(nhi[0]-nlo[0],3),'f',round(f_dep,2),round(f_up,2),round(f_lat,2),flush=True)
    # verify reparse + rebuild identity
    p=d.PMLC(bytes(raw)); d.parse_model(p); assert p.rebuild()==bytes(raw),rel
    out=c.pack(bytes(raw)) if packed else bytes(raw)
    cap=meta[rel+';1']['cap']
    diff=sum(1 for a,b in zip(orig,raw) if a!=b)
    print(rel,len(data),'->',len(out),'cap',cap,'fit',len(out)<=cap,'raw_diff_bytes',diff,flush=True)
    assert len(out)<=cap,rel
    open(f'{W}/stage69_files/{fn}','wb').write(out)
    report[rel]={'size':len(out),'cap':cap,'sha256':hashlib.sha256(out).hexdigest(),
                 'stage68_sha256':rep68['files'][rel]['sha256'],'raw_diff_bytes':diff,'objects':objs}
json.dump({'files':report,'credit':'Quaternius CC0 body; JustNerro CC-BY head',
           'target':'full: lat 0.46 top 1.72; head-only relative 1.42x lat top 1.74'},
          open(f'{W}/stage69_report.json','w'),indent=1)
print('OK',len(report),'files')
