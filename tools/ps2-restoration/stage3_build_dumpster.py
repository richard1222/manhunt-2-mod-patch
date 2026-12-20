#!/usr/bin/env python3
"""Stage 3 Manhunt 2 dumpster environmental execution placement fix.
BUILD ONLY, no PS3 contact. Cumulative on Stage 2 ISO
(uncensor + god/inf-ammo + decap NOP + Civvy spawn preserved).

Why retail is inactive: A07_2T (Safe House) contains FOUR complete
dumpster EnvExec pairs (Executor_(envex)02..05 + dumpster_execution..03,
type 15 = DUMPSTER in the ELF env-exec enum, EAT_DUMPSTER_ENV_EXEC,
radius params 2.0/2.0 - same shape as the working manhole pair in the
same file). All four sit in the Red Light street replica
(y_plan -43..-9) that Safe House never visits - the episode is
interior-only (player starts in the safe-house room, auditorium
y_plan ~26..56). The wiki-documented OOB object is dumpster_execution
at (39.999,-43.398,-0.482). No MLS reference exists; EnvExec triggers
are engine-driven, so placement is the only edit needed. Assets
(STRMANIM anims, ENTTDATA record, model/collision, TVP camera pairs)
are already in A07_2T - nothing grafted, no leaked/PC assets or code
used (PC one-file mod is method precedent only: move the pair).

Placement (authored, documented - not claimed as original intent):
move ONLY the wiki OOB pair (records 59/60) into the auditorium west
aisle, keeping retail rotation (180 deg), heights, params and the
exact executor-object relative offset (+0.658,+2.017,+0.857):
  dumpster_execution  -> (54.2, 36.0, -0.482)
  Executor_(envex)02  -> (54.858, 38.017, 0.375)
Evidence: BSP vertex scan - west wall x=52.24, seat block starts
x=56.54, aisle x52.24..56.54 clear of geometry/entities at ground
level y32..42; dumpster collision box is 1.90 wide x 1.12 deep, so
x53.3..55.2 leaves passage both sides. Floor base h~-0.59 matches
retail object height -0.482. Bart guard nodes (x61..76,y29..40) and
CIVVYESC node (57.75,37.85) put hunters/Civvy within lure range.
Other three street pairs untouched.

Gate 1: own ENTINST parser (Sor3nt MHT credited as reference tool
only, no code copied) must rebuild A07_2T ENTINST.BIN byte-identical
unmodified, else abort. Same-size ISO, diff audited vs Stage 2
(only ENTINST extent) and vs cheats source (ENTINST + MLS + decap
word). Hardware test pending; never claim working.
"""
import argparse, hashlib, json, os, shutil, struct, sys

WORK = r"C:\Users\Public\manhunt2-restore-20261219"
DEF_SOURCE = os.path.join(WORK, "Manhunt2_USA_UNCENSORED_cheats_decap_civvy.iso")
DEF_CHEATS = os.path.join(WORK, "Manhunt2_USA_UNCENSORED_cheats_source.iso")
DEF_OUT = os.path.join(WORK, "Manhunt2_USA_UNCENSORED_cheats_decap_civvy_dumpster.iso")
DEF_REPORT = os.path.join(WORK, "stage3_build_report.json")
EXPECT_STAGE2_SHA = "609b20ef2596d525a61f586d311281d05e7069bc302f5a777b7384fe4438092a"
EXPECT_CHEATS_SHA = "9308d41c1459ea441a2d78cd48f150cc83fb30ba9b8d0f7d60c429f42136513b"
EXPECT_SIZE = 2657075200
EXPECT_ENTINST_SHA = "f97af7121c0c358de0d459989187db73c701c671fc6cccda9609c8701337b126"
EXPECT_MLS_SHA = "19ae4a3134b6495b209ccffa8e95e4dc702f93ce37c78021d812d6d6d8345d92"
GATE_ISO_OFFSET = 3222400
CHEAT_WORDS = {
    0x3684F8: 0x080F7349, 0x3646B4: 0x080F7350,
    0x3DCD24: 0x70000C28, 0x3DCD28: 0x3C08004C, 0x3DCD2C: 0x2508F024,
    0x3DCD30: 0x24090001, 0x3DCD34: 0xAD090000, 0x3DCD38: 0x080DA140,
    0x3DCD3C: 0x00000000, 0x3DCD40: 0x3C08004C, 0x3DCD44: 0x2508F024,
    0x3DCD48: 0x24090001, 0x3DCD4C: 0xAD090000, 0x3DCD50: 0x03E00008,
    0x3DCD54: 0x00000000,
}
EXEC_IDX, OBJ_IDX = 59, 60
NEW_OBJ_XY = (54.2, 36.0)

def sha256_bytes(b):
    return hashlib.sha256(b).hexdigest()

def sha256_file(path):
    h = hashlib.sha256()
    with open(path, "rb") as f:
        for blk in iter(lambda: f.read(8 * 1024 * 1024), b""):
            h.update(blk)
    return h.hexdigest()

# ---------- own ENTINST parser ----------
def _padded(b, p):
    z = b.find(b"\x00", p)
    assert z >= 0
    s = b[p:z].decode("latin1")
    end = z + 1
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
                raise ValueError(("param type", typ, name, internal))
            params.append([pid, typ_raw, typ, val])
        assert p == sz, (name, internal, p, sz)
        recs.append({"name": name, "internal": internal, "pos": pos,
                     "rot": rot, "cls": cls, "params": params, "off": off})
        off += sz
    assert off == len(b)
    return recs

def _enc_str(s):
    b = s.encode("latin1") + b"\x00"
    while len(b) % 4:
        b += b"p"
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
            if typ == "flo":
                e += struct.pack("<f", val)
            elif typ in ("boo", "int"):
                e += struct.pack("<I", val)
            else:
                e += _enc_str(val)
        bins.append(bytes(e))
    return (struct.pack("<I", len(bins))
            + b"".join(struct.pack("<I", len(x)) for x in bins)
            + b"".join(bins))

def transform_entinst(d):
    recs = parse_entinst(d)
    # GATE 1: unmodified round-trip byte-stable.
    assert build_entinst(recs) == d, "ENTINST round-trip NOT byte-stable - ABORT"
    print("round-trip proof: unmodified ENTINST rebuild byte-identical, "
          "%d records, %d bytes" % (len(recs), len(d)), flush=True)
    ex, ob = recs[EXEC_IDX], recs[OBJ_IDX]
    assert ex["name"] == "Executor_(envex)" and ex["internal"] == "Executor_(envex)02"
    assert ex["cls"] == "EnvExec"
    assert ob["name"] == "dumpster_execution" and ob["internal"] == "dumpster_execution"
    assert ob["cls"] == "Base_Inst"
    # EnvExec params: type 15 (DUMPSTER), target object, EAT anim, radii 2/2.
    pvals = [(t, v) for _, _, t, v in ex["params"]]
    assert pvals[0] == ("int", 15), pvals[0]
    assert pvals[1] == ("str", "dumpster_execution"), pvals[1]
    assert pvals[2][1] == 2.0 and pvals[3][1] == 2.0
    assert pvals[-1] == ("str", "EAT_DUMPSTER_ENV_EXEC"), pvals[-1]
    # Retail positions exactly as audited (wiki OOB pair).
    assert abs(ob["pos"][0] - 39.9986) < 0.001 and abs(ob["pos"][1] + 43.3982) < 0.001
    assert abs(ex["pos"][0] - 40.6568) < 0.001 and abs(ex["pos"][1] + 41.3814) < 0.001
    assert ex["rot"] == ob["rot"] == [0.0, 0.0, -1.0, 0.0]
    before = {"executor_pos": list(ex["pos"]), "object_pos": list(ob["pos"])}
    dx = ex["pos"][0] - ob["pos"][0]
    dy = ex["pos"][1] - ob["pos"][1]
    ob["pos"][0], ob["pos"][1] = NEW_OBJ_XY
    ex["pos"][0], ex["pos"][1] = NEW_OBJ_XY[0] + dx, NEW_OBJ_XY[1] + dy
    out = build_entinst(recs)
    assert len(out) == len(d)
    diffs = [i for i in range(len(d)) if d[i] != out[i]]
    # Diff must be only inside the two records' position fields.
    allowed = set()
    for r in (ex, ob):
        start = r["off"] + len(_enc_str(r["name"])) + len(_enc_str(r["internal"]))
        allowed.update(range(start, start + 8))  # x,y floats only; z untouched
    assert diffs and all(i in allowed for i in diffs), diffs
    # Re-parse audit + other three pairs untouched.
    recs2 = parse_entinst(out)
    assert build_entinst(recs2) == out
    for i in (71, 72, 73, 74, 75, 76):
        assert recs2[i]["pos"] == parse_entinst(d)[i]["pos"], i
    info = {"round_trip_byte_identical": True, "records": len(recs),
            "before": before,
            "after": {"executor_pos": list(ex["pos"]), "object_pos": list(ob["pos"])},
            "executor_object_delta": [dx, dy, ex["pos"][2] - ob["pos"][2]],
            "diff_byte_offsets_in_entinst": diffs,
            "executor_record_offset": ex["off"], "object_record_offset": ob["off"]}
    return out, info

# ---------- ISO helpers (same method as Stage 1/2) ----------
def iso_files(f):
    f.seek(16 * 2048)
    pvd = f.read(2048)
    assert pvd[1:6] == b"CD001"
    root = pvd[156:156 + 34]
    def parse(extent, size, path=""):
        out, off = {}, 0
        f.seek(extent * 2048)
        buf = f.read(size)
        while off < size:
            ln = buf[off]
            if ln == 0:
                off = ((off // 2048) + 1) * 2048
                continue
            rec = buf[off:off + ln]
            ext = struct.unpack_from("<I", rec, 2)[0]
            sz = struct.unpack_from("<I", rec, 10)[0]
            flags, nl = rec[25], rec[32]
            name = rec[33:33 + nl].decode("ascii", "replace")
            if name not in ("\x00", "\x01"):
                out[path + name] = (ext, sz, flags)
                if flags & 2:
                    out.update(parse(ext, sz, path + name + "/"))
            off += ln
        return out
    return parse(struct.unpack_from("<I", root, 2)[0],
                 struct.unpack_from("<I", root, 10)[0])

def inspect_iso(path):
    with open(path, "rb") as f:
        files = iso_files(f)
        elf = [k for k in files if "SLUS_216.13" in k.upper()][0]
        elf_ext = files[elf][0]
        def word(va):
            f.seek(elf_ext * 2048 + (va - 0x100000 + 0x1000))
            return struct.unpack("<I", f.read(4))[0]
        def read(suffix):
            k = [k for k in files if k.upper().endswith(suffix)][0]
            e, sz, _ = files[k]
            f.seek(e * 2048)
            return k, e, sz, f.read(sz)
        ent_k, ent_ext, ent_sz, ent_b = read("A07_2T/ENTINST.BIN;1")
        mls_k, mls_ext, mls_sz, mls_b = read("A07_2T/A07_2T.MLS;1")
        ini_k = [k for k in files if k.upper().startswith("GLOBAL/LVLSETUP")][0]
        f.seek(files[ini_k][0] * 2048)
        ini_b = f.read(files[ini_k][1])
        colramp = [l.strip() for l in ini_b.decode("ascii", "replace").splitlines()
                   if "COLRAMP" in l.upper()]
        return {"elf_extent": elf_ext, "gate_word": word(0x228380),
                "cheat_words": {hex(va): word(va) for va in CHEAT_WORDS},
                "ent_file": ent_k, "ent_extent": ent_ext, "ent_size": ent_sz,
                "ent_sha256": sha256_bytes(ent_b), "ent_bytes": ent_b,
                "mls_extent": mls_ext, "mls_size": mls_sz,
                "mls_sha256": sha256_bytes(mls_b),
                "ini_colramp_lines": colramp}

def diff_ranges(a_path, b_path):
    ranges, off = [], 0
    with open(a_path, "rb") as a, open(b_path, "rb") as b:
        while True:
            ca, cb = a.read(8 * 1024 * 1024), b.read(8 * 1024 * 1024)
            if not ca:
                break
            assert len(ca) == len(cb)
            if ca != cb:
                start = None
                for i in range(len(ca)):
                    if ca[i] != cb[i] and start is None:
                        start = off + i
                    elif ca[i] == cb[i] and start is not None:
                        ranges.append((start, off + i)); start = None
                if start is not None:
                    ranges.append((start, off + len(ca)))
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
    args = ap.parse_args()
    if os.path.exists(args.out):
        print("ABORT exists, not overwriting:", args.out)
        return 2
    assert os.path.getsize(args.source_iso) == EXPECT_SIZE
    src_sha = sha256_file(args.source_iso)
    print("source sha256", src_sha, flush=True)
    assert src_sha == EXPECT_STAGE2_SHA, "stage2 hash mismatch - ABORT"
    assert sha256_file(args.cheats_iso) == EXPECT_CHEATS_SHA, "cheats hash mismatch - ABORT"

    info = inspect_iso(args.source_iso)
    print("entinst", info["ent_file"], "extent", info["ent_extent"],
          "size", info["ent_size"], "sha256", info["ent_sha256"], flush=True)
    assert info["ent_sha256"] == EXPECT_ENTINST_SHA, "ENTINST hash mismatch - ABORT"
    assert info["mls_sha256"] == EXPECT_MLS_SHA, "Stage2 Civvy MLS missing - ABORT"
    assert info["gate_word"] == 0, "decap NOP missing in source - ABORT"
    for va, exp in CHEAT_WORDS.items():
        assert info["cheat_words"][hex(va)] == exp, ("cheat word", hex(va))
    tex = [l for l in info["ini_colramp_lines"]
           if l.upper().startswith("EXECUTION_COLRAMP_TEXTURE")]
    assert len(tex) == 1 and tex[0][len("EXECUTION_COLRAMP_TEXTURE"):].strip().lstrip("=").strip() == ""

    new_ent, ent_info = transform_entinst(info["ent_bytes"])
    print("new entinst sha256", sha256_bytes(new_ent), "size", len(new_ent), flush=True)

    shutil.copyfile(args.source_iso, args.out)
    ent_off = info["ent_extent"] * 2048
    with open(args.out, "r+b") as f:
        f.seek(ent_off)
        assert f.read(info["ent_size"]) == info["ent_bytes"]
        f.seek(ent_off)
        f.write(new_ent)
        f.flush(); os.fsync(f.fileno())
    assert os.path.getsize(args.out) == EXPECT_SIZE

    out_info = inspect_iso(args.out)
    assert out_info["ent_sha256"] == sha256_bytes(new_ent)
    assert out_info["mls_sha256"] == EXPECT_MLS_SHA, "Civvy MLS changed - ABORT"
    assert out_info["gate_word"] == 0, "decap NOP lost"
    for va, exp in CHEAT_WORDS.items():
        assert out_info["cheat_words"][hex(va)] == exp
    assert out_info["ini_colramp_lines"] == info["ini_colramp_lines"]

    d1 = diff_ranges(args.source_iso, args.out)
    print("diff vs stage2 ranges", d1, flush=True)
    assert d1 and all(ent_off <= s and e <= ent_off + info["ent_size"] for s, e in d1), \
        "diff outside ENTINST extent vs stage2 - ABORT"
    mls_off = info["mls_extent"] * 2048
    d2 = diff_ranges(args.cheats_iso, args.out)
    print("diff vs cheats ranges", d2, flush=True)
    assert d2 and all((ent_off <= s and e <= ent_off + info["ent_size"]) or
                      (mls_off <= s and e <= mls_off + info["mls_size"]) or
                      (s <= GATE_ISO_OFFSET < e and e - s <= 8192) for s, e in d2), \
        "diff outside ENTINST+MLS+decap vs cheats - ABORT"

    out_sha = sha256_file(args.out)
    assert sha256_file(args.source_iso) == src_sha, "source changed!"
    print("stage3 sha256", out_sha, flush=True)
    report = {
        "stage": "3 dumpster execution placement - BUILD+STAGE ONLY, not installed",
        "source_stage2": args.source_iso, "source_sha256": src_sha,
        "cheats_source": args.cheats_iso, "patched": args.out,
        "patched_sha256": out_sha, "size": EXPECT_SIZE,
        "entinst_file": info["ent_file"], "entinst_extent": info["ent_extent"],
        "entinst_size": info["ent_size"],
        "entinst_sha256_before": info["ent_sha256"],
        "entinst_sha256_after": sha256_bytes(new_ent),
        "entinst_transform": ent_info,
        "placement": "auditorium west aisle (authored; retail pair was in "
                     "unreachable Red Light street replica). West wall x52.24, "
                     "seats x56.54+, CIVVYESC node (57.75,37.85), Bart guard "
                     "nodes x61-76/y29-40 within lure range.",
        "diff_vs_stage2_ranges": d1, "diff_vs_cheats_ranges": d2,
        "decap_gate_word": "%08X" % out_info["gate_word"],
        "civvy_mls_sha256": out_info["mls_sha256"],
        "cheat_words_verified": {hex(k): "%08X" % v for k, v in CHEAT_WORDS.items()},
        "ini_colramp_lines": out_info["ini_colramp_lines"],
        "credit": "Sor3nt Manhunt Toolkit (MHT) reference tool; own parser used, "
                  "no MHT/PC-mod code or assets copied. PC one-file mod = method "
                  "precedent only.",
        "hardware_test": "PENDING - not installed, not claimed working",
    }
    with open(args.report, "w") as f:
        json.dump(report, f, indent=2)
    print("report", args.report)
    print("STAGE3_BUILD_OK")
    return 0

if __name__ == "__main__":
    sys.exit(main())
