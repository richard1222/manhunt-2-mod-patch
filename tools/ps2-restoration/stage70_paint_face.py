import os,sys,math,struct,hashlib,json
H=os.path.expanduser('~');O=f'{H}/workspace/manhunt2-stage69-20261221'
sys.path.insert(0,f'{H}/workspace/manhunt2-saber-20261220/model-swap')
sys.path.insert(0,f'{H}/workspace/manhunt2-stage42-20261220')
sys.path.insert(0,f'{H}/workspace/manhunt2-stage59-20261221')
import stage42_core as c42, stage59_core as c
from collections import Counter
def paint_head69(idx,w,h):
    assert (w,h)==(128,128)
    out=list(idx)
    for y in range(0,64):
        for x in range(64,128): out[y*w+x]=2
    for y in range(64,128):
        for x in range(64,128):
            lat=(x-68)/56*0.20-0.10; v=(124-y)/56; col=2
            if abs(lat)<0.048 and 0.30<v<0.82: col=1
            if abs(lat)>0.082 and 0.20<v<0.70: col=3
            if abs(lat)>0.090: col=9
            if abs(lat)>0.100: col=12
            fringe=0.728-0.040*math.cos(lat/0.10*math.pi*2.5)
            if v>fringe: col=8
            if v>fringe+0.045: col=6
            if v>0.92: col=5
            if v<0.09: col=3
            if v<0.035: col=2
            if abs(lat)<0.0035 and 0.42<v<0.485: col=3
            if ((abs(lat)-0.005)/0.0028)**2+((v-0.415)/0.007)**2<1: col=3
            if (lat/0.015)**2+((v-0.285)/0.005)**2<1: col=14
            if (lat/0.011)**2+((v-0.285)/0.008)**2<1: col=15
            for s in (-1,1):
                ex,ev=s*0.041,0.575
                d_eye=((lat-ex)/0.021)**2+((v-ev)/0.056)**2
                if d_eye<1.35: col=15
                if d_eye<1.0: col=0
                d_iris=((lat-ex)/0.014)**2+((v-ev)/0.048)**2
                if d_iris<1.0: col=7
                if d_iris<0.40: col=4
                if ((lat-ex)/0.0065)**2+((v-ev)/0.026)**2<1: col=15
                if ((lat-ex+0.005)/0.0045)**2+((v-ev-0.024)/0.014)**2<1: col=0
                if d_eye<1.35 and v>ev+0.048: col=15
                if d_eye<1.18 and v<ev-0.052: col=15
                brow_v=0.700-abs(lat-ex)*0.18
                if abs(lat-ex)<0.024 and abs(v-brow_v)<0.006: col=14
            out[y*w+x]=col
    return out
def repaint_hed_only(data):
    raw=c.unpack(data); t=c42.TCDT(raw); assert t.rebuild()==raw
    painted=[]
    for b in t.entries:
        name=t.name(b)
        if not ('player' in name and 'hed' in name): continue
        idx,pal,w,h,fmt,block=c42.txd_decode(t,b)
        assert fmt==4 and c42.txd_encode(idx,w,h,fmt)==block,name
        nidx=paint_head69(idx,w,h); npal=c42.HEAD_PAL
        f=t.fields(b)
        t.obj[f['pal']:f['pal']+64]=b''.join(bytes(p) for p in npal)
        off,cw,ch,cidx=f['pix'],w,h,nidx
        region=(w//2,h//2,w,h); prio=(15,7,4,0,3)
        for lv in range(f['mips']):
            blk=c42.txd_encode(cidx,cw,ch,fmt)
            if cw>=16: t.obj[off:off+len(blk)]=blk
            off+=cw*ch*fmt//8
            if lv+1<f['mips']:
                cidx,cw,ch=c42.downscale(cidx,npal,cw,ch,region,prio)
                region=tuple(x//2 for x in region)
        painted.append(name)
    if not painted: return data,[]
    new_raw=t.rebuild(); assert len(new_raw)==len(raw)
    return c.pack(new_raw),painted
if __name__=='__main__':
    os.makedirs(f'{O}/stage69_txd',exist_ok=True)
    for fn in ['GLOBAL_DASY.TXD','GLOBAL_DSFE.TXD','GLOBAL_BROKEN.TXD','GLOBAL_DBKN.TXD','LEVELS_A07_2T_TEXPS2.TXD']:
        data=open(f'{O}/extract/{fn}','rb').read()
        out,painted=repaint_hed_only(data)
        open(f'{O}/stage69_txd/{fn}','wb').write(out)
        print(fn,len(data),'->',len(out),'cap',((len(data)+2047)//2048)*2048,painted,hashlib.sha256(out).hexdigest()[:12])
