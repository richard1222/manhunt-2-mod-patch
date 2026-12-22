import os,sys,json,math,struct,hashlib,zlib
from collections import Counter
def unpack(data):
    assert data[:4]==b'Z2HM'
    return zlib.decompress(data[8:])
def pack(raw): return b'Z2HM'+struct.pack('<I',len(raw))+zlib.compress(raw,9)
HEAD_PAL = [(255,255,255),(255,232,205),(248,205,170),(238,184,150),
            (140,230,160),(255,216,112),(252,202,82),(20,150,70),
            (244,190,70),(236,180,64),(229,170,58),(221,161,54),
            (211,151,50),(201,141,48),(187,129,44),(25,18,14)]
HEAD_PAL = [p + (128,) for p in HEAD_PAL]

class TCDT:
    def __init__(self, raw):
        self.raw = bytes(raw)
        magic, self.version, self.size, self.reloc_off, dup, self.count = struct.unpack_from("<4s5I", raw, 0)
        assert magic == b"TCDT" and self.size == len(raw) and self.reloc_off == dup
        self.reloc = list(struct.unpack_from("<%dI" % self.count, raw, self.reloc_off))
        self.obj = bytearray(raw[:self.reloc_off]); self.tex_count = self.u32(0x20)
        entries, cur = [], self.u32(0x24)
        while cur != 0x24:
            assert 0 < cur < self.reloc_off and cur not in entries
            entries.append(cur); cur = self.u32(cur)
        assert len(entries) == self.tex_count; self.entries = entries
    def u32(self, o): return struct.unpack_from("<I", self.obj, o)[0]
    def name(self, b): return bytes(self.obj[b+8:b+72]).split(b"\x00")[0].decode("latin1")
    def fields(self, b):
        return {"width": self.u32(b+0x48), "height": self.u32(b+0x4C), "fmt": self.u32(b+0x50),
                "mips": self.u32(b+0x5C) & 0xFF, "pix": self.u32(b+0x60), "pal": self.u32(b+0x64)}
    def rebuild(self):
        total = len(self.obj) + len(self.reloc)*4; out = bytearray(total)
        out[:len(self.obj)] = self.obj
        struct.pack_into("<4s5I", out, 0, b"TCDT", self.version, total, len(self.obj), len(self.obj), len(self.reloc))
        if self.reloc: struct.pack_into("<%dI" % len(self.reloc), out, len(self.obj), *self.reloc)
        return bytes(out)

def _swz(x, y, w):
    log2w = int(math.log2(w)); y1, y2 = (y >> 1) & 1, (y >> 2) & 1
    xp = x ^ ((y1 ^ y2) << 2); nx = (xp & 7) | ((xp >> 1) & ~7)
    s = y1 | (((xp >> 3) & 1) << 1) | (nx << 2) | ((y & 1) << (log2w + 1))
    s &= (1 << (log2w + 2)) - 1
    return (y & ~3) * w + s
def unswizzle(src, w, h): return [src[_swz(x, y, w)] for y in range(h) for x in range(w)]
def swizzle(idx, w, h):
    out = [0]*(w*h)
    for y in range(h):
        for x in range(w): out[_swz(x, y, w)] = idx[y*w+x]
    return out
def txd_decode(t, b):
    f = t.fields(b); w, h, fmt = f["width"], f["height"], f["fmt"]; size = w*h*fmt//8
    block = bytes(t.obj[f["pix"]:f["pix"]+size]); src = []
    if fmt == 4:
        for byte in block: src += [byte & 15, byte >> 4]
    else: src = list(block)
    idx = unswizzle(src, w, h); npal = 16 if fmt == 4 else 256
    pal = [tuple(t.obj[f["pal"]+i*4:f["pal"]+i*4+4]) for i in range(npal)]
    return idx, pal, w, h, fmt, block
def txd_encode(idx, w, h, fmt):
    src = swizzle(idx, w, h)
    if fmt == 4: return bytes((src[i] & 15) | ((src[i+1] & 15) << 4) for i in range(0, len(src), 2))
    return bytes(src)
def downscale(idx, pal, w, h, region=None, priority=()):
    w2, h2 = w//2, h//2; used = sorted(set(idx)); out = []
    for y in range(h2):
        for x in range(w2):
            block = [idx[(2*y+dy)*w + 2*x+dx] for dy in (0, 1) for dx in (0, 1)]
            if region and region[0] <= 2*x < region[2] and region[1] <= 2*y < region[3]:
                hit = next((p for p in priority if p in block), None)
                if hit is not None:
                    out.append(hit); continue
            r = g = b = 0
            for i in block:
                p = pal[i]; r += p[0]; g += p[1]; b += p[2]
            r //= 4; g //= 4; b //= 4
            out.append(min(used, key=lambda i: (pal[i][0]-r)**2 + (pal[i][1]-g)**2 + (pal[i][2]-b)**2))
    return out, w2, h2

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
    raw=unpack(data); t=TCDT(raw); assert t.rebuild()==raw
    painted=[]
    for b in t.entries:
        name=t.name(b)
        if not ('player' in name and 'hed' in name): continue
        idx,pal,w,h,fmt,block=txd_decode(t,b)
        assert fmt==4 and txd_encode(idx,w,h,fmt)==block,name
        nidx=paint_head69(idx,w,h); npal=HEAD_PAL
        f=t.fields(b)
        t.obj[f['pal']:f['pal']+64]=b''.join(bytes(p) for p in npal)
        off,cw,ch,cidx=f['pix'],w,h,nidx
        region=(w//2,h//2,w,h); prio=(15,7,4,0,3)
        for lv in range(f['mips']):
            blk=txd_encode(cidx,cw,ch,fmt)
            if cw>=16: t.obj[off:off+len(blk)]=blk
            off+=cw*ch*fmt//8
            if lv+1<f['mips']:
                cidx,cw,ch=downscale(cidx,npal,cw,ch,region,prio)
                region=tuple(x//2 for x in region)
        painted.append(name)
    if not painted: return data,[]
    new_raw=t.rebuild(); assert len(new_raw)==len(raw)
    return pack(new_raw),painted

ISO=r'C:\Users\Public\manhunt2-restore-20261219\Manhunt2_stage69_quaternius_head_nobonus.iso'
NEW=r'C:\Users\Public\manhunt2-restore-20261219\Manhunt2_stage70_quaternius_headface_nobonus.iso'
SRC=r'C:\Users\Public\stage69b_in'
BK=r'C:\Users\Public\manhunt2-restore-20261219\stage70_backup'
os.makedirs(BK,exist_ok=True)
assert 'pcsx2-qt' not in os.popen('tasklist /FI "IMAGENAME eq pcsx2-qt.exe"').read().lower(),'PCSX2 running'
def sha_file(p):
    h=hashlib.sha256()
    with open(p,'rb') as g:
        for b in iter(lambda:g.read(1<<20),b''): h.update(b)
    return h.hexdigest()
def chunk_hashes(p):
    out=[]
    with open(p,'rb') as g:
        while True:
            b=g.read(1<<20)
            if not b: break
            out.append(hashlib.sha256(b).hexdigest())
    return out
pre=chunk_hashes(ISO)
assert sha_file(ISO)=='b157f29a692824c62003274d72a88aa0b37f8b8a286e4e1e755d5e2458c9740d','stage68 hash mismatch'
print('pre sha ok')
f=open(ISO,'r+b')
def rd(ext,size):
    f.seek(ext*2048);return f.read(size)
root=rd(16,2048)[156:190]
def parse_dir(ext,size,path=''):
    data=rd(ext,size);out={};i=0
    while i<size:
        ln=data[i]
        if ln==0:
            i=((i//2048)+1)*2048;continue
        rec=data[i:i+ln];e=struct.unpack('<I',rec[2:6])[0];sz=struct.unpack('<I',rec[10:14])[0]
        flags=rec[25];nl=rec[32];name=rec[33:33+nl].decode('ascii','replace')
        if name not in ('\x00','\x01'):
            p=(path+'/'+name) if path else name
            out[p]={'extent':e,'size':sz,'dir':bool(flags&2),'rec_off':ext*2048+i}
            if flags&2: out.update(parse_dir(e,sz,p))
        i+=ln
    return out
idx=parse_dir(struct.unpack('<I',root[2:6])[0],struct.unpack('<I',root[10:14])[0])
patched=[]
def patch(path,data,label):
    e=idx[path];cap=((e['size']+2047)//2048)*2048
    assert len(data)<=cap,(path,len(data),cap)
    old=rd(e['extent'],cap)
    open(os.path.join(BK,path.replace('/','_').replace(';1','')+'.bak'),'wb').write(old)
    f.seek(e['extent']*2048);f.write(data+b'\x00'*(cap-len(data)))
    for off,fmt in [(10,'<I'),(14,'>I')]:
        f.seek(e['rec_off']+off);f.write(struct.pack(fmt,len(data)))
    patched.append((e['extent']*2048,e['extent']*2048+cap));patched.append((e['rec_off'],e['rec_off']+64))
    print('patched',label,path,len(data),'cap',cap)
rep=json.load(open(os.path.join(SRC,'stage69_report.json')))
for rel,info in rep['files'].items():
    data=open(os.path.join(SRC,rel.replace('/','_')),'rb').read()
    assert hashlib.sha256(data).hexdigest()==info['sha256'],rel
    patch(rel+';1',data,'DFF')
TXDS=['GLOBAL/DASY.TXD;1','GLOBAL/DSFE.TXD;1','GLOBAL/BROKEN.TXD;1','GLOBAL/DBKN.TXD;1']+[f'LEVELS/{l}/TEXPS2.TXD;1' for l in ['A02_TH','A04_SM','A05_HI','A06_CI','A07_2T','A08_SO','A14_SU','A15_CE','A18_MA','A22_BO']]
txd_rep={}
for p in TXDS:
    e=idx[p];data=rd(e['extent'],e['size'])
    out,painted=repaint_hed_only(data)
    assert painted,(p,'no hed texture')
    txd_rep[p]={'old':len(data),'new':len(out),'painted':painted,'sha256':hashlib.sha256(out).hexdigest()}
    patch(p,out,'TXD '+str(painted))
# verify bonus removal preserved (no patch)
nm=idx['GLOBAL/INITSCR/NEOMENU.TXT;1']
txt=rd(nm['extent'],nm['size']).decode('latin1')
for k in ['"LVL_5"','"LVL_8"','"LVL_21"','"LVL_22"']:
    assert k not in txt,('bonus line present',k)
print('NEOMENU bonus lines absent ok')
f.flush();os.fsync(f.fileno());f.close()
if os.path.exists(NEW): os.remove(NEW)
os.rename(ISO,NEW)
post=chunk_hashes(NEW)
diff=[i for i,(a,b) in enumerate(zip(pre,post)) if a!=b]
outside=[i for i in diff if not any(i*(1<<20)<ph and (i+1)*(1<<20)>pl for pl,ph in patched)]
print('ISO',NEW,os.path.getsize(NEW),sha_file(NEW))
print('diff chunks',len(diff),'outside',outside)
assert not outside
json.dump({'iso':NEW,'size':os.path.getsize(NEW),'sha256':sha_file(NEW),'diff_chunks':diff,'txd':txd_rep},open(os.path.join(BK,'stage70_iso.json'),'w'),indent=1)
