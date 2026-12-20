#!/usr/bin/env python3
"""Stage 7 (LAST) Manhunt 2 ORIGINAL innocent-NPC ending - BUILD ONLY.

Cumulative on Stage 6 ISO (uncensor + god/inf-ammo + decap NOP + Civvy
spawn + dumpster + rating page + Desert Eagle + authored vending
execution preserved). No PS3 contact. No leaked assets/code; original
writing only, on-disc assets/scripts only. Hardware test pending;
never claim working.

Design v1 minimal shippable (manhunt2-npc-ending-design-20261219.md),
gated by a 2026-12-19 template audit of Richard's retail files:
- PROVEN templates used verbatim: MLS/SCC container round-trip (own
  parser, Stage 2), DisplayGameText native 260 + string segment,
  RunScript native 228, OnDeath block structure (Bart01), integer
  increment (Bart01), gamescript own-var load/store (GAME.SCC),
  game_var load from level script [30,off,4,1,16,1] (accuracy vars),
  if-then jump form (A06 >0 / A07 =2 / SCC single-statement),
  sleep [push,106], GXT TKEY/TDAT sorted-entry format, NEOMENU
  authored page (Stage 4).
- UNPROVEN hooks STOPPED, not blind-patched: game_var STORE from a
  level script has zero retail examples (inferred opcode 29 never
  occurs in that form) - not used. Counter increments inside
  gamescript itself via a new InnocentKilled script (own-var store,
  proven form) called by RunScript('manhunt',...) - entity name from
  GAME.SCC ENTT; no retail RunScript targets gamescript, so that link
  is the main unproven piece and is documented as such. Savegame
  persistence: no script API found - counter is session scope
  (gamescript lives across episodes, resets on game reload).
  Red Light dancers deferred: hooker*_fake are flashback props
  (fade/audio/killing-react, destroyed by script), not killable
  innocents; unhiding them would break flashback staging. Spared is
  implicit in the 2-outcome v1 branch (no innocent kill recorded).
  ELF untouched (no code cave).

Build:
1. GLOBAL/GAME.SCC: gsInnocentKills integer game_var (DATA append
   zero word @356, STAB append, SRCE declaration) + appended
   InnocentKilled script (SCPT type 104, CODE appended, no existing
   code shifted).
2. A07_2T.MLS: new civvyscript block, Civvy(hunter) OnDeath ->
   DisplayGameText('LEOAPPR') toast + RunScript gamescript counter.
   MLS size unchanged (dead SRCE comment trim, Stage 2 method).
3. A07_2T.GXT: LEOAPPR key (original line).
4. A18_MA.MLS danny: before SetLevelCompleted, branch on counter ->
   DisplayGameText('LEOWAY') / ('MERCYEND'), sleep(5000).
   Grows within sector slack, directory size updated.
5. A18_MA.GXT: LEOWAY + MERCYEND keys (original epilogue lines).
6. NEOMENU: authored "innocent ending" page linked from Stage 4
   rating page, size unchanged (comment trim). GAME.GXT INNOC1-4.
All containers round-trip byte-identical unmodified first, else
abort. Whole-ISO diff vs Stage 6 restricted to intended extents +
directory size fields. Sor3nt MHT credited as reference tool only;
own parsers, no MHT code copied/run.
"""
import argparse, hashlib, json, os, re, shutil, struct, sys
from collections import Counter

WORK = r"C:\Users\Public\manhunt2-restore-20261219"
DEF_SOURCE = os.path.join(WORK, "Manhunt2_USA_UNCENSORED_cheats_decap_civvy_dumpster_rating_deagle_vending.iso")
DEF_OUT = os.path.join(WORK, "Manhunt2_USA_UNCENSORED_cheats_decap_civvy_dumpster_rating_deagle_vending_ending.iso")
DEF_REPORT = os.path.join(WORK, "stage7_build_report.json")
EXPECT_STAGE6_SHA = "d9e54e1a269c19895c74e096191e4bf7c48bae339c9167be521bdabca3cef643"
EXPECT_SIZE = 2657075200
EXPECT_A07_MLS_SHA = "7d2f4047e2b688284485096cdc2b3e97deb883a1bf604cd186bba8bb40aecbed"
GATE_ISO_OFFSET = 3222400
CHEAT_WORDS = {
    0x3684F8: 0x080F7349, 0x3646B4: 0x080F7350,
    0x3DCD24: 0x70000C28, 0x3DCD28: 0x3C08004C, 0x3DCD2C: 0x2508F024,
    0x3DCD30: 0x24090001, 0x3DCD34: 0xAD090000, 0x3DCD38: 0x080DA140,
    0x3DCD3C: 0x00000000, 0x3DCD40: 0x3C08004C, 0x3DCD44: 0x2508F024,
    0x3DCD48: 0x24090001, 0x3DCD4C: 0xAD090000, 0x3DCD50: 0x03E00008,
    0x3DCD54: 0x00000000,
}
GS_OFFSET = 356  # appended DATA word in GAME.SCC
GXT_NEW = {
    "A07": [("LEOAPPR", "Leo approves.", 4000)],
    "A18": [("LEOWAY", "Leo's way. The innocent are dead, and Leo is smiling.", 5000),
            ("MERCYEND", "Mercy. No innocent died by Danny's hand.", 5000)],
    "GAME": [("INNOC1", "Innocent Ending", 0),
             ("INNOC2", "Mercy - no innocent killed", 0),
             ("INNOC3", "Leo's Way - an innocent died", 0),
             ("INNOC4", "Counts in one session only", 0)],
}

def sha256_bytes(b): return hashlib.sha256(b).hexdigest()
def sha256_file(path):
    h = hashlib.sha256()
    with open(path, "rb") as f:
        for blk in iter(lambda: f.read(8 * 1024 * 1024), b""):
            h.update(blk)
    return h.hexdigest()

# ---------- own MLS/SCC parser (Stage 2 method) ----------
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

def parse_scc(d):
    assert d[:4] == b"MHSC", d[:4]
    ver = struct.unpack_from("<HH", d, 4)
    secs, p = [], 8
    while p < len(d):
        tag = d[p:p + 4].decode("latin1")
        sz = struct.unpack_from("<I", d, p + 4)[0]
        secs.append([tag, d[p + 8:p + 8 + sz]])
        p += 8 + sz
    assert p == len(d)
    return ver, secs

def build_scc(ver, secs):
    out = bytearray(b"MHSC" + struct.pack("<HH", *ver))
    for tag, payload in secs:
        out += tag.encode("latin1") + struct.pack("<I", len(payload)) + payload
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

def srce_lines(secs):
    subs = parse_dbug(get_sec(secs, "DBUG"))
    return get_sec(subs, "SRCE").decode("latin1").split("\r\n")

def seg(s, off):
    if isinstance(s, str): s = s.encode("latin1")
    return [4, 1, off, 18, 2, len(s) + 1, 16, 1, 16, 2]

def append_data_strings(data, strings):
    """Append 4-aligned strings with 0xDA pad (retail convention)."""
    data = bytearray(data)
    offs = {}
    for s in strings:
        b = s.encode("latin1") if isinstance(s, str) else s
        assert b + b"\x00" not in bytes(data), s
        assert len(data) % 4 == 0
        offs[s] = len(data)
        data += b + b"\x00"
        while len(data) % 4:
            data += b"\xda"
    return bytes(data), offs

def stab_entry(name, fields, refs=()):
    nb = name.encode("latin1")
    assert len(nb) < 32
    return nb + b"\x00" * (32 - len(nb)) + struct.pack("<5i", *fields) \
        + b"".join(struct.pack("<I", r) for r in refs)

def scpt_entry(name, type_id, code_offset):
    nb = name.encode("latin1")
    assert len(nb) < 32
    return nb + b"\x00" * (32 - len(nb)) + struct.pack(
        "<10I", 0, 0, 0, 0, 0, 0, 0, 0, type_id, code_offset)

def recompute_mem(secs):
    smem = sum(len(get_sec(secs, t) or b"")
               for t in ("SCPT", "NAME", "ENTT", "CODE", "DATA"))
    set_sec(secs, "SMEM", struct.pack("<I", smem))
    set_sec(secs, "DMEM", struct.pack("<I", smem + len(get_sec(secs, "DBUG"))))
    return smem

# ---------- 1. GAME.SCC ----------
def transform_scc(d):
    ver, secs = parse_scc(d)
    assert build_scc(ver, secs) == d, "SCC round-trip NOT byte-stable - ABORT"
    print("SCC round-trip byte-identical, %d bytes" % len(d), flush=True)
    assert get_sec(secs, "NAME").split(b"\x00")[0] == b"gamescript"
    assert b"manhunt" in get_sec(secs, "ENTT")
    data = get_sec(secs, "DATA")
    assert len(data) == GS_OFFSET, len(data)
    code = words(get_sec(secs, "CODE"))
    subs = parse_dbug(get_sec(secs, "DBUG"))
    srce = get_sec(subs, "SRCE").decode("latin1").split("\r\n")
    line = words(get_sec(subs, "LINE"))
    assert len(line) == len(code)
    assert code[-7:] == [17, 9, 10, 15, 10, 59, 0], code[-7:]
    assert b"gsinnocentkills" not in get_sec(secs, "STAB")

    # SRCE: declaration after gsHeliRateOfFire decl; script before final end.
    decl_at = next(i for i, l in enumerate(srce)
                   if "gsHeliRateOfFire" in l and ": real;" in l)
    end_at = max(i for i, l in enumerate(srce) if l.strip() == "end.")
    new_srce = (srce[:decl_at + 1]
                + ["\tgsInnocentKills : integer;"]
                + srce[decl_at + 1:end_at]
                + ["script InnocentKilled;",
                   "begin",
                   "\tgsInnocentKills := gsInnocentKills + 1;",
                   "end;",
                   ""]
                + srce[end_at:])
    script_line = end_at + 1          # +1 for inserted declaration
    assign_line = script_line + 2
    endscript_line = script_line + 3
    assert new_srce[script_line] == "script InnocentKilled;"
    assert "gsInnocentKills :=" in new_srce[assign_line]

    # LINE: existing entries shift +1 after declaration insertion.
    adj_line = [ln + 1 if ln > decl_at else ln for ln in line]
    # Appended script: prologue 5, load 6, push 5, add 3, store 4, epilogue 7.
    ins_code = ([16, 10, 17, 10, 9]                 # prologue (Bart01)
                + [20, 1, 4, GS_OFFSET, 16, 1]      # own-var load (SCC form)
                + [18, 1, 1, 15, 4]                 # push int 1 (Bart01)
                + [49, 1, 4]                        # int add (Bart01)
                + [22, 4, GS_OFFSET, 1]             # own-var store (SCC form)
                + [17, 9, 10, 15, 10, 59, 0])       # epilogue
    assert len(ins_code) == 30
    ins_line = ([script_line] * 6 + [assign_line] * 18
                + [endscript_line] * 6)
    assert len(ins_line) == 30

    set_sec(secs, "SCPT", get_sec(secs, "SCPT")
            + scpt_entry("innocentkilled", 104, len(code) * 4))
    set_sec(secs, "CODE", pack_words(code + ins_code))
    set_sec(secs, "DATA", data + struct.pack("<I", 0))
    set_sec(secs, "STAB", get_sec(secs, "STAB")
            + stab_entry("gsinnocentkills", (GS_OFFSET, 4, 1, 2, 0)))
    set_sec(subs, "SRCE", "\r\n".join(new_srce).encode("latin1"))
    set_sec(subs, "LINE", pack_words(adj_line + ins_line))
    set_sec(secs, "DBUG", build_dbug(subs))
    smem = recompute_mem(secs)
    out = build_scc(ver, secs)
    # Re-parse audit.
    ver2, secs2 = parse_scc(out)
    assert build_scc(ver2, secs2) == out
    assert words(get_sec(secs2, "CODE"))[:len(code)] == code
    info = {"size_before": len(d), "size_after": len(out),
            "gs_offset": GS_OFFSET, "script_code_offset": len(code) * 4,
            "ins_words": ins_code, "smem": smem}
    print("SCC new size", len(out), "growth", len(out) - len(d), flush=True)
    return out, info

# ---------- GXT ----------
def parse_gxt(d):
    assert d[:4] == b"TKEY"
    tsz = struct.unpack_from("<I", d, 4)[0]
    assert d[8 + tsz:12 + tsz] == b"TDAT"
    tdsz = struct.unpack_from("<I", d, 12 + tsz)[0]
    assert 8 + tsz + 8 + tdsz == len(d), (tsz, tdsz, len(d))
    ents = []
    for p in range(8, 8 + tsz, 16):
        off, dur = struct.unpack_from("<I", d, p)[0], struct.unpack_from("<I", d, p + 12)[0]
        name = d[p + 4:p + 12].split(b"\x00")[0].decode("latin1")
        ents.append([off, name, dur])
    assert [e[1] for e in ents] == sorted(e[1] for e in ents), "GXT not sorted"
    return ents, d[16 + tsz:]

def build_gxt(ents, tdat):
    out = bytearray(b"TKEY" + struct.pack("<I", len(ents) * 16))
    for off, name, dur in ents:
        nb = name.encode("latin1")
        assert len(nb) <= 8
        out += struct.pack("<I", off) + nb + b"\x00" * (8 - len(nb)) \
            + struct.pack("<I", dur)
    out += b"TDAT" + struct.pack("<I", len(tdat)) + tdat
    return bytes(out)

def gxt_text(d, ents, key):
    tsz = struct.unpack_from("<I", d, 4)[0]
    base = 16 + tsz
    for off, name, dur in ents:
        if name == key:
            j, chars = base + off, []
            while struct.unpack_from("<H", d, j)[0]:
                chars.append(struct.unpack_from("<H", d, j)[0]); j += 2
            return "".join(chr(c) for c in chars)
    return None

def transform_gxt(d, new_keys, label):
    ents, tdat = parse_gxt(d)
    assert build_gxt(ents, tdat) == d, label + " GXT round-trip NOT byte-stable - ABORT"
    print(label, "GXT round-trip byte-identical,", len(ents), "entries", flush=True)
    for key, text, dur in new_keys:
        assert key not in [e[1] for e in ents], key
        off = len(tdat)
        tdat = tdat + text.encode("utf-16-le") + b"\x00\x00"
        ents.append([off, key, dur])
    ents.sort(key=lambda e: e[1])
    out = build_gxt(ents, tdat)
    ents2, _ = parse_gxt(out)
    for key, text, dur in new_keys:
        assert gxt_text(out, ents2, key) == text, key
    print(label, "GXT new size", len(out), "growth", len(out) - len(d), flush=True)
    return out, {"size_before": len(d), "size_after": len(out),
                 "entries_before": len(ents) - len(new_keys),
                 "new_keys": {k: t for k, t, _ in new_keys}}

# ---------- 2. A07_2T.MLS new Civvy block ----------
def civvy_block():
    srce = ["scriptmain CivvyScript;",
            "",
            "entity",
            "\tCivvy(hunter) : et_name;",
            "",
            "{Original innocent ending: count the kill in gamescript}",
            "script OnDeath;",
            "begin",
            "\tDisplayGameText('LEOAPPR');",
            "\tRunScript('manhunt', 'InnocentKilled');",
            "end;",
            "",
            "end.",
            ""]
    data, offs = append_data_strings(b"", ["LEOAPPR", "manhunt", "InnocentKilled"])
    code = ([16, 10, 17, 10, 9]
            + [33] + seg("LEOAPPR", offs["LEOAPPR"]) + [260]
            + [33] + seg("manhunt", offs["manhunt"])
            + [33] + seg("InnocentKilled", offs["InnocentKilled"]) + [228]
            + [17, 9, 10, 15, 10, 59, 0])
    assert len(code) == 47, len(code)
    line = [0] * 6 + [8] * 12 + [9] * 23 + [10] * 6
    assert len(line) == 47
    subs = [["SRCE", "\r\n".join(srce).encode("latin1")],
            ["LINE", pack_words(line)],
            ["TRCE", struct.pack("<I", 0)]]
    secs = [["SCPT", scpt_entry("ondeath", 30, 0)],
            ["NAME", b"civvyscript" + b"\x00" * 5],
            ["ENTT", struct.pack("<I", 0) + b"civvy(hunter)" + b"\x00" * 51],
            ["CODE", pack_words(code)],
            ["DATA", data],
            ["SMEM", struct.pack("<I", 0)],
            ["DBUG", build_dbug(subs)],
            ["DMEM", struct.pack("<I", 0)],
            ["STAB", b""]]
    assert len(get_sec(secs, "ENTT")) == 68
    recompute_mem(secs)
    return secs

def block_size(secs):
    return 8 + sum(8 + len(p) for _, p in secs)

def transform_a07(d, local_test):
    ver, blocks = parse_mls(d)
    assert build_mls(ver, blocks) == d, "A07 MLS round-trip NOT byte-stable - ABORT"
    print("A07 MLS round-trip byte-identical,", len(blocks), "blocks", flush=True)
    assert len(blocks) == 26
    orig_code = [get_sec(s, "CODE") for s in blocks]
    new_block = civvy_block()
    growth = block_size(new_block)
    print("civvy block bytes", growth, flush=True)

    # Trim dead SRCE comment/blank lines totalling exactly growth
    # (Stage 2 method), preferring blocks 18/20, then others.
    cand = []  # (block, line_idx, bytes)
    for bi in [18, 20] + [i for i in range(26) if i not in (18, 20)]:
        for i, ln in enumerate(srce_lines(blocks[bi])):
            s = ln.strip()
            if s == "" or (s.startswith("{") and s.endswith("}")):
                cand.append((bi, i, len(ln.encode("latin1")) + 2))
    dp = {0: []}
    for bi, i, ln in cand:
        for total, chosen in list(dp.items())[::-1]:
            nt = total + ln
            if nt <= growth and nt not in dp:
                dp[nt] = chosen + [(bi, i)]
        if growth in dp:
            break
    assert growth in dp, ("no exact SRCE trim for %d bytes" % growth)
    remove = {}
    for bi, i in dp[growth]:
        remove.setdefault(bi, []).append(i)
    print("trimming dead SRCE lines:", {k: len(v) for k, v in remove.items()},
          flush=True)
    for bi, idxs in remove.items():
        secs = blocks[bi]
        subs = parse_dbug(get_sec(secs, "DBUG"))
        srce = get_sec(subs, "SRCE").decode("latin1").split("\r\n")
        line = words(get_sec(subs, "LINE"))
        removed = sorted(idxs)
        for i in removed:
            s = srce[i].strip()
            assert s == "" or (s.startswith("{") and s.endswith("}")), (bi, i)
        adj = [ln - sum(1 for r in removed if r < ln) for ln in line]
        new_srce = [l for i, l in enumerate(srce) if i not in set(removed)]
        set_sec(subs, "SRCE", "\r\n".join(new_srce).encode("latin1"))
        set_sec(subs, "LINE", pack_words(adj))
        set_sec(secs, "DBUG", build_dbug(subs))
        recompute_mem(secs)

    blocks.append(new_block)
    out = build_mls(ver, blocks)
    assert len(out) == len(d), (len(out), len(d))
    ver2, blocks2 = parse_mls(out)
    assert build_mls(ver2, blocks2) == out and len(blocks2) == 27
    for i in range(26):
        assert get_sec(blocks2[i], "CODE") == orig_code[i], ("CODE changed", i)
    assert get_sec(blocks2[26], "NAME").split(b"\x00")[0] == b"civvyscript"
    if not local_test:
        # Stage 2 Civvy spawn + Stage 5 deagle constants preserved.
        code18 = words(get_sec(blocks2[18], "CODE"))
        assert code18[1868:1880] == [33, 4, 1, 2384, 18, 2, 14, 16, 1, 16, 2, 333]
        assert 333 in code18 and 338 in code18 and 367 in code18 and 369 in code18
    info = {"size": len(d), "blocks_before": 26, "blocks_after": 27,
            "civvy_block_bytes": growth,
            "trimmed_lines": {str(k): sorted(v) for k, v in remove.items()}}
    return out, info

# ---------- 4. A18_MA.MLS danny branch ----------
def transform_a18(d):
    ver, blocks = parse_mls(d)
    assert build_mls(ver, blocks) == d, "A18 MLS round-trip NOT byte-stable - ABORT"
    print("A18 MLS round-trip byte-identical,", len(blocks), "blocks", flush=True)
    bi = 31
    secs = blocks[bi]
    assert get_sec(secs, "NAME").split(b"\x00")[0] == b"danny"
    code = words(get_sec(secs, "CODE"))
    subs = parse_dbug(get_sec(secs, "DBUG"))
    srce = get_sec(subs, "SRCE").decode("latin1").split("\r\n")
    line = words(get_sec(subs, "LINE"))
    assert len(line) == len(code)
    # Insertion point: SetLevelCompleted (516) after CutsceneEnd.
    slc = [i for i, l in enumerate(srce) if l.strip() == "SetLevelCompleted;"]
    assert len(slc) == 1, slc
    slc_line = slc[0]
    # LINE convention: a statement's first word is attributed to the
    # previous statement's line, so the 516 word sits just before the
    # first word attributed to the SetLevelCompleted line.
    ins_word = next(j for j, l in enumerate(line) if l == slc_line) - 1
    assert code[ins_word] == 516, code[ins_word]
    assert code[ins_word - 1] == 329, code[ins_word - 1]  # CutsceneEnd native
    ins_byte = ins_word * 4
    print("danny insert word", ins_word, "line", slc_line, flush=True)

    data, offs = append_data_strings(get_sec(secs, "DATA"),
                                     ["LEOWAY", "MERCYEND"])
    def if_stmt(jump_op, key, start_word):
        # cond 14 + if-form 13 + DisplayGameText 12 = 39 words.
        a_off = (start_word + 14 + 6) * 4     # offset of [36,1,0,63,B]
        b_off = (start_word + 39) * 4         # after then-statement
        return ([30, GS_OFFSET, 4, 1, 16, 1]          # game_var load
                + [18, 1, 0, 15, 4]                   # push int 0
                + [35, 4, 1]                          # compare
                + [18, 1, 1, jump_op, a_off, 51, 1, 1, 36, 1, 0, 63, b_off]
                + [33] + seg(key, offs[key]) + [260])  # DisplayGameText
    ins = (if_stmt(66, "LEOWAY", ins_word)            # > 0 (A06 form)
           + if_stmt(63, "MERCYEND", ins_word + 39)   # = 0 (A07 form)
           + [18, 1, 5000, 16, 1, 106])               # sleep(5000)
    assert len(ins) == 84, len(ins)
    delta = len(ins) * 4

    # Fixups in danny block: jump operands, SCPT offsets, STAB refs.
    fixups = 0
    for i in range(len(code) - 1):
        if code[i] in (57, 60, 61, 63, 64, 66) and code[i + 1] % 4 == 0 \
                and 512 <= code[i + 1] <= len(code) * 4 \
                and code[i + 1] >= ins_byte:
            code[i + 1] += delta
            fixups += 1
    scpt = bytearray(get_sec(secs, "SCPT"))
    scpt_fix = []
    for e in range(len(scpt) // 72):
        o = e * 72 + 68
        val = struct.unpack_from("<I", scpt, o)[0]
        if val >= ins_byte:
            struct.pack_into("<I", scpt, o, val + delta)
            scpt_fix.append(scpt[e * 72:e * 72 + 32].split(b"\x00")[0].decode())
    stab = bytearray(get_sec(secs, "STAB"))
    p = 0
    while p + 52 <= len(stab):
        count = struct.unpack_from("<i", stab, p + 48)[0]
        for k in range(count):
            o = p + 52 + 4 * k
            val = struct.unpack_from("<I", stab, o)[0]
            if val >= ins_byte:
                struct.pack_into("<I", stab, o, val + delta)
        p += 52 + 4 * count
    assert p == len(stab)
    # Append gs STAB entry; refs = load operand byte offsets.
    ref1 = ins_byte + 4
    ref2 = ins_byte + 39 * 4 + 4
    stab += stab_entry("gsinnocentkills", (-1, -1, -2, 2, 2), (ref1, ref2))

    # SRCE: declaration in VAR block + 3 lines before SetLevelCompleted.
    decl_at = next(i for i, l in enumerate(srce)
                   if "lastTeleported, faded : boolean;" in l)
    new_srce = (srce[:decl_at + 1]
                + ["\tgsInnocentKills : game_var integer;"]
                + srce[decl_at + 1:slc_line]
                + ["\tif gsInnocentKills > 0 then DisplayGameText('LEOWAY');",
                   "\tif gsInnocentKills = 0 then DisplayGameText('MERCYEND');",
                   "\tsleep(5000);"]
                + srce[slc_line:])
    if1_line = slc_line + 1
    # LINE: +1 after declaration; inserted words map to new lines;
    # SetLevelCompleted line shifts +4 total.
    adj = [ln + 1 if ln > decl_at else ln for ln in line]
    adj = [ln + 3 if ln >= slc_line + 1 else ln for ln in adj]
    ins_line = [if1_line] * 39 + [if1_line + 1] * 39 + [if1_line + 2] * 6
    new_line = adj[:ins_word] + ins_line + adj[ins_word:]

    new_code = code[:ins_word] + ins + code[ins_word:]
    set_sec(secs, "SCPT", bytes(scpt))
    set_sec(secs, "CODE", pack_words(new_code))
    set_sec(secs, "DATA", data)
    set_sec(secs, "STAB", bytes(stab))
    set_sec(subs, "SRCE", "\r\n".join(new_srce).encode("latin1"))
    set_sec(subs, "LINE", pack_words(new_line))
    set_sec(secs, "DBUG", build_dbug(subs))
    recompute_mem(secs)
    out = build_mls(ver, blocks)
    ver2, blocks2 = parse_mls(out)
    assert build_mls(ver2, blocks2) == out
    code2 = words(get_sec(blocks2[bi], "CODE"))
    assert code2[ins_word + 84] == 516
    assert code2[ins_word + 1] == GS_OFFSET and code2[ins_word + 40] == GS_OFFSET
    for i, s in enumerate(blocks2):
        if i != bi:
            assert s == parse_mls(d)[1][i], ("block changed", i)
    info = {"size_before": len(d), "size_after": len(out),
            "growth": len(out) - len(d), "insert_word": ins_word,
            "inserted_words": len(ins), "code_fixups": fixups,
            "scpt_fixups": scpt_fix, "stab_refs": [ref1, ref2],
            "data_offsets": offs}
    print("A18 MLS new size", len(out), "growth", len(out) - len(d), flush=True)
    return out, info

# ---------- 6. NEOMENU epilogue page ----------
ENDING_PAGE = (
    'RECORD PAGE\r\n'
    '\tPAGENAME\t"innocent ending"\r\n'
    '\tPARENT\t\t"episode rating"\r\n'
    '\tPIC\t\t"start_bkgrnd_pause"\t-0.01,-0.01 \t1.02,1.02\r\n'
    '\tCENTERITEMS\tmiddle\t\t0.5\r\n'
    '\tDEFAULT_COLOR 150, 30, 0, 170\r\n'
    '\tTEXT\t\t"INNOC1"\t\t0.08,0.1\t1.3,1.4\r\n'
    '\tDEFAULT_COLOR 200, 210, 175, 170\r\n'
    '\tTEXT\t\t"INNOC2"\t0.3,0.38\t1,1\r\n'
    '\tTEXT\t\t"INNOC3"\t0.3,0.46\t1,1\r\n'
    '\tTEXT\t\t"INNOC4"\t0.3,0.54\t1,1\r\n'
    '\tLINKTOPAGE\t"episode rating"\t0.4,0.74\t"CONTINU"\tBACKGRDSWEEP\r\n'
    '\tBUTTONINFO\t"MUPD"\r\n'
    '\tBUTTONINFO\t"SELECT"\r\n'
    '\tBUTTONINFO\t"BACKT"\r\n'
    'END\r\n'
    '\r\n'
)
ENDING_LINK = '\tLINKTOPAGE\t"innocent ending"\t0.08,0.82\t"INNOC1"\tBACKGRDSWEEP\r\n'

def parse_neomenu(b):
    lines = b.decode("latin1").split("\r\n")
    records, cur = [], None
    for ln, line in enumerate(lines):
        s = line.strip()
        if not s or s.startswith("#"):
            continue
        tok = s.split()[0].split("\t")[0]
        if tok == "RECORD":
            assert cur is None, ("nested RECORD", ln)
            cur = {"type": s.split()[1], "start": ln, "pagename": None,
                   "links": [], "texts": []}
            records.append(cur)
        elif tok == "END":
            assert cur is not None
            cur["end"] = ln
            cur = None
        elif cur is not None:
            m = re.search(r'"([^"]*)"', s)
            if tok == "PAGENAME" and m:
                cur["pagename"] = m.group(1)
            elif tok == "LINKTOPAGE" and m:
                cur["links"].append(m.group(1))
            elif tok in ("TEXT", "FLEXTEXT") and m:
                cur["texts"].append(m.group(1))
    assert cur is None
    return lines, records

def transform_neomenu(d, local_test):
    lines, records = parse_neomenu(d)
    assert "\r\n".join(lines).encode("latin1") == d, \
        "NEOMENU round-trip NOT byte-stable - ABORT"
    print("NEOMENU round-trip byte-identical,", len(records), "records", flush=True)
    names = [r["pagename"] for r in records if r["pagename"]]
    assert "innocent ending" not in names
    host_name = "episode rating" if "episode rating" in names \
        else "ingame completed save"
    if not local_test:
        assert host_name == "episode rating", "Stage 4 rating page missing - ABORT"
    page = ENDING_PAGE if host_name == "episode rating" else \
        ENDING_PAGE.replace('"episode rating"', '"ingame completed save"')
    added_len = len((page + ENDING_LINK).encode("latin1"))
    cand = []
    for i, line in enumerate(lines):
        s = line.strip()
        if s.startswith("#") and "ADDTOSELECTIONLIST" not in s \
                and not s.startswith("#RECORD") and not s.startswith("#\t"):
            cand.append((i, len(line.encode("latin1")) + 2))
    dp = {0: []}
    for i, ln in cand:
        for total, chosen in list(dp.items())[::-1]:
            nt = total + ln
            if nt <= added_len and nt not in dp:
                dp[nt] = chosen + [i]
        if added_len in dp:
            break
    assert added_len in dp, ("no exact comment trim for %d bytes" % added_len)
    remove = sorted(dp[added_len])
    rec = [r for r in records if r["pagename"] == host_name][0]
    link_at = next(i for i in range(rec["start"], rec["end"])
                   if lines[i].strip().startswith("BUTTONINFO"))
    new_lines = []
    for i, line in enumerate(lines):
        if i in remove:
            continue
        if i == link_at:
            new_lines.append(ENDING_LINK.rstrip("\r\n"))
        new_lines.append(line)
    assert new_lines[-1] == ""
    new_lines = new_lines[:-1] + page.split("\r\n")
    out = "\r\n".join(new_lines).encode("latin1")
    assert len(out) == len(d), (len(out), len(d))
    lines2, records2 = parse_neomenu(out)
    names2 = [r["pagename"] for r in records2 if r["pagename"]]
    assert names2.count("innocent ending") == 1
    ending = [r for r in records2 if r["pagename"] == "innocent ending"][0]
    assert ending["links"] == [host_name]
    assert ending["texts"] == ["INNOC1", "INNOC2", "INNOC3", "INNOC4"]
    host = [r for r in records2 if r["pagename"] == host_name][0]
    assert "innocent ending" in host["links"]
    before = Counter(l for l in lines if l.strip() and not l.strip().startswith("#"))
    after = Counter(l for l in lines2 if l.strip() and not l.strip().startswith("#"))
    assert not (before - after), ("retail lines lost", before - after)
    info = {"size": len(d), "host_page": host_name, "added_bytes": added_len,
            "removed_comment_lines": remove}
    print("NEOMENU innocent ending page added, size unchanged", len(out), flush=True)
    return out, info

# ---------- ISO helpers ----------
def iso_files(f):
    """path -> (extent, size, flags, dir_record_abs_offset)"""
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
            sz_be = struct.unpack_from(">I", rec, 14)[0]
            assert sz == sz_be, (path, sz, sz_be)
            flags, nl = rec[25], rec[32]
            name = rec[33:33 + nl].decode("ascii", "replace")
            if name not in ("\x00", "\x01"):
                out[path + name] = (ext, sz, flags, extent * 2048 + off)
                if flags & 2:
                    out.update(parse(ext, sz, path + name + "/"))
            off += ln
        return out
    return parse(struct.unpack_from("<I", root, 2)[0],
                 struct.unpack_from("<I", root, 10)[0])

TARGETS = {
    "scc": "GLOBAL/GAME.SCC;1",
    "game_gxt": "GLOBAL/GAME.GXT;1",
    "neomenu": "GLOBAL/INITSCR/NEOMENU.TXT;1",
    "a07_mls": "LEVELS/A07_2T/A07_2T.MLS;1",
    "a07_gxt": "LEVELS/A07_2T/A07_2T.GXT;1",
    "a18_mls": "LEVELS/A18_MA/A18_MA.MLS;1",
    "a18_gxt": "LEVELS/A18_MA/A18_MA.GXT;1",
}

def inspect_iso(path):
    with open(path, "rb") as f:
        files = iso_files(f)
        elf = [k for k in files if "SLUS_216.13" in k.upper()][0]
        elf_ext = files[elf][0]
        def word(va):
            f.seek(elf_ext * 2048 + (va - 0x100000 + 0x1000))
            return struct.unpack("<I", f.read(4))[0]
        out = {"elf_extent": elf_ext, "gate_word": word(0x228380),
               "cheat_words": {hex(va): word(va) for va in CHEAT_WORDS},
               "files": {}}
        for label, suffix in TARGETS.items():
            k = [k for k in files if k.upper().endswith(suffix)][0]
            e, sz, _, rec_off = files[k]
            f.seek(e * 2048)
            b = f.read(sz)
            out["files"][label] = {"path": k, "extent": e, "size": sz,
                                   "rec_off": rec_off, "bytes": b,
                                   "sha256": sha256_bytes(b),
                                   "slack": ((sz + 2047) // 2048) * 2048 - sz}
        ini_k = [k for k in files if k.upper().startswith("GLOBAL/LVLSETUP")][0]
        f.seek(files[ini_k][0] * 2048)
        ini_b = f.read(files[ini_k][1])
        out["ini_colramp_lines"] = [l.strip() for l in
                                    ini_b.decode("ascii", "replace").splitlines()
                                    if "COLRAMP" in l.upper()]
        ent_k = [k for k in files if k.upper().endswith("A07_2T/ENTINST.BIN;1")][0]
        e, sz, _, _ = files[ent_k]
        f.seek(e * 2048)
        out["entinst_sha256"] = sha256_bytes(f.read(sz))
        out["entinst_extent"] = e
        return out

def diff_ranges_exact(a_path, b_path):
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
    return ranges

def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--source-iso", default=DEF_SOURCE)
    ap.add_argument("--out", default=DEF_OUT)
    ap.add_argument("--report", default=DEF_REPORT)
    ap.add_argument("--local-test", action="store_true",
                    help="skip Stage 6 hash/preservation asserts (local test only)")
    args = ap.parse_args()
    if os.path.exists(args.out):
        print("ABORT exists, not overwriting:", args.out)
        return 2
    if not args.local_test:
        assert os.path.getsize(args.source_iso) == EXPECT_SIZE
    src_sha = sha256_file(args.source_iso)
    print("source sha256", src_sha, flush=True)
    if not args.local_test:
        assert src_sha == EXPECT_STAGE6_SHA, "stage6 hash mismatch - ABORT"

    info = inspect_iso(args.source_iso)
    for label, fi in info["files"].items():
        print(label, fi["path"], "extent", fi["extent"], "size", fi["size"],
              "slack", fi["slack"], "sha256", fi["sha256"][:16], flush=True)
    if not args.local_test:
        assert info["files"]["a07_mls"]["sha256"] == EXPECT_A07_MLS_SHA, \
            "Stage 5 A07 MLS missing - ABORT"
        assert info["gate_word"] == 0, "decap NOP missing - ABORT"
        for va, exp in CHEAT_WORDS.items():
            assert info["cheat_words"][hex(va)] == exp, ("cheat word", hex(va))
        tex = [l for l in info["ini_colramp_lines"]
               if l.upper().startswith("EXECUTION_COLRAMP_TEXTURE")]
        assert len(tex) == 1 and \
            tex[0][len("EXECUTION_COLRAMP_TEXTURE"):].strip().lstrip("=").strip() == ""

    new = {}
    new["scc"], scc_info = transform_scc(info["files"]["scc"]["bytes"])
    new["a07_mls"], a07_info = transform_a07(info["files"]["a07_mls"]["bytes"],
                                             args.local_test)
    new["a18_mls"], a18_info = transform_a18(info["files"]["a18_mls"]["bytes"])
    new["a07_gxt"], a07g_info = transform_gxt(info["files"]["a07_gxt"]["bytes"],
                                              GXT_NEW["A07"], "A07")
    new["a18_gxt"], a18g_info = transform_gxt(info["files"]["a18_gxt"]["bytes"],
                                              GXT_NEW["A18"], "A18")
    new["game_gxt"], gameg_info = transform_gxt(info["files"]["game_gxt"]["bytes"],
                                                GXT_NEW["GAME"], "GAME")
    new["neomenu"], neo_info = transform_neomenu(info["files"]["neomenu"]["bytes"],
                                                 args.local_test)

    # Extent discipline: growth only within sector slack, in place.
    writes = []
    for label, blob in new.items():
        fi = info["files"][label]
        assert len(blob) <= fi["size"] + fi["slack"], \
            (label, len(blob), fi["size"], fi["slack"])
        writes.append((label, fi["extent"] * 2048, len(blob),
                       fi["size"], fi["rec_off"]))
    print("writes", writes, flush=True)

    shutil.copyfile(args.source_iso, args.out)
    with open(args.out, "r+b") as f:
        for label, off, size, old_size, rec_off in writes:
            f.seek(off)
            assert f.read(old_size) == info["files"][label]["bytes"], label
            f.seek(off)
            f.write(new[label])
            if size > old_size:
                # zero-fill rest of final sector beyond new size
                pad_end = off + ((size + 2047) // 2048) * 2048
                f.write(b"\x00" * (pad_end - (off + size)))
                # directory size both-endian update
                f.seek(rec_off + 10)
                f.write(struct.pack("<I", size))
                f.write(struct.pack(">I", size))
        f.flush(); os.fsync(f.fileno())
    assert os.path.getsize(args.out) == os.path.getsize(args.source_iso)

    out_info = inspect_iso(args.out)
    for label in new:
        assert out_info["files"][label]["sha256"] == sha256_bytes(new[label]), label
        assert out_info["files"][label]["size"] == len(new[label]), label
    if not args.local_test:
        assert out_info["gate_word"] == 0, "decap NOP lost"
        for va, exp in CHEAT_WORDS.items():
            assert out_info["cheat_words"][hex(va)] == exp
        assert out_info["ini_colramp_lines"] == info["ini_colramp_lines"]
        assert out_info["entinst_sha256"] == info["entinst_sha256"], \
            "ENTINST (dumpster/vending) changed - ABORT"
        assert b'"episode rating"' in new["neomenu"]
        assert b"civvyscript" in new["a07_mls"]
        assert b"gsinnocentkills" in new["scc"] and b"LEOWAY" in new["a18_mls"]

    # Whole-ISO diff audit vs Stage 6: intended extents + dir size fields.
    allowed = []
    for label, off, size, old_size, rec_off in writes:
        allowed.append((off, off + ((max(size, old_size) + 2047) // 2048) * 2048))
        if size > old_size:
            allowed.append((rec_off + 10, rec_off + 18))
    d1 = diff_ranges_exact(args.source_iso, args.out)
    bad = [(s, e) for s, e in d1
           if not any(a <= s and e <= b for a, b in allowed)]
    print("diff ranges vs stage6:", len(d1), "bad:", bad, flush=True)
    assert d1 and not bad, "diff outside intended writes vs stage6 - ABORT"
    merged = []
    for s, e in d1:
        if merged and s - merged[-1][1] < 4096:
            merged[-1] = (merged[-1][0], e)
        else:
            merged.append((s, e))

    out_sha = sha256_file(args.out)
    assert sha256_file(args.source_iso) == src_sha, "source changed!"
    print("stage7 sha256", out_sha, flush=True)
    report = {
        "stage": "7 ORIGINAL innocent-NPC ending v1 - BUILD+STAGE ONLY, "
                 "not installed, not beta restoration",
        "source_stage6": args.source_iso, "source_sha256": src_sha,
        "patched": args.out, "patched_sha256": out_sha,
        "size": os.path.getsize(args.out),
        "files": {label: {"path": info["files"][label]["path"],
                          "extent": info["files"][label]["extent"],
                          "size_before": info["files"][label]["size"],
                          "size_after": len(new[label]),
                          "sha256_before": info["files"][label]["sha256"],
                          "sha256_after": sha256_bytes(new[label])}
                  for label in new},
        "scc": scc_info, "a07_mls": a07_info, "a18_mls": a18_info,
        "a07_gxt": a07g_info, "a18_gxt": a18g_info, "game_gxt": gameg_info,
        "neomenu": neo_info,
        "diff_vs_stage6_ranges_merged": merged,
        "diff_vs_stage6_ranges_exact_count": len(d1),
        "decap_gate_word": "%08X" % out_info["gate_word"],
        "entinst_sha256": out_info["entinst_sha256"],
        "cheat_words_verified": {hex(k): "%08X" % v
                                 for k, v in CHEAT_WORDS.items()},
        "ini_colramp_lines": out_info["ini_colramp_lines"],
        "scope_limits": [
            "counter session-only (gamescript), no save persistence claimed",
            "RunScript('manhunt','InnocentKilled') link unproven on hardware",
            "game_var store from level script (opcode 29) NOT used - unproven",
            "dancers deferred - hooker*_fake are flashback props",
            "spared implicit in 2-outcome branch; Civvy is only counted innocent",
            "ELF untouched; UDF bridge not updated (Stage 5/6 precedent)",
        ],
        "credit": "Sor3nt Manhunt Toolkit reference tool only; own parsers, "
                  "no MHT code copied or run. Original text/staging.",
        "hardware_test": "PENDING - not installed, not claimed working",
    }
    with open(args.report, "w") as f:
        json.dump(report, f, indent=2)
    print("report", args.report)
    print("STAGE7_BUILD_OK")
    return 0

if __name__ == "__main__":
    sys.exit(main())
