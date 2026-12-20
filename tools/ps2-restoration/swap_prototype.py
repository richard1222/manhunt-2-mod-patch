import json,os,struct,hashlib,shutil
inv=json.load(open('iso_inventory.json'))
iso_path=os.path.expanduser('~/workspace/manhunt2/Manhunt2_USA.iso')
movies=[e for e in inv if e['path']=='/MOVIES'][0]
a=[e for e in inv if e['path']=='/MOVIES/STINGER.PSS;1'][0]
b=[e for e in inv if e['path']=='/MOVIES/A17_CR_I.PSS;1'][0]
print('MOVIES dir',movies); print('A STINGER',a); print('B A17_CR_I',b)
with open(iso_path,'rb') as f:
    f.seek(movies['extent']*2048); dirdat=bytearray(f.read(2048))  # dir size 1630 fits 1 sector
open('movies_dir_original.bin','wb').write(dirdat)
def find(name):
    i=0
    while i<2048 and dirdat[i]:
        l=dirdat[i]; nlen=dirdat[i+32]; nm=bytes(dirdat[i+33:i+33+nlen]).decode()
        if nm==name: return i
        i+=l
    raise KeyError(name)
ia,ib=find('STINGER.PSS;1'),find('A17_CR_I.PSS;1')
print('record offsets in dir sector',ia,ib,'abs ISO offsets',movies['extent']*2048+ia,movies['extent']*2048+ib)
for i,nm in [(ia,'STINGER'),(ib,'A17')]:
    print(nm,'extent LE/BE',struct.unpack('<I',dirdat[i+2:i+6])[0],struct.unpack('>I',dirdat[i+6:i+10])[0],
          'size LE/BE',struct.unpack('<I',dirdat[i+10:i+14])[0],struct.unpack('>I',dirdat[i+14:i+18])[0])
# swap extent+size both-endian (16 bytes per record), nothing else
patched=bytearray(dirdat)
for off_src,off_dst in [(ia,ib),(ib,ia)]:
    patched[off_dst+2:off_dst+18]=dirdat[off_src+2:off_src+18]
open('movies_dir_swapped.bin','wb').write(patched)
diff=[i for i in range(2048) if dirdat[i]!=patched[i]]
print('dir diff bytes',len(diff),diff)
for i,nm in [(ia,'STINGER(now A17 data)'),(ib,'A17_CR_I(now STINGER data)')]:
    print(nm,'extent',struct.unpack('<I',patched[i+2:i+6])[0],'size',struct.unpack('<I',patched[i+10:i+14])[0])
print('dir orig sha',hashlib.sha256(dirdat).hexdigest()); print('dir swapped sha',hashlib.sha256(patched).hexdigest())
# logical swapped files = extracted renamed; verify hashes cross
os.makedirs('swapped',exist_ok=True)
shutil.copy('extracted/A17_CR_I.PSS','swapped/STINGER.PSS')
shutil.copy('extracted/STINGER.PSS','swapped/A17_CR_I.PSS')
for p in ['extracted/STINGER.PSS','extracted/A17_CR_I.PSS','swapped/STINGER.PSS','swapped/A17_CR_I.PSS']:
    d=open(p,'rb').read(); print(p,len(d),hashlib.sha256(d).hexdigest())
# in-place overwrite math
for src,dst in [(a,b),(b,a)]:
    cap=((dst['size']+2047)//2048)*2048
    print(f"overwrite {src['path']} ({src['size']}) into {dst['path']} extent capacity {cap}: fits={src['size']<=cap} slack/over={cap-src['size']}")
print('retail tail gap sectors',1297392-1287137,'bytes',(1297392-1287137)*2048)
print('cumulative stage6/7 tail free from 1288824 sectors',1297392-1288824,'bytes',(1297392-1288824)*2048)
print('A17 needs sectors',(b['size']+2047)//2048)
