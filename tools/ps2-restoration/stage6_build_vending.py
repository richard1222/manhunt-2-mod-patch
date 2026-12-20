#!/usr/bin/env python3
"""Stage 6 Manhunt 2 ORIGINAL vending machine environmental execution
recreation - BUILD ONLY, no PS3 contact. Cumulative on Stage 5 ISO
(uncensor + god/inf-ammo + decap NOP + Civvy + dumpster placement +
rating page + Desert Eagle graft preserved).

Honest scope: this is an original recreation, NOT beta restoration.
The beta vending animation/prop are not on the retail disc (audited:
zero hits in IFP/STRMANIM/ENTINST/ENTTDATA). What retail gives us:
ELF anim names BAT_USE/DAMAGE/DIE_EXECUTE_ENVIRONMENTAL_VENDING +
BAT_FALL_DIE_POSE_ENVIRONMENTAL_VENDING, TVP.INI ENVEXEC_VENDING
camera pairs, BAT_IDLE_LOC_3_VENDING_ANIM, sprunk2dirty texture in
A07_2T TEXPS2, Can_(CT) entity. No leaked assets used.

Format work (own parsers, Sor3nt MHT credited as reference tool only,
no code copied; MHT has no IFP module):
- ALLANIMS.IFP = Z2HM(zlib9) of ANCT/BLOC/ANPK/NAME entries:
  NAME,len,name,i32 -trackcount,comp_len,raw_len,zlib,footer
  (u32 16,f32 3.0,u32 160,u32 event_count,events*160).
  Unmodified parse->rebuild byte-identical; Z2HM repack identical.
- Anim payload: u32 keydata_total, f32 duration, SEQT tracks:
  'SEQT',u16 bone,u8 type,u16 keys,keydata,f32 last_dt.
  type1 rot key = u16 dt(/2048s)+i16 quat xyzw(/4096) [10B, or
  first 10B + 8B uniform-step variant]; type2 rot+pos [16B /
  16+14 variant, pos i16 xyz]; type3 pos [first 16B dt+quat+pos,
  then 8B dt+pos / 6B pos variant]. Validated vs dumpster/manhole
  tracks (unit quats, dt sums = duration).
- STRMANIM.BIN: 2048B header [1,9,3, 9 weapon groups
  (id+4 offset/size tier pairs), 3 special groups (id+1 pair:
  45 jump,61 dumpster,62 manhole), zero pad], sector-aligned ANPK
  blocks of NAME entries. Env-exec order in ELF puts vending 6
  after dumpster (15->21) / manhole 16, so special id 67 and
  ENTINST EnvExec type 21 are inferred, unproven on hardware.
- GATE FIRST: unmodified IFP+STRMANIM round-trip byte-stable, then
  a simple authored test animation imported into copies of both
  containers and re-validated. Any gate failure aborts, stages
  nothing.

Authored content (original keyframes; base pose = retail stand-idle
first frame per bone, authored delta rotations/positions on top):
- STRMANIM special group 67: BAT_USE/DAMAGE_EXECUTE_ENVIRONMENTAL_
  VENDING (23 tracks, 11.6667s matching dumpster template timing;
  grab, shove, slam, pull-back, slam, drag-down, kick, settle) and
  BAT_DIE_..._VENDING collapse pose.
- IFP PlayerAnims: DIE + FALL_DIE_POSE vending poses.
- IFP new BLOC 'vending': EAT_VENDING_ENV_EXEC prop flap anim
  (bone 2, authored shake/flap at slam beats).
- Prop: Home_Box_rotten_(O) hinged openable model chunk grafted
  within MODELS.DFF (stage5 append-at-reloc method; dumpster chunk
  itself has external descriptor pointers and does not graft
  clean), renamed vending_execution / vending_exec_L0..L2 /
  vending_ColMesh / VendingHinge, texture ref home_box_rotten ->
  sprunk2dirty (already in TEXPS2; no TXD edit). Hinged-box
  geometry reused as machine body/dispenser flap - authored
  placement, not claimed original. ENTTDATA record cloned from
  dumpster_execution pattern (ANIMATION_BLOCK vending, MODEL/
  COLLISION vending_execution). COL.COL collision entry cloned
  from dumpster box, count 83->84.
- ENTINST: EnvExec pair appended (type 21, target
  vending_execution, EAT_VENDING_ENV_EXEC, dumpster radii/offsets)
  in auditorium west aisle at (54.2,44.0) near stage-3 dumpster
  (54.2,36.0), same rotation/heights/executor offset. No retail
  vending prop instance exists in Safe House (audited).
- Grown files relocated into free tail gap (stage5 method) or
  written in place within extent slack; ISO9660 records re-pointed,
  UDF bridge not updated (noted risk). Hardware test pending;
  never claim working.
"""
import argparse, hashlib, json, math, os, re, shutil, struct, sys, zlib

WORK = r"C:\Users\Public\manhunt2-restore-20261219"
DEF_SOURCE = os.path.join(WORK, "Manhunt2_USA_UNCENSORED_cheats_decap_civvy_dumpster_rating_deagle.iso")
DEF_CHEATS = os.path.join(WORK, "Manhunt2_USA_UNCENSORED_cheats_source.iso")
DEF_OUT = os.path.join(WORK, "Manhunt2_USA_UNCENSORED_cheats_decap_civvy_dumpster_rating_deagle_vending.iso")
DEF_REPORT = os.path.join(WORK, "stage6_build_report.json")
EXPECT_STAGE5_SHA = "00e40f435fc4fc27b2f6c1c8310b5ba0b5b4666189c12feb855e326f3cc3ef57"
EXPECT_CHEATS_SHA = "9308d41c1459ea441a2d78cd48f150cc83fb30ba9b8d0f7d60c429f42136513b"
EXPECT_SIZE = 2657075200
EXPECT_MLS_SHA = "7d2f4047e2b688284485096cdc2b3e97deb883a1bf604cd186bba8bb40aecbed"
EXPECT_ENTINST_SHA_PREFIX = "73a97ee5"
EXPECT_NEOMENU_SHA = "c8de472c8b8f3637d191250ab0444065038c8b05cba3494808b30bfedb9fde9a"
GATE_ISO_OFFSET = 3222400
CHEAT_WORDS = {
    0x3684F8: 0x080F7349, 0x3646B4: 0x080F7350,
    0x3DCD24: 0x70000C28, 0x3DCD28: 0x3C08004C, 0x3DCD2C: 0x2508F024,
    0x3DCD30: 0x24090001, 0x3DCD34: 0xAD090000, 0x3DCD38: 0x080DA140,
    0x3DCD3C: 0x00000000, 0x3DCD40: 0x3C08004C, 0x3DCD44: 0x2508F024,
    0x3DCD48: 0x24090001, 0x3DCD4C: 0xAD090000, 0x3DCD50: 0x03E00008,
    0x3DCD54: 0x00000000,
}
SECTOR = 2048
RELAX = False  # local-test only: skip stage5-presence asserts
FOOTER0 = struct.pack("<IfII", 16, 3.0, 160, 0)

def sha256_bytes(b): return hashlib.sha256(b).hexdigest()
def sha256_file(path):
    h = hashlib.sha256()
    with open(path, "rb") as f:
        for blk in iter(lambda: f.read(8 * 1024 * 1024), b""):
            h.update(blk)
    return h.hexdigest()

def z2hm_unpack(blob):
    assert blob[:4] == b"Z2HM", blob[:4]
    usize = struct.unpack_from("<I", blob, 4)[0]
    raw = zlib.decompress(blob[8:])
    assert len(raw) == usize
    return raw

def z2hm_pack(raw):
    return b"Z2HM" + struct.pack("<I", len(raw)) + zlib.compress(raw, 9)

# ---------- IFP container ----------
def parse_ifp(raw):
    assert raw[:4] == b"ANCT"
    nbloc = struct.unpack_from("<I", raw, 4)[0]
    off, blocs = 8, []
    for _ in range(nbloc):
        assert raw[off:off + 4] == b"BLOC", off
        nl = struct.unpack_from("<I", raw, off + 4)[0]; off += 8
        name = raw[off:off + nl]; off += nl
        assert raw[off:off + 4] == b"ANPK", off
        na = struct.unpack_from("<I", raw, off + 4)[0]; off += 8
        anims = []
        for _ in range(na):
            anims.append(parse_name_entry(raw, off))
            off = anims[-1]["end"]
        blocs.append({"name": name, "anims": anims})
    assert off == len(raw), (off, len(raw))
    return blocs

def parse_name_entry(b, off):
    assert b[off:off + 4] == b"NAME", (off, b[off:off + 16])
    nl = struct.unpack_from("<I", b, off + 4)[0]; off += 8
    name = b[off:off + nl]; off += nl
    typ, cl, ul = struct.unpack_from("<iII", b, off); off += 12
    comp = b[off:off + cl]; off += cl
    f0, f1, f2, cnt = struct.unpack_from("<IfII", b, off)
    assert f0 == 16 and f2 == 160, (name, f0, f2)
    footer = b[off:off + 16 + cnt * f2]; off += 16 + cnt * f2
    dec = zlib.decompress(comp)
    assert len(dec) == ul, (name, len(dec), ul)
    return {"name": name, "typ": typ, "comp": comp, "ulen": ul,
            "footer": footer, "dec": dec, "end": off}

def build_name_entry(a):
    return (b"NAME" + struct.pack("<I", len(a["name"])) + a["name"]
            + struct.pack("<iII", a["typ"], len(a["comp"]), a["ulen"])
            + a["comp"] + a["footer"])

def build_ifp(blocs):
    out = bytearray(b"ANCT" + struct.pack("<I", len(blocs)))
    for b in blocs:
        out += b"BLOC" + struct.pack("<I", len(b["name"])) + b["name"]
        out += b"ANPK" + struct.pack("<I", len(b["anims"]))
        for a in b["anims"]:
            out += build_name_entry(a)
    return bytes(out)

def make_entry(name, typ, dec):
    comp = zlib.compress(dec, 9)
    return {"name": name.encode() + b"\x00", "typ": typ, "comp": comp,
            "ulen": len(dec), "footer": FOOTER0, "dec": dec}

# ---------- SEQT anim payload ----------
def parse_tracks(dec):
    hdr, dur = struct.unpack_from("<If", dec, 0)
    pos, i = [], 8
    while True:
        j = dec.find(b"SEQT", i)
        if j < 0: break
        pos.append(j); i = j + 4
    assert pos and pos[0] == 8
    tracks = []
    for idx, p in enumerate(pos):
        end = pos[idx + 1] if idx + 1 < len(pos) else len(dec)
        bone, typ, keys = struct.unpack_from("<HBH", dec, p + 4)
        kd = dec[p + 9:end - 4]
        trailer = struct.unpack_from("<f", dec, end - 4)[0]
        tracks.append({"bone": bone, "typ": typ, "keys": keys,
                       "kd": kd, "trailer": trailer})
    assert hdr == sum(len(t["kd"]) for t in tracks), (hdr, len(dec))
    assert len(dec) == 8 + hdr + 13 * len(tracks)
    return dur, tracks

def track_keys(t):
    """Decode to [(dt_units, quat_int16[4] or None, pos_int16[3] or None)]."""
    typ, keys, kd = t["typ"], t["keys"], t["kd"]
    out = []
    if typ == 1:
        if len(kd) == 10 * keys:
            for i in range(keys):
                dt = struct.unpack_from("<H", kd, i * 10)[0]
                q = struct.unpack_from("<hhhh", kd, i * 10 + 2)
                out.append((dt, q, None))
        else:
            assert len(kd) == 8 * keys + 2, (typ, keys, len(kd))
            dt = struct.unpack_from("<H", kd, 0)[0]
            out.append((dt, struct.unpack_from("<hhhh", kd, 2), None))
            step = int(round(t["trailer"] * 2048))
            for i in range(1, keys):
                out.append((step, struct.unpack_from("<hhhh", kd, 10 + (i - 1) * 8), None))
    elif typ == 2:
        if len(kd) == 16 * keys:
            for i in range(keys):
                dt = struct.unpack_from("<H", kd, i * 16)[0]
                q = struct.unpack_from("<hhhh", kd, i * 16 + 2)
                pos = struct.unpack_from("<hhh", kd, i * 16 + 10)
                out.append((dt, q, pos))
        else:
            assert len(kd) == 14 * keys + 2, (typ, keys, len(kd))
            dt = struct.unpack_from("<H", kd, 0)[0]
            out.append((dt, struct.unpack_from("<hhhh", kd, 2),
                        struct.unpack_from("<hhh", kd, 10)))
            step = int(round(t["trailer"] * 2048))
            for i in range(1, keys):
                o = 16 + (i - 1) * 14
                out.append((step, struct.unpack_from("<hhhh", kd, o),
                            struct.unpack_from("<hhh", kd, o + 8)))
    elif typ == 3:
        dt = struct.unpack_from("<H", kd, 0)[0]
        q = struct.unpack_from("<hhhh", kd, 2)
        pos = struct.unpack_from("<hhh", kd, 10)
        out.append((dt, q, pos))
        if len(kd) == 8 * keys + 8:
            for i in range(1, keys):
                o = 16 + (i - 1) * 8
                out.append((struct.unpack_from("<H", kd, o)[0], None,
                            struct.unpack_from("<hhh", kd, o + 2)))
        else:
            assert len(kd) == 6 * keys + 10, (typ, keys, len(kd))
            step = int(round(t["trailer"] * 2048))
            for i in range(1, keys):
                o = 16 + (i - 1) * 6
                out.append((step, None, struct.unpack_from("<hhh", kd, o)))
    else:
        raise ValueError(("track type", typ))
    assert len(out) == keys
    return out

def validate_anim(dec, label):
    dur, tracks = parse_tracks(dec)
    for t in tracks:
        ks = track_keys(t)
        for dt, q, pos in ks:
            if q is not None:
                mag = math.sqrt(sum(v * v for v in q)) / 4096.0
                assert 0.98 < mag < 1.02, (label, t["bone"], q, mag)
    return dur, tracks

def build_anim(duration, tracks):
    """tracks: [(bone, typ, [(dt_units, quat4_float, pos3_int or None)])]
    Explicit-dt long variant only (type1 10B, type2 16B, type3 16+8B)."""
    body = bytearray()
    total_kd = 0
    for bone, typ, keys in tracks:
        kd = bytearray()
        for i, (dt, q, pos) in enumerate(keys):
            qi = [max(-4096, min(4096, int(round(v * 4096)))) for v in q] if q else None
            if typ == 1:
                kd += struct.pack("<Hhhhh", dt, *qi)
            elif typ == 2:
                kd += struct.pack("<Hhhhhhhh", dt, *(qi + list(pos)))
            elif typ == 3:
                if i == 0:
                    kd += struct.pack("<Hhhhhhhh", dt, *(qi + list(pos)))
                else:
                    kd += struct.pack("<Hhhh", dt, *pos)
            else:
                raise ValueError(typ)
        total_kd += len(kd)
        trailer = keys[-1][0] / 2048.0
        body += b"SEQT" + struct.pack("<HBH", bone, typ, len(keys)) + kd
        body += struct.pack("<f", trailer)
    return struct.pack("<If", total_kd, duration) + bytes(body)

# ---------- STRMANIM ----------
def parse_strmanim(s):
    assert len(s) % SECTOR == 0
    ints = list(struct.unpack_from("<512I", s, 0))
    assert ints[0] == 1, ints[:4]
    nweapon, nspecial = ints[1], ints[2]
    idx, groups = 3, []
    for gi in range(nweapon + nspecial):
        gid = ints[idx]; idx += 1
        npairs = 4 if gi < nweapon else 1
        pairs = []
        for _ in range(npairs):
            pairs.append((ints[idx], ints[idx + 1])); idx += 2
        groups.append({"id": gid, "pairs": pairs, "special": gi >= nweapon})
    assert all(v == 0 for v in ints[idx:]), "header tail nonzero"
    blocks = {}
    for g in groups:
        for off, size in g["pairs"]:
            if off == 0:
                assert size == 0
                continue
            assert s[off:off + 4] == b"ANPK", off
            na = struct.unpack_from("<I", s, off + 4)[0]
            p, anims = off + 8, []
            for _ in range(na):
                anims.append(parse_name_entry(s, p))
                p = anims[-1]["end"]
            assert p == off + size, (off, size, p)
            blocks[off] = anims
    return {"nweapon": nweapon, "groups": groups, "blocks": blocks}

def build_strmanim(parsed, extra_special=None):
    groups = [dict(g, pairs=list(g["pairs"])) for g in parsed["groups"]]
    blocks = dict(parsed["blocks"])
    if extra_special:
        gid, anims = extra_special
        groups.append({"id": gid, "pairs": [(0, 0)], "special": True})
        blocks["new"] = anims
    # layout blocks in group order, sector aligned, header 2048
    cursor = SECTOR
    block_bytes = {}
    for g in groups:
        for pi, (off, size) in enumerate(g["pairs"]):
            if off == 0 and not (extra_special and g is groups[-1]):
                continue
            anims = blocks["new"] if (extra_special and g is groups[-1]) else blocks[off]
            bb = b"ANPK" + struct.pack("<I", len(anims)) + b"".join(
                build_name_entry(a) for a in anims)
            g["pairs"][pi] = (cursor, len(bb))
            block_bytes[cursor] = bb
            cursor += (len(bb) + SECTOR - 1) // SECTOR * SECTOR
    nspecial = sum(1 for g in groups if g["special"])
    ints = [1, parsed["nweapon"], nspecial]
    for g in groups:
        ints.append(g["id"])
        for off, size in g["pairs"]:
            ints += [off, size]
    assert len(ints) <= 512
    header = struct.pack("<%dI" % len(ints), *ints)
    header += b"\x00" * (SECTOR - len(header))
    out = bytearray(header)
    for off in sorted(block_bytes):
        assert len(out) <= off
        out += b"\x00" * (off - len(out))
        out += block_bytes[off]
    out += b"\x00" * ((-len(out)) % SECTOR)
    return bytes(out)

# ---------- authored animation ----------
# 23-track human set, order/types as retail execution anims.
HUMAN_TRACKS = [(1000, 2), (1045, 1), (1094, 1), (1095, 1), (1096, 1),
                (1040, 1), (1001, 1), (1003, 2), (1039, 1), (1020, 1),
                (1021, 1), (1057, 2), (1093, 1), (1074, 1), (1075, 1),
                (1023, 2), (1002, 1), (1019, 1), (1024, 1), (1077, 2),
                (1056, 1), (1073, 1), (1078, 1)]
GROUPS = {
    "spine": [1000, 1045, 1001, 1003],
    "head": [1094, 1095, 1096, 1040],
    "armL": [1039, 1020, 1021, 1057, 1093],
    "armR": [1019, 1024],
    "legL": [1023, 1002, 1056],
    "legR": [1077, 1073, 1074, 1075, 1078],
}
BONE_GROUP = {b: g for g, bs in GROUPS.items() for b in bs}
assert set(BONE_GROUP) == {b for b, _ in HUMAN_TRACKS}

def qmul(a, b):
    ax, ay, az, aw = a; bx, by, bz, bw = b
    return (aw * bx + ax * bw + ay * bz - az * by,
            aw * by - ax * bz + ay * bw + az * bx,
            aw * bz + ax * by - ay * bx + az * bw,
            aw * bw - ax * bx - ay * by - az * bz)

def qaxis(axis, deg):
    h = math.radians(deg) / 2.0
    s = math.sin(h)
    return (axis[0] * s, axis[1] * s, axis[2] * s, math.cos(h))

def base_pose(blocs):
    """Retail stand-idle first frame per bone: (quat_float, pos_int)."""
    for b in blocs:
        for a in b["anims"]:
            if a["name"] == b"BAT_STAND_IDLE_ANIM\x00" and a["typ"] == -23:
                dur, tracks = parse_tracks(a["dec"])
                pose = {}
                for t in tracks:
                    dt, q, pos = track_keys(t)[0]
                    pose[t["bone"]] = (tuple(v / 4096.0 for v in q), pos)
                assert set(pose) == {x for x, _ in HUMAN_TRACKS}, pose.keys()
                return pose
    raise AssertionError("stand idle not found")

# Beat: (time, spine_pitch, spine_twist, head_pitch, armL_pitch,
#        armR_pitch, legL_pitch, legR_pitch, root_dpos)
USE_BEATS = [  # Danny: grab, shove, slam, pull back, slam, drag, kick, settle
    (0.00,   0,  0,  0,   0,   0,   0,   0, (0, 0, 0)),
    (0.97,   6,  4,  4, -18, -18,  -4,   4, (0, 0, 40)),
    (1.60,  14,  8,  8, -34, -30, -10,   8, (0, -20, 130)),
    (2.00,  24, 10, 12, -46, -42, -16,  12, (0, -40, 210)),   # slam 1
    (2.40,  16,  6,  8, -36, -34, -10,   8, (0, -20, 150)),
    (3.20,   4, -4,  2, -20, -18,  -2,   2, (0, 0, 60)),      # pull back
    (3.60,  26, 12, 14, -50, -46, -18,  14, (0, -50, 230)),   # slam 2
    (4.10,  20,  8, 10, -42, -40, -12,  10, (0, -60, 190)),
    (5.00,  16,  4,  8, -30, -28,  -8,   6, (0, -140, 150)),  # drag down
    (5.60,  10,  0,  4, -16, -14,  26,  -4, (0, -120, 110)),  # kick windup
    (6.20,  18,  6,  8, -24, -20, -38,  10, (0, -100, 190)),  # kick
    (7.00,  12,  2,  6, -14, -12,  -6,   4, (0, -80, 130)),
    (8.50,   6,  0,  2,  -6,  -6,  -2,   2, (0, -40, 70)),
    (10.00,  2,  0,  0,  -2,  -2,   0,   0, (0, -10, 30)),
    (11.6667, 0, 0,  0,   0,   0,   0,   0, (0, 0, 0)),
]
DAMAGE_BEATS = [  # victim: held, shoved, impact recoil x2, slide down, still
    (0.00,   0,  0,  0,   0,   0,   0,   0, (0, 0, 0)),
    (0.97,   8, -6,  6,  16,  20,   6,  -6, (0, 0, 30)),
    (1.60,  18, -10, 12, 30,  36,  12, -10, (0, -10, 110)),
    (2.00,  34, -14, 26, 48,  54,  20, -16, (0, -30, 190)),   # impact 1
    (2.40,  24, -10, 18, 38,  42,  14, -12, (0, -40, 150)),
    (3.20,  10, -4,  8,  22,  26,   6,  -4, (0, -30, 80)),
    (3.60,  38, -16, 30, 54,  60,  24, -20, (0, -60, 210)),   # impact 2
    (4.10,  30, -12, 24, 44,  50,  18, -14, (0, -120, 180)),
    (5.00,  26, -8, 20,  36,  40,  22, -10, (0, -300, 160)),  # slide down
    (5.60,  24, -6, 22,  32,  36,  26,  -8, (0, -420, 150)),
    (6.20,  30, -10, 28, 40,  46,  30, -12, (0, -520, 170)),  # kicked
    (7.00,  28, -8, 26,  34,  38,  34, -10, (0, -700, 150)),
    (8.50,  30, -6, 28,  30,  34,  38,  -8, (0, -900, 130)),
    (10.00, 32, -4, 30,  28,  32,  42,  -6, (0, -1020, 120)),
    (11.6667, 34, -4, 32, 26, 30,  44,  -6, (0, -1080, 115)),
]

def author_human(pose, beats, duration):
    times = [b[0] for b in beats]
    assert times[0] == 0 and abs(times[-1] - duration) < 0.01
    tracks = []
    for bone, typ in HUMAN_TRACKS:
        base_q, base_pos = pose[bone]
        grp = BONE_GROUP[bone]
        keys, prev_t = [], 0.0
        for beat in beats:
            t, spine, twist, head, armL, armR, legL, legR, dpos = beat
            if grp == "spine":
                dq = qmul(qaxis((1, 0, 0), spine), qaxis((0, 1, 0), twist))
            elif grp == "head":
                dq = qaxis((1, 0, 0), head)
            elif grp == "armL":
                dq = qaxis((1, 0, 0), armL)
            elif grp == "armR":
                dq = qaxis((1, 0, 0), armR)
            elif grp == "legL":
                dq = qaxis((1, 0, 0), legL)
            else:
                dq = qaxis((1, 0, 0), legR)
            q = qmul(base_q, dq)
            n = math.sqrt(sum(v * v for v in q))
            q = tuple(v / n for v in q)
            dt = int(round((t - prev_t) * 2048)) if keys else int(round(duration * 2048)) \
                if len(beats) == 1 else int(round((times[1] - times[0]) * 2048)) \
                if False else 0
            # first key dt convention: dumpster USE first dt is hold to
            # second key; pose anims use full duration. Use delta to
            # next beat for key0 handled below by shifting.
            keys.append([dt, q, base_pos, t])
            prev_t = t
        # Retail dt convention (dumpster EAT verified): dt[i] is the
        # delta from the previous key, dt[0]=0, sum(dt)=duration.
        for i in range(len(keys)):
            keys[i][0] = 0 if i == 0 else int(round((keys[i][3] - keys[i - 1][3]) * 2048))
        out_keys = []
        for i, (dt, q, pos, t) in enumerate(keys):
            p = None
            if typ == 2:
                p = list(pos) if pos else [0, 0, 0]
                if bone == 1000:
                    d = beats[i][8]
                    p = [p[0] + d[0], p[1] + d[1], p[2] + d[2]]
                p = tuple(p)
            out_keys.append((dt, q, p))
        tracks.append((bone, typ, out_keys))
    return build_anim(duration, tracks)

def author_pose(pose, beat, duration, root_dpos):
    """Single-pose DIE/FALL: typ3 pos tracks + typ1 rot, 2 keys hold
    (dumpster DIE shape)."""
    t, spine, twist, head, armL, armR, legL, legR, _ = beat
    tracks = []
    for bone, typ in HUMAN_TRACKS:
        base_q, base_pos = pose[bone]
        grp = BONE_GROUP[bone]
        ang = {"spine": spine, "head": head, "armL": armL,
               "armR": armR, "legL": legL, "legR": legR}[grp]
        dq = qaxis((1, 0, 0), ang)
        if grp == "spine":
            dq = qmul(dq, qaxis((0, 1, 0), twist))
        q = qmul(base_q, dq)
        n = math.sqrt(sum(v * v for v in q)); q = tuple(v / n for v in q)
        dt = int(round(duration * 2048))
        if typ == 2:
            p = list(base_pos) if base_pos else [0, 0, 0]
            if bone == 1000:
                p = [p[0] + root_dpos[0], p[1] + root_dpos[1], p[2] + root_dpos[2]]
            tracks.append((bone, 3, [(dt, q, tuple(p)), (68, q, tuple(p))]))
        else:
            tracks.append((bone, 1, [(dt, q, None)]))
    return build_anim(duration, tracks)

def author_prop(duration):
    """EAT prop flap: bone 2 typ1, authored shake at slam beats.
    Base quat = dumpster lid closed orientation class (-.5,.5,-.5,.5)
    is a skeleton bind orientation, motion deltas authored here."""
    base_q = (-0.5, 0.5, -0.5, 0.5)
    beats = [(0.0, 0), (0.97, 0), (1.6, -4), (2.0, -22), (2.4, 10),
             (3.2, -2), (3.6, -28), (4.1, 12), (5.0, -8), (5.6, -4),
             (6.2, -18), (7.0, 6), (8.5, -3), (10.0, 0), (duration, 0)]
    keys = []
    for i, (t, ang) in enumerate(beats):
        q = qmul(base_q, qaxis((1, 0, 0), ang))
        dt = 0 if i == 0 else int(round((t - beats[i - 1][0]) * 2048))
        keys.append((dt, q, None))
    return build_anim(duration, [(2, 1, keys)])

def gate_test(blocs, strm, pose):
    """GATE: authored test anim imported into copies of both
    containers, re-parsed and validated vs dumpster structure."""
    test_dec = author_human(pose, USE_BEATS[:4] + [(4.0, 0, 0, 0, 0, 0, 0, 0, (0, 0, 0))], 4.0)
    dur, tracks = validate_anim(test_dec, "test")
    assert dur == 4.0 and len(tracks) == 23
    assert [(t["bone"], t["typ"]) for t in tracks] == HUMAN_TRACKS
    # dumpster structural comparison
    dump = None
    for g in strm["groups"]:
        if g["id"] == 61:
            dump = strm["blocks"][g["pairs"][0][0]]
    assert dump and len(dump) == 3
    for a in dump:
        d2, tr2 = validate_anim(a["dec"], a["name"])
        assert len(tr2) == 23
        assert {t["bone"] for t in tr2} == {b for b, _ in HUMAN_TRACKS}
    # import into IFP copy
    blocs2 = [{"name": b["name"], "anims": list(b["anims"])} for b in blocs]
    blocs2.append({"name": b"vending_test\x00",
                   "anims": [make_entry("EAT_VENDING_TEST", -23, test_dec)]})
    raw2 = build_ifp(blocs2)
    reparsed = parse_ifp(raw2)
    assert reparsed[-1]["anims"][0]["dec"] == test_dec
    assert z2hm_unpack(z2hm_pack(raw2)) == raw2
    # import into STRMANIM copy as special group
    s2 = build_strmanim(strm, extra_special=(67, [
        make_entry("BAT_USE_EXECUTE_ENVIRONMENTAL_VENDING", -23, test_dec)]))
    reparsed_s = parse_strmanim(s2)
    assert reparsed_s["groups"][-1]["id"] == 67
    off = reparsed_s["groups"][-1]["pairs"][0][0]
    assert reparsed_s["blocks"][off][0]["dec"] == test_dec
    print("GATE test anim import: IFP+STRMANIM copies reparse OK, "
          "23 tracks, unit quats, dumpster structure match", flush=True)
    return {"test_anim_raw": len(test_dec), "dumpster_anims": len(dump)}

# ---------- ENTINST (own parser, stage3 method) ----------
def _padded(b, p):
    z = b.find(b"\x00", p); assert z >= 0
    s = b[p:z].decode("latin1"); end = z + 1
    while end % 4:
        assert b[end:end + 1] == b"p", (p, end)
        end += 1
    return s, end

def parse_entinst(b):
    n = struct.unpack_from("<I", b, 0)[0]
    sizes = [struct.unpack_from("<I", b, 4 + 4 * i)[0] for i in range(n)]
    off, recs = 4 + 4 * n, []
    for sz in sizes:
        rec, p = b[off:off + sz], 0
        name, p = _padded(rec, p)
        internal, p = _padded(rec, p)
        pos = list(struct.unpack_from("<3f", rec, p)); p += 12
        rot = list(struct.unpack_from("<4f", rec, p)); p += 16
        cls, p = _padded(rec, p)
        params = []
        while p < sz:
            pid = rec[p:p + 4]; p += 4
            typ_raw = rec[p:p + 4]
            typ = typ_raw.split(b"\x00")[0].decode("latin1"); p += 4
            if typ == "flo":
                val = struct.unpack_from("<f", rec, p)[0]; p += 4
            elif typ in ("boo", "int"):
                val = struct.unpack_from("<I", rec, p)[0]; p += 4
            elif typ == "str":
                val, p = _padded(rec, p)
            else:
                raise ValueError((typ, name))
            params.append([pid, typ_raw, typ, val])
        assert p == sz
        recs.append({"name": name, "internal": internal, "pos": pos,
                     "rot": rot, "cls": cls, "params": params, "off": off})
        off += sz
    assert off == len(b)
    return recs

def _enc_str(s):
    b = s.encode("latin1") + b"\x00"
    while len(b) % 4: b += b"p"
    return b

def build_entinst(recs):
    bins = []
    for r in recs:
        e = bytearray()
        e += _enc_str(r["name"]); e += _enc_str(r["internal"])
        e += struct.pack("<3f", *r["pos"]); e += struct.pack("<4f", *r["rot"])
        e += _enc_str(r["cls"])
        for pid, typ_raw, typ, val in r["params"]:
            e += pid; e += typ_raw
            if typ == "flo": e += struct.pack("<f", val)
            elif typ in ("boo", "int"): e += struct.pack("<I", val)
            else: e += _enc_str(val)
        bins.append(bytes(e))
    return (struct.pack("<I", len(bins))
            + b"".join(struct.pack("<I", len(x)) for x in bins)
            + b"".join(bins))

def transform_entinst(d):
    recs = parse_entinst(d)
    assert build_entinst(recs) == d, "ENTINST round-trip FAIL - ABORT"
    assert not any("vending" in r["name"].lower() for r in recs)
    # stage3 dumpster pair must be at authored aisle placement
    ex = [r for r in recs if r["internal"] == "Executor_(envex)02"][0]
    ob = [r for r in recs if r["internal"] == "dumpster_execution"][0]
    assert RELAX or (abs(ob["pos"][0] - 54.2) < 0.01 and abs(ob["pos"][1] - 36.0) < 0.01), ob["pos"]
    # authored vending pair: same aisle, y=44, retail rotation/heights,
    # exact executor-object offset from retail dumpster pair.
    dx = ex["pos"][0] - ob["pos"][0]; dy = ex["pos"][1] - ob["pos"][1]
    dz = ex["pos"][2] - ob["pos"][2]
    obj_pos = [54.2, 44.0, ob["pos"][2]]
    exe_pos = [obj_pos[0] + dx, obj_pos[1] + dy, obj_pos[2] + dz]
    import copy
    new_ex = copy.deepcopy(ex)
    new_ex["internal"] = "Executor_(envex)06"
    new_ex["pos"] = exe_pos
    pvals = [(t, v) for _, _, t, v in new_ex["params"]]
    assert pvals[0] == ("int", 15) and pvals[1] == ("str", "dumpster_execution")
    new_ex["params"][0][3] = 21            # VENDING env-exec type (ELF order)
    new_ex["params"][1][3] = "vending_execution"
    new_ex["params"][-1][3] = "EAT_VENDING_ENV_EXEC"
    new_ob = copy.deepcopy(ob)
    new_ob["name"] = "vending_execution"
    new_ob["internal"] = "vending_execution"
    new_ob["pos"] = obj_pos
    recs2 = recs + [new_ex, new_ob]
    out = build_entinst(recs2)
    chk = parse_entinst(out)
    assert build_entinst(chk) == out and len(chk) == len(recs) + 2
    assert chk[-2]["params"][0][3] == 21
    assert chk[-1]["name"] == "vending_execution"
    # all prior records unchanged
    for a, b in zip(recs, chk):
        assert a["name"] == b["name"] and a["pos"] == b["pos"] and a["params"] == b["params"]
    return out, {"records_before": len(recs), "records_after": len(chk),
                 "object_pos": obj_pos, "executor_pos": exe_pos,
                 "env_exec_type": 21, "round_trip": True}

# ---------- PMLC MODELS graft (stage5 append-at-reloc method) ----------
class PMLC:
    def __init__(self, raw):
        self.raw = bytes(raw)
        (self.magic, self.version, self.size, self.reloc_off,
         self.reloc_off_dup, self.count) = struct.unpack_from("<4s5I", raw, 0)
        assert self.magic == b"PMLC" and self.size == len(raw)
        assert self.reloc_off == self.reloc_off_dup
        assert self.reloc_off + self.count * 4 == len(raw)
        self.reloc = list(struct.unpack_from("<%dI" % self.count, raw, self.reloc_off))
        self.obj = bytearray(raw[:self.reloc_off])
        self.nodes = self._parse_nodes()
    def u32(self, o): return struct.unpack_from("<I", self.obj, o)[0]
    def _parse_nodes(self):
        rel, ro, nodes = set(self.reloc), self.reloc_off, []
        for o in range(0x18, ro - 15, 4):
            if o not in rel or o + 4 not in rel or o + 8 not in rel: continue
            if self.u32(o + 12) != 0: continue
            nxt, prev, pay = self.u32(o), self.u32(o + 4), self.u32(o + 8)
            if not (0 <= nxt < ro and 0 <= prev < ro) or nxt % 4 or prev % 4: continue
            if self.u32(nxt + 4) == o and self.u32(prev) == o:
                nodes.append((o, nxt, prev, pay))
        nodes.sort(key=lambda t: t[3])
        return nodes
    def rebuild(self):
        reloc = sorted(self.reloc); reloc_off = len(self.obj)
        total = reloc_off + len(reloc) * 4
        out = bytearray(total); out[0:reloc_off] = self.obj
        struct.pack_into("<4s5I", out, 0, self.magic, self.version, total,
                         reloc_off, reloc_off, len(reloc))
        if reloc:
            struct.pack_into("<%dI" % len(reloc), out, reloc_off, *reloc)
        return bytes(out)

def find_chunk(p, needle):
    st = p.nodes[-1][3]
    for i, (o, n, pr, pay) in enumerate(p.nodes):
        end = p.nodes[i + 1][3] if i + 1 < len(p.nodes) else p.reloc_off
        if needle in p.obj[pay:end]:
            return i
        for f in p.reloc:
            if pay <= f < end:
                v = p.u32(f)
                if st <= v < p.reloc_off:
                    e = p.obj.find(b"\x00", v)
                    if bytes(p.obj[v:e]) == needle:
                        return i
    return None

def graft_chunk(retail_raw, donor_raw, donor_idx, renames):
    r, p = PMLC(retail_raw), PMLC(donor_raw)
    assert donor_idx + 1 < len(p.nodes)
    pay, end = p.nodes[donor_idx][3], p.nodes[donor_idx + 1][3]
    size = end - pay
    lo = min(p.u32(pay + 0x14), p.u32(pay + 0x18))
    hi = max(p.u32(pay + 0x14), p.u32(pay + 0x18))
    assert hi + 0x20 == pay and lo <= pay and (pay - lo) % 0x20 == 0
    chain_bytes = pay - lo
    # stage5 graft left obj unaligned; pad to 16 before appending
    base_obj = bytes(r.obj) + b"\x00" * ((-len(r.obj)) % 0x10)
    X = len(base_obj); assert X % 0x10 == 0
    pn = X + chain_bytes
    tail = size - 0x20
    proto_st = p.nodes[-1][3]
    literals, addr_of = [], {}
    for f in sorted(p.reloc):
        if pay <= f < end:
            v = p.u32(f)
            # string-table refs: after stage5 graft the table is no
            # longer at the tail, so detect printable NUL-terminated
            # strings outside the donor chunk/chain as well
            is_str = False
            if v >= proto_st:
                is_str = True
            elif not (lo <= v < end) and 0 < v < p.reloc_off:
                e0 = p.obj.find(b"\x00", v)
                if 0 < e0 - v <= 64 and all(32 <= c < 127 for c in p.obj[v:e0]):
                    is_str = True
            if is_str and v not in addr_of:
                e = p.obj.find(b"\x00", v); assert e >= 0
                s = bytes(p.obj[v:e + 1])
                for old, new in renames.items():
                    if s == old + b"\x00":
                        s = new + b"\x00"
                literals.append((v, s)); addr_of[v] = None
    str_base = pn + size
    lit = bytearray()
    for v, s in literals:
        addr_of[v] = str_base + len(lit); lit += s
    lit += b"\x00" * ((-len(lit)) % 4)
    node_off = str_base + len(lit)
    def remap(v, where):
        if pay <= v < end: return pn + (v - pay)
        if lo <= v < pay: return X + (v - lo)
        if v in addr_of: return addr_of[v]
        raise AssertionError("%s pointer 0x%X unaccounted" % (where, v))
    chain = bytearray(p.obj[lo:pay])
    for f in p.reloc:
        if lo <= f < pay:
            struct.pack_into("<I", chain, f - lo, remap(p.u32(f), "chain"))
    body = bytearray(p.obj[pay:end])
    # inline model-name renames (same-or-shorter, NUL padded)
    for old, new in renames.items():
        start = 0
        while True:
            j = body.find(old + b"\x00", start)
            if j < 0: break
            assert len(new) <= len(old), (old, new)
            body[j:j + len(old) + 1] = new + b"\x00" * (len(old) - len(new) + 1)
            start = j + len(old) + 1
    interior = [f for f in p.reloc if pay <= f < end]
    for f in interior:
        o = f - pay
        if o >= tail: continue
        v = p.u32(f)
        if end - 0x20 <= v <= end:
            # pointer into own tail descriptor / chunk end: keep
            # relative position in the grafted copy
            struct.pack_into("<I", body, o, pn + (v - pay))
        else:
            struct.pack_into("<I", body, o, remap(v, "payload"))
    body[tail:] = struct.pack("<IIIIIIII", pn + 0x14, pn + 0x14,
                              pn + 0xE0, pn + 0x3D0, pn, 0, 3, 0)
    head = r.u32(0x24); list_last = r.nodes[-1][0]
    node = struct.pack("<IIII", head, list_last, pn, 0)
    obj = bytearray(base_obj) + chain + body + lit + node
    struct.pack_into("<I", obj, list_last, node_off)
    struct.pack_into("<I", obj, head + 4, node_off)
    reloc = list(r.reloc)
    reloc += [f - lo + X for f in p.reloc if lo <= f < pay]
    reloc += [f - pay + pn for f in interior if f - pay < tail]
    reloc += [pn + tail + k for k in (0x00, 0x04, 0x08, 0x0C, 0x10)]
    reloc += [node_off, node_off + 4, node_off + 8]
    reloc = sorted(reloc)
    reloc_off = len(obj); total = reloc_off + len(reloc) * 4
    out = bytearray(total); out[:reloc_off] = obj
    struct.pack_into("<4s5I", out, 0, b"PMLC", r.version, total,
                     reloc_off, reloc_off, len(reloc))
    struct.pack_into("<%dI" % len(reloc), out, reloc_off, *reloc)
    info = {"donor_chunk": donor_idx, "chunk_bytes": size,
            "strings": [s[:-1].decode("latin1") for _, s in literals],
            "chunks_before": len(r.nodes), "chunks_after": len(r.nodes) + 1,
            "reloc_before": len(r.reloc), "reloc_after": len(reloc)}
    return bytes(out), info

def validate_pmlc(raw, expect_chunks, source_raw):
    p = PMLC(raw)
    assert p.reloc == sorted(p.reloc) and len(set(p.reloc)) == len(p.reloc)
    assert all(0 <= f < p.reloc_off and f % 4 == 0 for f in p.reloc)
    assert all(p.u32(f) < p.reloc_off for f in p.reloc)
    assert len(p.nodes) == expect_chunks, (len(p.nodes), expect_chunks)
    old = PMLC(source_raw)
    changed = [i for i in range(len(old.obj)) if p.obj[i] != old.obj[i]]
    assert len(changed) <= 0x20, changed[:20]
    assert p.rebuild() == raw
    return {"changed_existing_bytes": len(changed)}

# ---------- ENTTDATA / COL ----------
def transform_enttdata(b):
    text = b.decode("latin1")
    assert "RECORD vending_execution" not in text
    assert "RECORD dumpster_execution" in text
    assert RELAX or "RECORD Desert_Eagle_(CT)" in text  # stage5 preserved
    rec = ("RECORD vending_execution\r\n"
           "    CLASS EC_BASIC\r\n"
           "    ANIMATION_BLOCK vending\r\n"
           "    MODEL vending_execution\r\n"
           "    COLLISION_DATA vending_execution\r\n"
           "    LOD_DATA 0,40,0,-1\r\n"
           "    MATERIAL MATERIAL_METAL_CONTAINER\r\n"
           "    ARMOUR_CLASS ARM_INVULNERABLE\r\n"
           "    HIT_POINTS 100\r\n"
           "    LOCKED \r\n"
           "END\r\n")
    out = text
    if not out.endswith("\r\n\r\n"):
        out += "\r\n"
    out += rec + "\r\n"
    return out.encode("latin1"), {"record_bytes": len(rec)}

def transform_col(b):
    count = struct.unpack_from("<I", b, 0)[0]
    assert b"vending_execution" not in b
    i = b.find(b"Home_Box_rotten_(O)\x00")
    assert i > 0
    # entry = name padded to 4 + 300B data (next entry film_projector)
    entry_start = i
    name_padded = (len(b"Home_Box_rotten_(O)") + 1 + 3) // 4 * 4
    j = b.find(b"Home_Fridge_rotten\x00", i)
    assert j > i
    entry = bytearray(b[entry_start:j])
    assert len(entry) == 320, len(entry)
    new_name = b"vending_execution\x00"
    entry[:name_padded] = new_name + b"p" * (name_padded - len(new_name))
    out = bytearray(b) + entry
    struct.pack_into("<I", out, 0, count + 1)
    assert bytes(out[4:len(b)]) == b[4:]
    assert b"vending_execution\x00" in bytes(out)
    return bytes(out), {"count_before": count, "count_after": count + 1,
                        "entry_bytes": len(entry)}

# ---------- ISO9660 ----------
def iso_index(f):
    f.seek(16 * SECTOR); pvd = f.read(SECTOR)
    assert pvd[1:6] == b"CD001" and pvd[0] == 1
    volume_space = struct.unpack_from("<I", pvd, 80)[0]
    root = pvd[156:156 + 34]; records = {}
    def parse(extent, size, path=""):
        off = 0; f.seek(extent * SECTOR); buf = f.read(size)
        while off < size:
            ln = buf[off]
            if ln == 0:
                off = ((off // SECTOR) + 1) * SECTOR; continue
            rec = buf[off:off + ln]
            ext = struct.unpack_from("<I", rec, 2)[0]
            sz = struct.unpack_from("<I", rec, 10)[0]
            flags, nl = rec[25], rec[32]
            name = rec[33:33 + nl].decode("ascii", "replace")
            if name not in ("\x00", "\x01"):
                p = path + name
                records[p.upper()] = [extent * SECTOR + off, ext, sz, bool(flags & 2)]
                if flags & 2: parse(ext, sz, p + "/")
            off += ln
    parse(struct.unpack_from("<I", root, 2)[0], struct.unpack_from("<I", root, 10)[0])
    return records, volume_space

def read_rec(f, records, suffix):
    hits = [k for k in records if k.endswith(suffix)]
    assert len(hits) == 1, (suffix, hits)
    k = hits[0]; _, ext, sz, _ = records[k]
    f.seek(ext * SECTOR)
    return k, ext, sz, f.read(sz)

def free_gaps(records, volume_space):
    spans = [(0, 25)]
    for off, ext, sz, is_dir in records.values():
        if sz > 0 and ext:
            spans.append((ext, ext + (sz + SECTOR - 1) // SECTOR))
    spans.sort(); merged = []
    for s, e in spans:
        if merged and s <= merged[-1][1]:
            merged[-1] = (merged[-1][0], max(merged[-1][1], e))
        else:
            merged.append((s, e))
    gaps, prev = [], merged[0][1]
    for s, e in merged[1:]:
        if s > prev: gaps.append((prev, s))
        prev = max(prev, e)
    if prev < volume_space: gaps.append((prev, volume_space))
    return gaps

def both32(n): return struct.pack("<I", n) + struct.pack(">I", n)

def diff_ranges(a_path, b_path):
    ranges, off = [], 0
    with open(a_path, "rb") as a, open(b_path, "rb") as b:
        while True:
            ca, cb = a.read(8 * 1024 * 1024), b.read(8 * 1024 * 1024)
            if not ca: break
            assert len(ca) == len(cb)
            if ca != cb:
                start = None
                for i in range(len(ca)):
                    if ca[i] != cb[i] and start is None: start = off + i
                    elif ca[i] == cb[i] and start is not None:
                        ranges.append((start, off + i)); start = None
                if start is not None: ranges.append((start, off + len(ca)))
            off += len(ca)
    merged = []
    for s, e in ranges:
        if merged and s - merged[-1][1] < 4096:
            merged[-1] = (merged[-1][0], e)
        else:
            merged.append((s, e))
    return merged

def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--source-iso", default=DEF_SOURCE)
    ap.add_argument("--cheats-iso", default=DEF_CHEATS)
    ap.add_argument("--out", default=DEF_OUT)
    ap.add_argument("--report", default=DEF_REPORT)
    ap.add_argument("--local-test", action="store_true",
                    help="skip Neptune hash/preservation asserts (local test only)")
    args = ap.parse_args()
    global RELAX; RELAX = args.local_test
    if os.path.exists(args.out):
        print("ABORT exists, not overwriting:", args.out); return 2
    if not args.local_test:
        assert os.path.getsize(args.source_iso) == EXPECT_SIZE
    src_sha = sha256_file(args.source_iso)
    print("source sha256", src_sha, flush=True)
    if not args.local_test:
        assert src_sha == EXPECT_STAGE5_SHA, "stage5 hash mismatch - ABORT"
        assert sha256_file(args.cheats_iso) == EXPECT_CHEATS_SHA

    with open(args.source_iso, "rb") as f:
        records, volume_space = iso_index(f)
        print("iso entries", len(records), "volume_space", volume_space, flush=True)
        files = {}
        for key, suffix in [
                ("mls", "A07_2T/A07_2T.MLS;1"), ("entt", "A07_2T/ENTTDATA.INI;1"),
                ("models", "A07_2T/MODELS.DFF;1"), ("txd", "A07_2T/TEXPS2.TXD;1"),
                ("weap", "A07_2T/WEAPONS.INI;1"), ("entinst", "A07_2T/ENTINST.BIN;1"),
                ("ifp", "A07_2T/ALLANIMS.IFP;1"), ("strm", "A07_2T/STRMANIM.BIN;1"),
                ("col", "A07_2T/COL.COL;1"), ("neo", "INITSCR/NEOMENU.TXT;1"),
                ("lvlsetup", "GLOBAL/LVLSETUP.INI;1")]:
            k, ext, sz, data = read_rec(f, records, suffix)
            files[key] = {"path": k, "extent": ext, "size": sz, "data": data,
                          "rec_off": records[k][0],
                          "capacity": ((sz + SECTOR - 1) // SECTOR) * SECTOR}
            print(key, k, "extent", ext, "size", sz,
                  "sha256", sha256_bytes(data)[:16], flush=True)
        elf_k, elf_ext, elf_sz, elf_data = read_rec(f, records, "SLUS_216.13;1")
        def elf_word(va):
            return struct.unpack_from("<I", elf_data, va - 0x100000 + 0x1000)[0]
        gate_word = elf_word(0x228380)
        cheat_words = {hex(va): elf_word(va) for va in CHEAT_WORDS}
        for nm in (b"BAT_USE_EXECUTE_ENVIRONMENTAL_VENDING",
                   b"BAT_DAMAGE_EXECUTE_ENVIRONMENTAL_VENDING",
                   b"BAT_DIE_EXECUTE_ENVIRONMENTAL_VENDING",
                   b"BAT_FALL_DIE_POSE_ENVIRONMENTAL_VENDING"):
            assert nm in elf_data, nm
    if not args.local_test:
        assert sha256_bytes(files["mls"]["data"]) == EXPECT_MLS_SHA, "stage5 MLS missing"
        assert sha256_bytes(files["entinst"]["data"]).startswith(EXPECT_ENTINST_SHA_PREFIX)
        assert sha256_bytes(files["neo"]["data"]) == EXPECT_NEOMENU_SHA
        assert gate_word == 0, "decap NOP missing"
        for va, exp in CHEAT_WORDS.items():
            assert cheat_words[hex(va)] == exp, ("cheat word", hex(va))
        colramp = [l.strip() for l in files["lvlsetup"]["data"].decode("ascii", "replace").splitlines()
                   if l.strip().upper().startswith("EXECUTION_COLRAMP_TEXTURE")]
        assert len(colramp) == 1 and colramp[0][len("EXECUTION_COLRAMP_TEXTURE"):].strip().lstrip("=").strip() == ""
        assert b"FIRE_DESERTEAGLE" in files["weap"]["data"]

    # ---- GATE 1: unmodified container round-trips byte-stable ----
    ifp_raw = z2hm_unpack(files["ifp"]["data"])
    assert z2hm_pack(ifp_raw) == files["ifp"]["data"], "IFP Z2HM repack FAIL - STOP"
    blocs = parse_ifp(ifp_raw)
    assert build_ifp(blocs) == ifp_raw, "IFP round-trip FAIL - STOP"
    print("GATE IFP round-trip byte-identical: %d blocs, %d anims"
          % (len(blocs), sum(len(b["anims"]) for b in blocs)), flush=True)
    strm = parse_strmanim(files["strm"]["data"])
    assert build_strmanim(strm) == files["strm"]["data"], "STRMANIM round-trip FAIL - STOP"
    print("GATE STRMANIM round-trip byte-identical: %d groups, %d blocks"
          % (len(strm["groups"]), len(strm["blocks"])), flush=True)
    assert not any(g["id"] == 67 for g in strm["groups"])
    pose = base_pose(blocs)
    gate_info = gate_test(blocs, strm, pose)  # GATE 2: authored test import

    # ---- authored vending anim set ----
    dur = 11.6667
    use_dec = author_human(pose, USE_BEATS, dur)
    dmg_dec = author_human(pose, DAMAGE_BEATS, dur)
    die_dec = author_pose(pose, DAMAGE_BEATS[-1], 0.5333, (0, -1080, 115))
    fall_dec = author_pose(pose, (0, 42, -6, 38, 34, 38, 52, -10, (0, 0, 0)),
                           0.0333, (0, -1150, 130))
    eat_dec = author_prop(dur)
    for label, dec in (("use", use_dec), ("damage", dmg_dec), ("die", die_dec),
                       ("fall", fall_dec), ("eat", eat_dec)):
        validate_anim(dec, label)
    print("authored anims raw bytes: use=%d damage=%d die=%d fall=%d eat=%d"
          % (len(use_dec), len(dmg_dec), len(die_dec), len(fall_dec), len(eat_dec)),
          flush=True)

    # STRMANIM special group 67
    new_strm = build_strmanim(strm, extra_special=(67, [
        make_entry("BAT_DAMAGE_EXECUTE_ENVIRONMENTAL_VENDING", -23, dmg_dec),
        make_entry("BAT_USE_EXECUTE_ENVIRONMENTAL_VENDING", -23, use_dec),
        make_entry("BAT_DIE_EXECUTE_ENVIRONMENTAL_VENDING", -23, die_dec)]))
    chk = parse_strmanim(new_strm)
    assert chk["groups"][-1]["id"] == 67
    off67 = chk["groups"][-1]["pairs"][0][0]
    assert [a["name"] for a in chk["blocks"][off67]] == [
        b"BAT_DAMAGE_EXECUTE_ENVIRONMENTAL_VENDING\x00",
        b"BAT_USE_EXECUTE_ENVIRONMENTAL_VENDING\x00",
        b"BAT_DIE_EXECUTE_ENVIRONMENTAL_VENDING\x00"]
    # prior STRMANIM blocks byte-identical content
    for g_old, g_new in zip(strm["groups"], chk["groups"]):
        for (o1, s1), (o2, s2) in zip(g_old["pairs"], g_new["pairs"]):
            if o1:
                assert files["strm"]["data"][o1:o1 + s1] == new_strm[o2:o2 + s2]

    # IFP: PlayerAnims DIE+FALL, new vending BLOC with EAT
    blocs2 = [{"name": b["name"], "anims": list(b["anims"])} for b in blocs]
    player = [b for b in blocs2 if b["name"] == b"PlayerAnims\x00"][0]
    assert not any(b"VENDING" in a["name"] and b"IDLE" not in a["name"]
                   for b in blocs2 for a in b["anims"])
    player["anims"].append(make_entry(
        "BAT_DIE_EXECUTE_ENVIRONMENTAL_VENDING", -23, die_dec))
    player["anims"].append(make_entry(
        "BAT_FALL_DIE_POSE_ENVIRONMENTAL_VENDING", -23, fall_dec))
    blocs2.append({"name": b"vending\x00", "anims": [
        make_entry("EAT_VENDING_ENV_EXEC", -1, eat_dec)]})
    new_ifp_raw = build_ifp(blocs2)
    assert parse_ifp(new_ifp_raw)[-1]["anims"][0]["dec"] == eat_dec
    new_ifp = z2hm_pack(new_ifp_raw)
    print("ALLANIMS.IFP %d -> %d bytes (raw %d -> %d)"
          % (len(files["ifp"]["data"]), len(new_ifp), len(ifp_raw), len(new_ifp_raw)),
          flush=True)
    print("STRMANIM.BIN %d -> %d bytes" % (len(files["strm"]["data"]), len(new_strm)),
          flush=True)

    # ---- prop model graft ----
    models_raw = z2hm_unpack(files["models"]["data"])
    assert z2hm_pack(models_raw) == files["models"]["data"], "MODELS Z2HM gate"
    mp = PMLC(models_raw)
    assert mp.rebuild() == models_raw, "PMLC round-trip FAIL - STOP"
    print("GATE PMLC round-trip byte-identical: %d chunks" % len(mp.nodes), flush=True)
    assert find_chunk(mp, b"vending_execution") is None
    assert RELAX or find_chunk(mp, b"Desert_Eagle_(CT)") is not None
    donor_idx = find_chunk(mp, b"Home_Box_rotten_(O)")
    assert donor_idx is not None
    grafted_raw, graft_info = graft_chunk(models_raw, models_raw, donor_idx, {
        b"Home_Box_rotten_(O)": b"vending_execution",
        b"Home_Box_rotten_L0": b"vending_exec_L0",
        b"Home_Box_rotten_L1": b"vending_exec_L1",
        b"Home_Box_rotten_L2": b"vending_exec_L2",
        b"BoneHingeLid": b"VendingHinge",
        b"Box01-_ColMesh01": b"vending_ColMesh",
        b"home_box_rotten": b"sprunk2dirty",
    })
    graft_info.update(validate_pmlc(grafted_raw, graft_info["chunks_after"], models_raw))
    gp = PMLC(grafted_raw)
    assert find_chunk(gp, b"vending_execution") is not None
    assert find_chunk(gp, b"dumpster_execution") is not None
    assert find_chunk(gp, b"Home_Box_rotten_(O)") is not None
    assert RELAX or find_chunk(gp, b"Desert_Eagle_(CT)") is not None
    new_models = z2hm_pack(grafted_raw)
    print("MODELS.DFF %d -> %d bytes, chunks %d -> %d, strings %s"
          % (len(files["models"]["data"]), len(new_models),
             graft_info["chunks_before"], graft_info["chunks_after"],
             graft_info["strings"]), flush=True)
    # sprunk2dirty texture already in TEXPS2 (no TXD edit)
    txd_raw = z2hm_unpack(files["txd"]["data"])
    assert b"sprunk2dirty\x00" in txd_raw
    assert RELAX or b"CJ_DESERTEAGLE\x00" in txd_raw

    new_entt, entt_info = transform_enttdata(files["entt"]["data"])
    new_entinst, entinst_info = transform_entinst(files["entinst"]["data"])
    new_col, col_info = transform_col(files["col"]["data"])

    # ---- ISO write: in place within slack, else relocate to tail gap ----
    new_files = {"ifp": new_ifp, "strm": new_strm, "models": new_models,
                 "entt": new_entt, "entinst": new_entinst, "col": new_col}
    gaps = free_gaps(records, volume_space)
    print("free gaps (sectors):", gaps, flush=True)
    big = max(gaps, key=lambda g: g[1] - g[0])
    alloc, cursor = {}, big[0]
    for k, data in new_files.items():
        if len(data) > files[k]["capacity"]:
            need = (len(data) + SECTOR - 1) // SECTOR
            alloc[k] = cursor; cursor += need
            print("relocate %s -> sector %d (%d sec)" % (k, alloc[k], need), flush=True)
        else:
            print("in place %s (%d <= capacity %d)" % (k, len(data), files[k]["capacity"]),
                  flush=True)
    assert cursor <= big[1], ("tail gap too small", big, cursor)

    shutil.copyfile(args.source_iso, args.out)
    writes = []
    with open(args.out, "r+b") as f:
        def write_at(off, data, label):
            f.seek(off); f.write(data); writes.append((label, off, len(data)))
        for k, data in new_files.items():
            if k in alloc:
                padded = data + b"\x00" * ((-len(data)) % SECTOR)
                write_at(alloc[k] * SECTOR, padded, k + "_relocated")
                write_at(files[k]["rec_off"] + 2, both32(alloc[k]), k + "_dirextent")
            else:
                write_at(files[k]["extent"] * SECTOR, data, k)
            write_at(files[k]["rec_off"] + 10, both32(len(data)), k + "_dirsize")
        f.flush(); os.fsync(f.fileno())
    assert os.path.getsize(args.out) == os.path.getsize(args.source_iso)

    # ---- verify output ----
    with open(args.out, "rb") as f:
        rec2, vol2 = iso_index(f)
        assert vol2 == volume_space and set(rec2) == set(records)
        changed_paths = {files[k]["path"] for k in new_files}
        for k, data in new_files.items():
            _, ext, sz, got = read_rec(f, rec2, files[k]["path"])
            assert got == data and sz == len(data), (k, sz, len(data))
        with open(args.source_iso, "rb") as sf:
            for path, (off, ext, sz, is_dir) in rec2.items():
                if is_dir or path in changed_paths: continue
                assert (ext, sz) == (records[path][1], records[path][2]), path
                f.seek(ext * SECTOR); sf.seek(ext * SECTOR)
                assert f.read(sz) == sf.read(sz), ("unchanged file differs", path)
        spans = sorted((ext, ext + (sz + SECTOR - 1) // SECTOR, path)
                       for path, (off, ext, sz, is_dir) in rec2.items()
                       if not is_dir and sz > 0)
        for i in range(1, len(spans)):
            assert spans[i][0] >= spans[i - 1][1], ("extent overlap", spans[i - 1], spans[i])
        assert spans[-1][1] <= volume_space
        for k in new_files:
            f.seek(files[k]["rec_off"]); raw = f.read(34)
            assert struct.unpack_from("<I", raw, 2)[0] == struct.unpack_from(">I", raw, 6)[0]
            assert struct.unpack_from("<I", raw, 10)[0] == struct.unpack_from(">I", raw, 14)[0]
    print("output ISO verification: all files accounted, no overlaps", flush=True)

    out_sha = sha256_file(args.out)
    print("patched sha256", out_sha, flush=True)
    assert sha256_file(args.source_iso) == src_sha, "source changed!"
    ranges = diff_ranges(args.source_iso, args.out)
    print("diff vs stage5 ranges:", ranges, flush=True)
    for s, e in ranges:
        assert any(s < off + ln and off < e for _, off, ln in writes), \
            ("diff outside intended writes", s, e)
    report = {
        "stage": "6 ORIGINAL vending execution recreation - BUILD+STAGE ONLY, not installed, not beta restoration",
        "source_stage5": args.source_iso, "source_sha256": src_sha,
        "patched": args.out, "patched_sha256": out_sha,
        "size": os.path.getsize(args.out),
        "gate": gate_info,
        "anims": {"duration": dur, "use_raw": len(use_dec), "damage_raw": len(dmg_dec),
                  "die_raw": len(die_dec), "fall_raw": len(fall_dec),
                  "eat_raw": len(eat_dec),
                  "strmanim_special_id": 67, "env_exec_type": 21},
        "ifp": {"size_before": len(files["ifp"]["data"]), "size_after": len(new_ifp),
                "extent": alloc.get("ifp", files["ifp"]["extent"])},
        "strmanim": {"size_before": len(files["strm"]["data"]), "size_after": len(new_strm),
                     "extent": alloc.get("strm", files["strm"]["extent"])},
        "models": dict(graft_info, size_before=len(files["models"]["data"]),
                       size_after=len(new_models),
                       extent=alloc.get("models", files["models"]["extent"])),
        "enttdata": dict(entt_info, size_after=len(new_entt),
                         extent=alloc.get("entt", files["entt"]["extent"])),
        "entinst": dict(entinst_info, size_after=len(new_entinst),
                        extent=alloc.get("entinst", files["entinst"]["extent"])),
        "col": dict(col_info, size_after=len(new_col),
                    extent=alloc.get("col", files["col"]["extent"])),
        "free_gaps_sectors": gaps, "volume_space_sectors": volume_space,
        "diff_ranges_vs_stage5": ranges, "writes": writes,
        "preserved": {"decap_gate_word": gate_word, "cheat_words": cheat_words,
                      "mls_sha256": sha256_bytes(files["mls"]["data"]),
                      "neomenu_sha256": sha256_bytes(files["neo"]["data"])},
        "risks": ["EnvExec type 21 + STRMANIM special id 67 inferred from ELF order, unproven",
                  "authored anim poses unproven visually; bone-group mapping inferred",
                  "prop geometry is retextured hinged Home_Box openable, not a modelled vending machine",
                  "placement authored in auditorium west aisle; camera/lure behaviour unproven",
                  "UDF bridge structures not updated; ISO9660 re-pointed",
                  "no vending SFX entries added (retail has none); engine may use generic/env sounds"],
        "hardware_test": "PENDING - not installed, not claimed working",
    }
    with open(args.report, "w") as fh:
        json.dump(report, fh, indent=1, default=str)
    print("report", args.report, flush=True)
    print("BUILD_OK stage6 vending recreation - hardware test PENDING, not claimed working")
    return 0

if __name__ == "__main__":
    raise SystemExit(main())
