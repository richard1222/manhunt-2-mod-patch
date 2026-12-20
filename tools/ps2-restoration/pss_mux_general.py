#!/usr/bin/env python3
"""Generalised PSS muxer (from convert-audit pss_mux.py, original code).
Retail MH2 traits: 16384B packs, pack+system header, E0 video PES
hdrlen10, BD private PES substream A0 + SShd/SSbd PCM s16le 48k
stereo, BE padding, B9 end, size % 16384 == 4.
Usage: pss_mux_general.py video.m2v audio.pcm out.pss
Video must be MPEG-2 720x480 SAR 8:9 30000/1001, bf=2 (audit encode).
"""
import struct, sys

vid = open(sys.argv[1], 'rb').read()
aud = open(sys.argv[2], 'rb').read()
FPS = 30000 / 1001
START = 9000

def pts_bytes(p, v):
    return bytes([(p << 4) | (((v >> 30) & 7) << 1) | 1, (v >> 22) & 255,
                  (((v >> 15) & 127) << 1) | 1, (v >> 7) & 255,
                  ((v & 127) << 1) | 1])

def scr_bytes(v):
    return bytes([0x44 | (((v >> 30) & 7) << 4) | ((v >> 28) & 3),
                  (v >> 20) & 255, (((v >> 15) & 31) << 3) | 4 | ((v >> 13) & 3),
                  (v >> 5) & 255, (((v & 31) << 3) | 4), 1])

starts = []
i = 0
while True:
    j = vid.find(b'\x00\x00\x01\x00', i)
    if j < 0:
        break
    starts.append(j)
    i = j + 4
frames = []
for k, s in enumerate(starts):
    e = starts[k + 1] if k + 1 < len(starts) else len(vid)
    frames.append(vid[(0 if k == 0 else s):e])
n = len(frames)
segs = []
for di, fr in enumerate(frames):
    po = fr.find(b'\x00\x00\x01\x00')
    pct = (struct.unpack('>H', fr[po + 4:po + 6])[0] >> 3) & 7
    disp = 0 if di == 0 else min(di + 2, n - 1) if pct in (1, 2) else di - 1
    segs.append(dict(t=di / FPS, kind='v', data=bytearray(fr),
                     pts=int(START + disp * 90000 / FPS),
                     dts=int(START + (di - 2) * 90000 / FPS), first=True))
sshd = b'SShd' + struct.pack('<IIIII', 24, 1, 48000, 2, 0xFF000002) + b'\xff' * 8
ssbd = b'SSbd' + struct.pack('<I', len(aud))
segs.append(dict(t=0.0, kind='a', data=bytearray(sshd + ssbd + aud),
                 consumed=0, first=True))
segs.sort(key=lambda s: s['t'])
SYS = b'\x00\x00\x01\xbb\x00\x09\x80\x93\x31\x00\x21\x7f\xe0\xe7\x06'
out = bytearray()
first_pack = True
packs = 0
while segs:
    t = segs[0]['t']
    pack = bytearray(b'\x00\x00\x01\xba' + scr_bytes(int(START + t * 90000))
                     + bytes([0x01, 0x26, 0x63, 0xF8]))
    if first_pack:
        pack += SYS
        first_pack = False
    while segs:
        space = 16384 - len(pack)
        if space < 64:
            break
        s = segs[0]
        overhead = 19 if s['kind'] == 'v' else 23
        take = min(len(s['data']), space - overhead,
                   4077 if s['kind'] == 'v' else 4059)
        if take <= 0:
            break
        chunk = bytes(s['data'][:take])
        del s['data'][:take]
        if s['kind'] == 'v':
            hdr = (bytes([0x83, 0xC0, 10]) + pts_bytes(3, s['pts'])
                   + pts_bytes(1, s['dts'])) if s['first'] else \
                  bytes([0x83, 0, 10]) + b'\xff' * 10
            body = hdr + chunk
            pack += b'\x00\x00\x01\xe0' + struct.pack('>H', len(body)) + body
        else:
            pts = int(START + max(0, s['consumed'] - len(sshd) - len(ssbd))
                      / 192000 * 90000)
            hdr = bytes([0x83, 0x80, 10]) + pts_bytes(2, pts) + b'\xff' * 5
            body = hdr + b'\xff\xa0\x00\x00' + chunk
            pack += b'\x00\x00\x01\xbd' + struct.pack('>H', len(body)) + body
            s['consumed'] += take
            s['t'] = max(0, s['consumed'] - len(sshd) - len(ssbd)) / 192000
        s['first'] = False
        if not s['data']:
            segs.pop(0)
        segs.sort(key=lambda x: x['t'])
    if len(pack) < 16384:
        pad = 16384 - len(pack)
        pack += (b'\x00\x00\x01\xbe' + struct.pack('>H', pad - 6)
                 + b'\xff' * (pad - 6)) if pad >= 6 else b'\xff' * pad
    assert len(pack) == 16384
    out += pack
    packs += 1
out += b'\x00\x00\x01\xb9'
open(sys.argv[3], 'wb').write(out)
print('frames', n, 'packs', packs, 'size', len(out),
      'size%16384', len(out) % 16384)
