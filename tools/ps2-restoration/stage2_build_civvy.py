#!/usr/bin/env python3
"""Stage 2 Manhunt 2 Civvy innocent re-enable - BUILD ONLY, no PS3 contact.

Cumulative on Stage 1 decap ISO (uncensor + god/inf-ammo + decap NOP preserved).
Activates the commented Civvy spawn in A07_2T.MLS script activateBart2
exactly as written in the on-disc source:
  AIAddEntity('Civvy(hunter)');
  AIAddHunterToLeaderSubpack('leader(leader)', 'sGunCover2','Civvy(hunter)');
  AIDefineGoalGotoNode('gCivvyEscape', 'Civvy(hunter)', AISCRIPT_HIGHPRIORITY,
                       'CIVVYESC', AISCRIPT_RUNMOVESPEED, true);
  AIMakeEntityBlind('Civvy(hunter)', 0);

Method: own MLS parser (Sor3nt Manhunt Toolkit credited as reference tool;
its unpacker crashes on this PS2 MLS under PHP 8.3, and no MHT code is used).
Gate 1: unmodified MLS parse->rebuild must be byte-identical, else abort.
Bytecode statement templates harvested from active identical calls elsewhere
on Richard's disc (native ids AIAddEntity=333, AIAddHunterToLeaderSubpack=338,
AIDefineGoalGotoNode=367, AIMakeEntityBlind=369; AISCRIPT_HIGHPRIORITY=1,
AISCRIPT_RUNMOVESPEED=0, true=1 - all confirmed in active AIDefineGoalGotoNode
examples). Insert 112 code words after RunScript('player(player)','InitCine')
and before CutSceneStart in activateBart2; fix up every absolute code-offset
operand (opcodes 57/60/61/63/64/66) pointing at/after the insertion point,
SCPT script entry offsets, and STAB reference offsets. New strings appended
to DATA. LINE grown to match CODE. SRCE: Civvy braces blanked (same size)
and 940 bytes of dead comment/blank lines removed from the debug source so
the MLS total size is UNCHANGED (same ISO extent, same directory size).
SMEM/DMEM recomputed by their on-disc formulas. Aborts before writing on
any mismatch. Hardware test pending; never claim working.
"""
import argparse, hashlib, json, os, shutil, struct, sys

WORK = r"C:\Users\Public\manhunt2-restore-20261219"
DEF_SOURCE = os.path.join(WORK, "Manhunt2_USA_UNCENSORED_cheats_decap.iso")
DEF_CHEATS = os.path.join(WORK, "Manhunt2_USA_UNCENSORED_cheats_source.iso")
DEF_OUT = os.path.join(WORK, "Manhunt2_USA_UNCENSORED_cheats_decap_civvy.iso")
DEF_REPORT = os.path.join(WORK, "stage2_build_report.json")
EXPECT_STAGE1_SHA = "1245f69c8047457b957ab2ff2934f740eba37a12bb5c9d9b5655582e09e723db"
EXPECT_CHEATS_SHA = "9308d41c1459ea441a2d78cd48f150cc83fb30ba9b8d0f7d60c429f42136513b"
EXPECT_SIZE = 2657075200
EXPECT_MLS_SHA = "55d5db98bee9bfb756bec4564355d2505fe950d13ceb40ca4b4e4141d5b3300c"
GATE_ISO_OFFSET = 3222400  # decap gate word, Stage 1
CHEAT_WORDS = {  # VA -> word, from 2026-12-18 build (see stage1 script)
    0x3684F8: 0x080F7349, 0x3646B4: 0x080F7350,
    0x3DCD24: 0x70000C28, 0x3DCD28: 0x3C08004C, 0x3DCD2C: 0x2508F024,
    0x3DCD30: 0x24090001, 0x3DCD34: 0xAD090000, 0x3DCD38: 0x080DA140,
    0x3DCD3C: 0x00000000, 0x3DCD40: 0x3C08004C, 0x3DCD44: 0x2508F024,
    0x3DCD48: 0x24090001, 0x3DCD4C: 0xAD090000, 0x3DCD50: 0x03E00008,
    0x3DCD54: 0x00000000,
}
BLOCK = 18            # playerscript block containing activateBart2
INS_WORD = 1868       # code word index: after RunScript native 228, at CutSceneStart 328
SRCE_REMOVE = [4, 33, 37, 40, 44, 46, 48, 50, 71, 73, 75, 80, 86, 91, 118, 119, 214, 338, 432, 462, 494, 525, 546, 555]

def sha256_bytes(b):
    return hashlib.sha256(b).hexdigest()

def sha256_file(path):
    h = hashlib.sha256()
    with open(path, "rb") as f:
        for blk in iter(lambda: f.read(8 * 1024 * 1024), b""):
            h.update(blk)
    return h.hexdigest()

# ---------- own MLS parser ----------
def parse_mls(d):
    assert d[:4] == b"MHLS", d[:4]
    ver = struct.unpack_from("<HH", d, 4)
    blocks, off = [], 8
    while off < len(d):
        assert d[off:off + 4] == b"MHSC", (off, d[off:off + 8])
        size = struct.unpack_from("<I", d, off + 4)[0]
        secs, p, end = [], off + 8, off + 8 + size
        while p < end:
            tag = d[p:p + 4].decode("latin1")
            sz = struct.unpack_from("<I", d, p + 4)[0]
            secs.append([tag, d[p + 8:p + 8 + sz]])
            p += 8 + sz
        assert p == end
        blocks.append(secs)
        off = end
    assert off == len(d)
    return ver, blocks

def build_mls(ver, blocks):
    out = bytearray(b"MHLS" + struct.pack("<HH", *ver))
    for secs in blocks:
        body = bytearray()
        for tag, payload in secs:
            body += tag.encode("latin1") + struct.pack("<I", len(payload)) + payload
        out += b"MHSC" + struct.pack("<I", len(body)) + body
    return bytes(out)

def get_sec(secs, tag):
    for t, payload in secs:
        if t == tag:
            return payload
    return None

def set_sec(secs, tag, payload):
    for i, (t, _) in enumerate(secs):
        if t == tag:
            secs[i][1] = payload
            return
    raise KeyError(tag)

def parse_dbug(db):
    subs, p = [], 0
    while p < len(db):
        tag = db[p:p + 4].decode("latin1")
        sz = struct.unpack_from("<I", db, p + 4)[0]
        subs.append([tag, db[p + 8:p + 8 + sz]])
        p += 8 + sz
    assert p == len(db)
    return subs

def build_dbug(subs):
    out = bytearray()
    for tag, payload in subs:
        out += tag.encode("latin1") + struct.pack("<I", len(payload)) + payload
    return bytes(out)

def words(b):
    return list(struct.unpack("<%dI" % (len(b) // 4), b[:len(b) // 4 * 4]))

def pack_words(ws):
    return struct.pack("<%dI" % len(ws), *[w & 0xFFFFFFFF for w in ws])

# ---------- MLS transform ----------
def transform_mls(d):
    ver, blocks = parse_mls(d)
    # GATE 1: unmodified round-trip must be byte-stable.
    assert build_mls(ver, blocks) == d, "MLS round-trip NOT byte-stable - ABORT"
    print("round-trip proof: unmodified rebuild byte-identical, %d blocks, %d bytes"
          % (len(blocks), len(d)), flush=True)
    secs = blocks[BLOCK]
    scpt = bytearray(get_sec(secs, "SCPT"))
    code = words(get_sec(secs, "CODE"))
    data = bytearray(get_sec(secs, "DATA"))
    subs = parse_dbug(get_sec(secs, "DBUG"))
    srce = get_sec(subs, "SRCE").decode("latin1").split("\r\n")
    line = words(get_sec(subs, "LINE"))
    stab = bytearray(get_sec(secs, "STAB"))
    assert len(line) == len(code), "LINE/CODE size invariant broken in source"

    # Verify insertion context + source lines exactly as audited.
    assert code[INS_WORD - 1] == 228, ("RunScript native", code[INS_WORD - 1])
    assert code[INS_WORD] == 328, ("CutSceneStart native", code[INS_WORD])
    assert srce[136].strip().startswith("RunScript('player(player)', 'InitCine')")
    assert srce[138] == "{\tAIAddEntity('Civvy(hunter)');"
    assert "AIAddHunterToLeaderSubpack('leader(leader)', 'sGunCover2','Civvy(hunter)')" in srce[139]
    assert "AIDefineGoalGotoNode('gCivvyEscape', 'Civvy(hunter)', AISCRIPT_HIGHPRIORITY, 'CIVVYESC', AISCRIPT_RUNMOVESPEED, true)" in srce[140]
    assert srce[141] == "\tAIMakeEntityBlind('Civvy(hunter)', 0);}"
    assert srce[143].strip() == "CutSceneStart;"
    # Existing DATA strings reused.
    assert data[544:544 + 15] == b"leader(leader)\x00"
    assert data[388:388 + 11] == b"sGunCover2\x00"
    for s in (b"Civvy(hunter)", b"gCivvyEscape", b"CIVVYESC"):
        assert s not in bytes(data), s

    # Append new strings to DATA (4-byte aligned, 0xDA pad like retail).
    offs = {}
    for s in (b"Civvy(hunter)", b"gCivvyEscape", b"CIVVYESC"):
        assert len(data) % 4 == 0
        offs[s] = len(data)
        data += s + b"\x00"
        while len(data) % 4:
            data += b"\xda"
    data_growth = len(data) - len(get_sec(secs, "DATA"))

    def seg(s, off):
        return [4, 1, off, 18, 2, len(s) + 1, 16, 1, 16, 2]
    civ = seg(b"Civvy(hunter)", offs[b"Civvy(hunter)"])
    ins = []
    ins += [33] + civ + [333]                                            # AIAddEntity
    ins += [33] + seg(b"leader(leader)", 544) + [33] + seg(b"sGunCover2", 388) \
           + [33] + civ + [338]                                          # AIAddHunterToLeaderSubpack
    ins += [33] + seg(b"gCivvyEscape", offs[b"gCivvyEscape"]) + [33] + civ \
           + [18, 1, 1, 16, 1] + [33] + seg(b"CIVVYESC", offs[b"CIVVYESC"]) \
           + [18, 1, 0, 16, 1] + [18, 1, 1, 16, 1] + [367]              # AIDefineGoalGotoNode
    ins += [33] + civ + [18, 1, 0, 16, 1] + [369]                       # AIMakeEntityBlind(...,0)
    assert len(ins) == 112, len(ins)
    delta = len(ins) * 4
    ins_byte = INS_WORD * 4

    # Fix up absolute code-offset operands at/after insertion point.
    fixups = []
    for i in range(len(code) - 1):
        if code[i] in (57, 60, 61, 63, 64, 66) and code[i + 1] % 4 == 0 \
                and 512 <= code[i + 1] <= len(code) * 4 and code[i + 1] >= ins_byte:
            fixups.append((i, code[i], code[i + 1]))
            code[i + 1] += delta
    new_code = code[:INS_WORD] + ins + code[INS_WORD:]

    # SCPT script entry offsets at/after insertion point.
    scpt_fix = []
    for e in range(len(scpt) // 72):
        o = e * 72 + 68
        val = struct.unpack_from("<I", scpt, o)[0]
        if val >= ins_byte:
            struct.pack_into("<I", scpt, o, val + delta)
            scpt_fix.append((scpt[e * 72:e * 72 + 32].split(b"\x00")[0].decode(), val))

    # STAB reference offsets (entry 0 cinemakillcounter: count at +48, refs +52..).
    stab_fix = []
    count = struct.unpack_from("<I", stab, 48)[0]
    assert stab[:17] == b"cinemakillcounter" and count == 3, count
    for k in range(count):
        o = 52 + 4 * k
        val = struct.unpack_from("<I", stab, o)[0]
        if val >= ins_byte:
            struct.pack_into("<I", stab, o, val + delta)
            stab_fix.append(val)

    # SRCE: blank the Civvy comment braces (same size), remove dead lines.
    srce[138] = srce[138].replace("{", " ", 1)
    srce[141] = srce[141].replace("}", " ", 1)
    removed = sorted(SRCE_REMOVE)
    shrink = sum(len(srce[i]) + 2 for i in removed)
    for i in removed:
        s = srce[i].strip()
        assert s == "" or (s.startswith("{") and s.endswith("}")), (i, srce[i])
    assert shrink == delta + len(ins) * 4 + data_growth, (shrink, delta, data_growth)
    new_srce_lines = [l for i, l in enumerate(srce) if i not in set(removed)]
    # New index of Civvy lines / RunScript / CutSceneStart after removals.
    def new_idx(old):
        return old - sum(1 for r in removed if r < old)
    assert "AIAddEntity('Civvy(hunter)')" in new_srce_lines[new_idx(138)]
    assert "{" not in new_srce_lines[new_idx(138)]
    assert "}" not in new_srce_lines[new_idx(141)]

    # LINE: adjust for removed SRCE lines, insert entries for new words.
    # Convention on disc: a statement's first word is attributed to the
    # previous statement's line, the rest to its own line.
    adj_line = [ln - sum(1 for r in removed if r < ln) for ln in line]
    # CutSceneStart word (first after insertion) was attributed to RunScript;
    # now attribute to AIMakeEntityBlind line.
    adj_line[INS_WORD] = new_idx(141)
    stmt_bounds = [(138, 12), (139, 34), (140, 49), (141, 17)]
    ins_line, prev = [], new_idx(136)
    for old_ln, n in stmt_bounds:
        ins_line += [prev] + [new_idx(old_ln)] * (n - 1)
        prev = new_idx(old_ln)
    assert len(ins_line) == 112
    new_line = adj_line[:INS_WORD] + ins_line + adj_line[INS_WORD:]

    set_sec(secs, "SCPT", bytes(scpt))
    set_sec(secs, "CODE", pack_words(new_code))
    set_sec(secs, "DATA", bytes(data))
    set_sec(subs, "SRCE", "\r\n".join(new_srce_lines).encode("latin1"))
    set_sec(subs, "LINE", pack_words(new_line))
    set_sec(secs, "DBUG", build_dbug(subs))
    set_sec(secs, "STAB", bytes(stab))
    # SMEM = SCPT+NAME+ENTT+CODE+DATA payloads; DMEM = SMEM+DBUG (on-disc formulas).
    smem = sum(len(get_sec(secs, t) or b"") for t in ("SCPT", "NAME", "ENTT", "CODE", "DATA"))
    set_sec(secs, "SMEM", struct.pack("<I", smem))
    set_sec(secs, "DMEM", struct.pack("<I", smem + len(get_sec(secs, "DBUG"))))

    out = build_mls(ver, blocks)
    assert len(out) == len(d), (len(out), len(d))
    info = {
        "round_trip_byte_identical": True, "blocks": len(blocks),
        "mls_size_before": len(d), "mls_size_after": len(out),
        "insert_word_index": INS_WORD, "insert_byte_offset_in_code": ins_byte,
        "inserted_words": len(ins), "inserted_bytes": delta,
        "data_growth": data_growth, "srce_shrink": shrink,
        "srce_removed_lines": removed,
        "new_string_offsets": {s.decode(): o for s, o in offs.items()},
        "code_fixups": len(fixups), "scpt_fixups": scpt_fix, "stab_fixups": stab_fix,
        "smem": smem,
    }
    return out, info

# ---------- ISO helpers ----------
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
        mls = [k for k in files if k.upper().endswith("A07_2T/A07_2T.MLS;1")][0]
        mls_ext, mls_size, _ = files[mls]
        f.seek(mls_ext * 2048)
        mls_bytes = f.read(mls_size)
        ini = [k for k in files if k.upper().startswith("GLOBAL/LVLSETUP")][0]
        f.seek(files[ini][0] * 2048)
        ini_bytes = f.read(files[ini][1])
        colramp = [l.strip() for l in ini_bytes.decode("ascii", "replace").splitlines()
                   if "COLRAMP" in l.upper()]
        return {"elf_extent": elf_ext, "gate_word": word(0x228380),
                "cheat_words": {hex(va): word(va) for va in CHEAT_WORDS},
                "mls_file": mls, "mls_extent": mls_ext, "mls_size": mls_size,
                "mls_sha256": sha256_bytes(mls_bytes), "mls_bytes": mls_bytes,
                "ini_colramp_lines": colramp}

def diff_ranges(a_path, b_path):
    """Return list of (start,end) differing byte ranges between two same-size ISOs."""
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
                        ranges.append((start, off + i))
                        start = None
                if start is not None:
                    ranges.append((start, off + len(ca)))
            off += len(ca)
    # merge adjacent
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
                    help="skip Neptune hash/decap asserts (local graft test only)")
    args = ap.parse_args()

    if os.path.exists(args.out):
        print("ABORT exists, not overwriting:", args.out)
        return 2
    if not args.local_test:
        assert os.path.getsize(args.source_iso) == EXPECT_SIZE
    src_sha = sha256_file(args.source_iso)
    print("source sha256", src_sha, flush=True)
    if not args.local_test:
        assert src_sha == EXPECT_STAGE1_SHA, "stage1 hash mismatch - ABORT"
        assert sha256_file(args.cheats_iso) == EXPECT_CHEATS_SHA, "cheats hash mismatch - ABORT"

    info = inspect_iso(args.source_iso)
    print("mls", info["mls_file"], "extent", info["mls_extent"], "size", info["mls_size"],
          "sha256", info["mls_sha256"], flush=True)
    assert info["mls_sha256"] == EXPECT_MLS_SHA, "MLS hash mismatch - ABORT"
    if not args.local_test:
        assert info["gate_word"] == 0, "decap NOP missing in source - ABORT"
        for va, exp in CHEAT_WORDS.items():
            assert info["cheat_words"][hex(va)] == exp, ("cheat word", hex(va))
        tex = [l for l in info["ini_colramp_lines"]
               if l.upper().startswith("EXECUTION_COLRAMP_TEXTURE")]
        assert len(tex) == 1 and tex[0][len("EXECUTION_COLRAMP_TEXTURE"):].strip().lstrip("=").strip() == ""

    new_mls, mls_info = transform_mls(info["mls_bytes"])
    print("new mls sha256", sha256_bytes(new_mls), "size", len(new_mls), flush=True)
    # Re-parse audit of the transformed MLS.
    ver, blocks = parse_mls(new_mls)
    assert build_mls(ver, blocks) == new_mls
    secs = blocks[BLOCK]
    code = words(get_sec(secs, "CODE"))
    assert code[INS_WORD + 112] == 328, "CutSceneStart not after inserted block"
    assert 333 in code[INS_WORD:INS_WORD + 112] and 338 in code[INS_WORD:INS_WORD + 112]
    assert 367 in code[INS_WORD:INS_WORD + 112] and 369 in code[INS_WORD:INS_WORD + 112]
    assert b"Civvy(hunter)" in get_sec(secs, "DATA")
    srce_new = get_sec(parse_dbug(get_sec(secs, "DBUG")), "SRCE").decode("latin1")
    assert "AIAddEntity('Civvy(hunter)');" in srce_new
    assert "{\tAIAddEntity('Civvy(hunter)')" not in srce_new
    # All other blocks byte-identical to source.
    _, orig_blocks = parse_mls(info["mls_bytes"])
    for i, (a, b) in enumerate(zip(orig_blocks, blocks)):
        if i != BLOCK:
            assert a == b, ("block changed", i)

    shutil.copyfile(args.source_iso, args.out)
    mls_off = info["mls_extent"] * 2048
    with open(args.out, "r+b") as f:
        f.seek(mls_off)
        assert f.read(info["mls_size"]) == info["mls_bytes"]
        f.seek(mls_off)
        f.write(new_mls)
        f.flush()
        os.fsync(f.fileno())
    assert os.path.getsize(args.out) == os.path.getsize(args.source_iso)

    out_info = inspect_iso(args.out)
    assert out_info["mls_sha256"] == sha256_bytes(new_mls)
    if not args.local_test:
        assert out_info["gate_word"] == 0, "decap NOP lost"
        for va, exp in CHEAT_WORDS.items():
            assert out_info["cheat_words"][hex(va)] == exp
        assert out_info["ini_colramp_lines"] == info["ini_colramp_lines"]

    # Whole-ISO diff audits.
    d1 = diff_ranges(args.source_iso, args.out)
    print("diff vs stage1 ranges", d1, flush=True)
    assert d1 and all(mls_off <= s and e <= mls_off + info["mls_size"] for s, e in d1), \
        "diff outside MLS extent vs stage1 - ABORT"
    d2 = None
    if not args.local_test:
        d2 = diff_ranges(args.cheats_iso, args.out)
        print("diff vs cheats ranges", d2, flush=True)
        assert d2 and all((mls_off <= s and e <= mls_off + info["mls_size"]) or
                          (s <= GATE_ISO_OFFSET < e and e - s <= 8192) for s, e in d2), \
            "diff outside MLS extent + decap word vs cheats - ABORT"
        # Exactly the decap word outside MLS: verify bytes at gate.
        with open(args.cheats_iso, "rb") as f:
            f.seek(GATE_ISO_OFFSET)
            assert struct.unpack("<I", f.read(4))[0] == 0x1485006F

    out_sha = sha256_file(args.out)
    assert sha256_file(args.source_iso) == src_sha, "source changed!"
    print("stage2 sha256", out_sha, flush=True)
    report = {
        "stage": "2 Civvy innocent re-enable - BUILD+STAGE ONLY, not installed",
        "source_stage1": args.source_iso, "source_sha256": src_sha,
        "cheats_source": args.cheats_iso, "patched": args.out,
        "patched_sha256": out_sha, "size": EXPECT_SIZE,
        "mls_file": info["mls_file"], "mls_extent": info["mls_extent"],
        "mls_size": info["mls_size"], "mls_sha256_before": info["mls_sha256"],
        "mls_sha256_after": sha256_bytes(new_mls),
        "mls_transform": mls_info,
        "diff_vs_stage1_ranges": d1, "diff_vs_cheats_ranges": d2,
        "decap_gate_word": "%08X" % out_info["gate_word"],
        "cheat_words_verified": {hex(k): "%08X" % v for k, v in CHEAT_WORDS.items()},
        "ini_colramp_lines": out_info["ini_colramp_lines"],
        "credit": "Sor3nt Manhunt Toolkit (MHT) reference tool; own parser used, no MHT code copied. MHT unpack crashes on this PS2 MLS under PHP 8.3.",
        "hardware_test": "PENDING - not installed, not claimed working",
    }
    with open(args.report, "w") as f:
        json.dump(report, f, indent=2)
    print("report", args.report)
    print("STAGE2_BUILD_OK")
    return 0

if __name__ == "__main__":
    sys.exit(main())
