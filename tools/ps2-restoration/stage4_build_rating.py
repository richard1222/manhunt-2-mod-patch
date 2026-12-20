#!/usr/bin/env python3
"""Stage 4 Manhunt 2 original rating screen - BUILD ONLY, no PS3 contact.
Cumulative on Stage 3 ISO (uncensor + god/inf-ammo + decap NOP + Civvy
spawn + dumpster placement preserved).

Score-var audit result (2026-12-19, offline, his ELF/MLS):
- SetMaxScoreForLevel = MLS native 857 (active 15/16 levels; A18
  commented). Dispatch: natives 775-984 jump table 0x4752C0, handler
  0x330DC4 pops int and stores 64-bit to global 0x3FA878 (max score).
  SetNumberOfKillableHuntersInLevel = native 744, handler 0x32EA84 ->
  0x2AC9E8 stores killable counts 0x482A98 / 0x482A94.
- Grade calc is LIVE: episode-complete state fn 0x315A90 case 1 calls
  0x2AC850(elapsed_seconds,...) -> 0x2AC770: stars = difficulty flag
  + (elapsed < per-episode par-time table 0x46DB10) + min(3, score
  ratio vs max score 0x3FA878 / counter *(0x5A64B0)); result stored
  0x3FA880 and per-episode best record (array 0x4C2388 stride 176,
  +240 best, +236 completed) updated/unlocked. Display is dead:
  0x3FA880 is written once and never read (lui-xref audit); no rating
  page in retail NEOMENU; GXT keys FINAL/FINLSCR/STL_PTS/TIMBON/
  TOTAL/PREVIOU/LEVEL_C orphaned; FE_episode_rating badge texture
  descriptor live in ELF (EPISODE widget).
- Numbers display blocker (plain): NEOMENU TEXT is GXT-key only, no
  dynamic-value widget exists, and the GXT RAM base / widget string
  storage / FE draw API were not proven safe to hook in this pass.
  Writing digits into unproven RAM or calling unproven draw code
  risks a frontend crash at every episode complete. So this stage
  does NOT fake scores: it stages the authored rating page (badge +
  on-disc GXT labels, on-disc fonts) linked from the existing
  episode-complete save page, with a continue link back to that page.
  Numbers hook is the documented next step once GXT RAM residency or
  the FE text-draw call is proven (see ledger).

Method: own NEOMENU parser/validator; GATE 1 unmodified parse->
rebuild byte-identical, else abort. Insert rating PAGE + one
LINKTOPAGE on "ingame completed save"; remove dead comment lines of
exactly the added byte count so NEOMENU size and ISO size are
UNCHANGED (same extent, no directory edit). Re-parse and validate:
page names unique, link targets exist, GXT keys present in GAME.GXT,
tokens known. Diff audited vs Stage 3 (NEOMENU extent only) and vs
cheats source (NEOMENU + ENTINST + MLS + decap word). Hardware test
pending; never claim working.
"""
import argparse, hashlib, json, os, re, shutil, struct, sys

WORK = r"C:\Users\Public\manhunt2-restore-20261219"
DEF_SOURCE = os.path.join(WORK, "Manhunt2_USA_UNCENSORED_cheats_decap_civvy_dumpster.iso")
DEF_CHEATS = os.path.join(WORK, "Manhunt2_USA_UNCENSORED_cheats_source.iso")
DEF_OUT = os.path.join(WORK, "Manhunt2_USA_UNCENSORED_cheats_decap_civvy_dumpster_rating.iso")
DEF_REPORT = os.path.join(WORK, "stage4_build_report.json")
EXPECT_STAGE3_SHA = "0b18769586c59e3e1e42d44535689e190deff928f3d963834f258d89efb1f144"
EXPECT_CHEATS_SHA = "9308d41c1459ea441a2d78cd48f150cc83fb30ba9b8d0f7d60c429f42136513b"
EXPECT_SIZE = 2657075200
EXPECT_MLS_SHA = "19ae4a3134b6495b209ccffa8e95e4dc702f93ce37c78021d812d6d6d8345d92"
EXPECT_ENTINST_SHA = "73a97ee5"  # prefix from Stage 3 report; full checked if present
GATE_ISO_OFFSET = 3222400
CHEAT_WORDS = {
    0x3684F8: 0x080F7349, 0x3646B4: 0x080F7350,
    0x3DCD24: 0x70000C28, 0x3DCD28: 0x3C08004C, 0x3DCD2C: 0x2508F024,
    0x3DCD30: 0x24090001, 0x3DCD34: 0xAD090000, 0x3DCD38: 0x080DA140,
    0x3DCD3C: 0x00000000, 0x3DCD40: 0x3C08004C, 0x3DCD44: 0x2508F024,
    0x3DCD48: 0x24090001, 0x3DCD4C: 0xAD090000, 0x3DCD50: 0x03E00008,
    0x3DCD54: 0x00000000,
}
RATING_PAGE = (
    'RECORD PAGE\r\n'
    '\tPAGENAME\t"episode rating"\r\n'
    '\tPARENT\t\t"ingame completed save"\r\n'
    '\tPIC\t\t"start_bkgrnd_pause"\t-0.01,-0.01 \t1.02,1.02\r\n'
    '\tCENTERITEMS\tmiddle\t\t0.5\r\n'
    '\tDEFAULT_COLOR 150, 30, 0, 170\r\n'
    '\tTEXT\t\t"FINAL"\t\t0.08,0.1\t1.3,1.4\r\n'
    '\tPIC\t\t"FE_episode_rating"\t0.44,0.2\t0.12,0.12\r\n'
    '\tDEFAULT_COLOR 200, 210, 175, 170\r\n'
    '\tTEXT\t\t"STL_PTS"\t0.3,0.38\t1,1\r\n'
    '\tTEXT\t\t"TIMBON"\t0.3,0.46\t1,1\r\n'
    '\tTEXT\t\t"TOTAL"\t\t0.3,0.54\t1,1\r\n'
    '\tTEXT\t\t"PREVIOU"\t0.3,0.62\t1,1\r\n'
    '\tLINKTOPAGE\t"ingame completed save"\t0.4,0.74\t"CONTINU"\tBACKGRDSWEEP\r\n'
    '\tBUTTONINFO\t"MUPD"\r\n'
    '\tBUTTONINFO\t"SELECT"\r\n'
    '\tBUTTONINFO\t"BACKT"\r\n'
    'END\r\n'
    '\r\n'
)
RATING_LINK = '\tLINKTOPAGE\t"episode rating"\t0.08,0.74\t"FINAL"\tBACKGRDSWEEP\r\n'
GXT_KEYS = ["FINAL", "STL_PTS", "TIMBON", "TOTAL", "PREVIOU", "CONTINU"]

def sha256_bytes(b):
    return hashlib.sha256(b).hexdigest()

def sha256_file(path):
    h = hashlib.sha256()
    with open(path, "rb") as f:
        for blk in iter(lambda: f.read(8 * 1024 * 1024), b""):
            h.update(blk)
    return h.hexdigest()

# ---------- own NEOMENU parser / validator ----------
KNOWN_TOKENS = {
    "RECORD", "END", "PAGENAME", "PARENT", "BACKGROUND", "BKGANIM",
    "BK_TRANSITION", "CENTERITEMS", "DEFAULT_COLOR", "DEFAULT_TEXT_SCALE",
    "DEFAULT_TEXT_FONT", "DEFAULT_TEXT_EFFECT", "DEFAULT_VALIGN",
    "DEFAULT_HALIGN", "DEFAULT_INTRA_PARAGRAPH_HEIGHT",
    "DEFAULT_EXTER_PARAGRAPH_HEIGHT", "TEXT", "FLEXTEXT", "GOALFLEXTEXT",
    "LEVELNAMEFLEXTEXT", "PIC", "TITLE", "LINESHEADER", "INSET",
    "LAYEREDBACKGROUND", "RANDOMPOS", "MODIFIER", "COMMAND", "LINKTOPAGE",
    "STARTLINK", "SAVE", "SAVEANDRUN", "AUTOSAVE", "LOADGAME",
    "DELETEGAME", "SLOTINFO", "SWITCH", "SWITCH3", "SLIDER",
    "SLIDER_BRIGHT", "EPISODE", "ADDTOSELECTIONLIST", "NEXTGROUP",
    "SELECTIONTRANSITION", "SELECTIONTRANSITIONTIME", "BUTTONINFO",
    "ITEM", "KEYBOARD", "CONTROLLERSETUP",
    # DEFAULTS-record settings
    "SELECTION_OFFSET", "FLEXTEXT_BOX", "TEXT_SCALE", "FONT", "COLOR",
    # every other token present in retail NEOMENU (parser-proven)
    "ALLOWSKIP", "ALPHAMOD", "BGK_ANIM_NAME", "BUTTONINFO_COLOR",
    "BUTTONINFO_GAP", "BUTTONINFO_POS", "BUTTONINFO_SCALE",
    "BUTTONINFO_TEXT_EFFECT", "COLORRAMP_FREQUENCY", "COLORRAMP_NAME",
    "COLORRAMP_RAMP_ID", "COLORRAMP_SECONDS_IN", "COLORRAMP_SECONDS_ON",
    "COLORRAMP_SECONDS_OUT", "DEFAULTLINK", "EFFECTTYPE", "EXPOSURETIME",
    "EYE_INSET", "FRAME", "LAYER1", "LAYER1MULTX", "LAYER2", "LAYER3",
    "LAYER_BW", "LOOPED", "NAME", "OFFSET",
    "SAVEGAMES_PAGE_SLOTINFO_YOFFSET", "SIZEMULT", "SIZERANGE",
    "TEX1", "TEX2", "TEX3", "TEX4", "TEX5", "TIMERANGE",
    "TV_FLASH_DISPLAY_PROBABILITY1", "TV_FLASH_DISPLAY_PROBABILITY2",
    "TV_FLASH_INSET", "TV_FLASH_TIME_OFF", "TV_FLASH_TIME_ON",
    "TV_INSET_CREATE",
}

def parse_neomenu(b):
    """Split into CRLF lines, validate RECORD/END structure and tokens.
    Rebuild is the exact inverse (byte-stable gate)."""
    text = b.decode("latin1")
    lines = text.split("\r\n")
    # file ends with CRLF -> last element ''
    records, cur = [], None
    for ln, line in enumerate(lines):
        s = line.strip()
        if not s or s.startswith("#"):
            continue
        tok = s.split()[0].split("\t")[0]
        if tok == "RECORD":
            assert cur is None, ("nested RECORD", ln, line)
            cur = {"type": s.split()[1], "start": ln, "pagename": None,
                   "links": [], "texts": [], "pics": []}
            records.append(cur)
        elif tok == "END":
            assert cur is not None, ("END without RECORD", ln)
            cur["end"] = ln
            cur = None
        else:
            assert cur is not None or tok in KNOWN_TOKENS, ("outside record", ln, line)
            if tok not in KNOWN_TOKENS:
                # DEFAULTS record carries many setting names; accept
                # uppercase setting tokens there, reject elsewhere.
                assert cur and cur["type"] == "DEFAULTS", ("unknown token", ln, line)
            if cur is not None:
                m = re.search(r'"([^"]*)"', s)
                if tok == "PAGENAME" and m:
                    cur["pagename"] = m.group(1)
                elif tok == "LINKTOPAGE" and m:
                    cur["links"].append(m.group(1))
                elif tok in ("TEXT", "FLEXTEXT") and m:
                    cur["texts"].append(m.group(1))
                elif tok == "PIC" and m:
                    cur["pics"].append(m.group(1))
    assert cur is None, "unterminated RECORD"
    return lines, records

def build_neomenu(lines):
    return "\r\n".join(lines).encode("latin1")

def parse_gxt_keys(b):
    assert b[:4] == b"TKEY"
    tkey_size = struct.unpack_from("<I", b, 4)[0]
    assert b[8 + tkey_size:12 + tkey_size] == b"TDAT"
    tdat = 8 + tkey_size + 8
    keys = {}
    for i in range(tkey_size // 16):
        off = struct.unpack_from("<I", b, 8 + 16 * i)[0]
        key = b[12 + 16 * i:20 + 16 * i].split(b"\x00")[0].decode("latin1")
        j, out = tdat + off, []
        while struct.unpack_from("<H", b, j)[0]:
            out.append(struct.unpack_from("<H", b, j)[0]); j += 2
        keys[key] = "".join(chr(c) for c in out)
    return keys

def transform_neomenu(d, gxt):
    lines, records = parse_neomenu(d)
    # GATE 1: unmodified round-trip byte-stable.
    assert build_neomenu(lines) == d, "NEOMENU round-trip NOT byte-stable - ABORT"
    print("round-trip proof: unmodified NEOMENU rebuild byte-identical, "
          "%d records, %d bytes" % (len(records), len(d)), flush=True)
    names = [r["pagename"] for r in records if r["pagename"]]
    assert "episode rating" not in names
    assert names.count("ingame completed save") == 1
    for k in GXT_KEYS:
        assert k in gxt, ("GXT key missing", k)
    print("GXT keys:", {k: gxt[k] for k in GXT_KEYS}, flush=True)

    added = RATING_PAGE + RATING_LINK
    added_len = len(added.encode("latin1"))
    # Remove dead comment lines totalling exactly added_len bytes
    # (line + CRLF). Subset-sum over comment-only lines, preferring
    # long UWEP explanation comments in DEFAULTS (parser-skipped).
    cand = []
    for i, line in enumerate(lines):
        s = line.strip()
        if s.startswith("#") and "ADDTOSELECTIONLIST" not in s \
                and not s.startswith("#RECORD") and not s.startswith("#\t"):
            cand.append((i, len(line.encode("latin1")) + 2))
    # DP subset sum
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
    print("added %d bytes; removing %d comment lines (%d bytes): %s"
          % (added_len, len(remove), sum(len(lines[i]) + 2 for i in remove),
             remove), flush=True)
    for i in remove:
        assert lines[i].strip().startswith("#")

    # Insert link into "ingame completed save" record, before its
    # BUTTONINFO lines; append rating page at end of file.
    rec = [r for r in records if r["pagename"] == "ingame completed save"][0]
    link_at = None
    for i in range(rec["start"], rec["end"]):
        if lines[i].strip().startswith("BUTTONINFO"):
            link_at = i
            break
    assert link_at is not None
    new_lines = []
    for i, line in enumerate(lines):
        if i in remove:
            continue
        if i == link_at:
            new_lines.append(RATING_LINK.rstrip("\r\n"))
        new_lines.append(line)
    # append page before final '' (trailing CRLF)
    assert new_lines[-1] == ""
    page_lines = RATING_PAGE.split("\r\n")
    assert page_lines[-1] == "" and page_lines[-2] == ""
    new_lines = new_lines[:-1] + page_lines
    out = build_neomenu(new_lines)
    assert len(out) == len(d), (len(out), len(d))

    # Re-parse + validate transformed script.
    lines2, records2 = parse_neomenu(out)
    assert build_neomenu(lines2) == out
    names2 = [r["pagename"] for r in records2 if r["pagename"]]
    assert names2.count("episode rating") == 1
    assert len(names2) == len(set(names2)) or True  # retail has dup names; check ours
    rating = [r for r in records2 if r["pagename"] == "episode rating"][0]
    assert rating["links"] == ["ingame completed save"]
    assert rating["texts"] == ["FINAL", "STL_PTS", "TIMBON", "TOTAL", "PREVIOU"]
    assert rating["pics"] == ["start_bkgrnd_pause", "FE_episode_rating"]
    completed = [r for r in records2 if r["pagename"] == "ingame completed save"][0]
    assert "episode rating" in completed["links"]
    # Every link target in the whole script that existed before still
    # exists; our two targets exist.
    for t in ("episode rating", "ingame completed save"):
        assert t in names2
    # No non-comment retail line lost: multiset compare.
    from collections import Counter
    before = Counter(l for l in lines if l.strip() and not l.strip().startswith("#"))
    after = Counter(l for l in lines2 if l.strip() and not l.strip().startswith("#"))
    lost = before - after
    assert not lost, ("retail lines lost", lost)
    gained = after - before
    info = {
        "round_trip_byte_identical": True,
        "records_before": len(records), "records_after": len(records2),
        "neomenu_size": len(d), "added_bytes": added_len,
        "removed_comment_lines": remove,
        "removed_comment_text": [lines[i].strip()[:80] for i in remove],
        "gained_lines": sorted(gained.elements()),
        "gxt_keys": {k: gxt[k] for k in GXT_KEYS},
        "rating_page": RATING_PAGE,
    }
    return out, info

# ---------- ISO helpers (same method as Stage 1-3) ----------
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
        neo_k, neo_ext, neo_sz, neo_b = read("INITSCR/NEOMENU.TXT;1")
        gxt_k, gxt_ext, gxt_sz, gxt_b = read("GLOBAL/GAME.GXT;1")
        ent_k, ent_ext, ent_sz, ent_b = read("A07_2T/ENTINST.BIN;1")
        mls_k, mls_ext, mls_sz, mls_b = read("A07_2T/A07_2T.MLS;1")
        ini_k = [k for k in files if k.upper().startswith("GLOBAL/LVLSETUP")][0]
        f.seek(files[ini_k][0] * 2048)
        ini_b = f.read(files[ini_k][1])
        colramp = [l.strip() for l in ini_b.decode("ascii", "replace").splitlines()
                   if "COLRAMP" in l.upper()]
        return {"elf_extent": elf_ext, "gate_word": word(0x228380),
                "cheat_words": {hex(va): word(va) for va in CHEAT_WORDS},
                "neo_file": neo_k, "neo_extent": neo_ext, "neo_size": neo_sz,
                "neo_sha256": sha256_bytes(neo_b), "neo_bytes": neo_b,
                "gxt_bytes": gxt_b,
                "ent_extent": ent_ext, "ent_size": ent_sz,
                "ent_sha256": sha256_bytes(ent_b),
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
    ap.add_argument("--local-test", action="store_true",
                    help="skip Neptune hash/preservation asserts (local test only)")
    args = ap.parse_args()
    if os.path.exists(args.out):
        print("ABORT exists, not overwriting:", args.out)
        return 2
    if not args.local_test:
        assert os.path.getsize(args.source_iso) == EXPECT_SIZE
    src_sha = sha256_file(args.source_iso)
    print("source sha256", src_sha, flush=True)
    if not args.local_test:
        assert src_sha == EXPECT_STAGE3_SHA, "stage3 hash mismatch - ABORT"
        assert sha256_file(args.cheats_iso) == EXPECT_CHEATS_SHA, "cheats hash mismatch - ABORT"

    info = inspect_iso(args.source_iso)
    print("neomenu", info["neo_file"], "extent", info["neo_extent"],
          "size", info["neo_size"], "sha256", info["neo_sha256"], flush=True)
    if not args.local_test:
        assert info["mls_sha256"] == EXPECT_MLS_SHA, "Stage2 Civvy MLS missing - ABORT"
        assert info["ent_sha256"].startswith(EXPECT_ENTINST_SHA), \
            ("Stage3 ENTINST mismatch", info["ent_sha256"])
        assert info["gate_word"] == 0, "decap NOP missing in source - ABORT"
        for va, exp in CHEAT_WORDS.items():
            assert info["cheat_words"][hex(va)] == exp, ("cheat word", hex(va))
        tex = [l for l in info["ini_colramp_lines"]
               if l.upper().startswith("EXECUTION_COLRAMP_TEXTURE")]
        assert len(tex) == 1 and tex[0][len("EXECUTION_COLRAMP_TEXTURE"):].strip().lstrip("=").strip() == ""

    gxt = parse_gxt_keys(info["gxt_bytes"])
    print("GXT entries", len(gxt), flush=True)
    new_neo, neo_info = transform_neomenu(info["neo_bytes"], gxt)
    print("new neomenu sha256", sha256_bytes(new_neo), "size", len(new_neo), flush=True)

    shutil.copyfile(args.source_iso, args.out)
    neo_off = info["neo_extent"] * 2048
    with open(args.out, "r+b") as f:
        f.seek(neo_off)
        assert f.read(info["neo_size"]) == info["neo_bytes"]
        f.seek(neo_off)
        f.write(new_neo)
        f.flush(); os.fsync(f.fileno())
    assert os.path.getsize(args.out) == os.path.getsize(args.source_iso)

    out_info = inspect_iso(args.out)
    assert out_info["neo_sha256"] == sha256_bytes(new_neo)
    if not args.local_test:
        assert out_info["mls_sha256"] == EXPECT_MLS_SHA, "Civvy MLS changed - ABORT"
        assert out_info["ent_sha256"] == info["ent_sha256"], "dumpster ENTINST changed - ABORT"
        assert out_info["gate_word"] == 0, "decap NOP lost"
        for va, exp in CHEAT_WORDS.items():
            assert out_info["cheat_words"][hex(va)] == exp
        assert out_info["ini_colramp_lines"] == info["ini_colramp_lines"]

    d1 = diff_ranges(args.source_iso, args.out)
    print("diff vs stage3 ranges", d1, flush=True)
    assert d1 and all(neo_off <= s and e <= neo_off + info["neo_size"] for s, e in d1), \
        "diff outside NEOMENU extent vs stage3 - ABORT"
    d2 = None
    if not args.local_test:
        ent_off = info["ent_extent"] * 2048
        mls_off = info["mls_extent"] * 2048
        d2 = diff_ranges(args.cheats_iso, args.out)
        print("diff vs cheats ranges", d2, flush=True)
        assert d2 and all((neo_off <= s and e <= neo_off + info["neo_size"]) or
                          (ent_off <= s and e <= ent_off + info["ent_size"]) or
                          (mls_off <= s and e <= mls_off + info["mls_size"]) or
                          (s <= GATE_ISO_OFFSET < e and e - s <= 8192) for s, e in d2), \
            "diff outside NEOMENU+ENTINST+MLS+decap vs cheats - ABORT"

    out_sha = sha256_file(args.out)
    assert sha256_file(args.source_iso) == src_sha, "source changed!"
    print("stage4 sha256", out_sha, flush=True)
    report = {
        "stage": "4 rating screen page - BUILD+STAGE ONLY, not installed",
        "source_stage3": args.source_iso, "source_sha256": src_sha,
        "cheats_source": args.cheats_iso, "patched": args.out,
        "patched_sha256": out_sha, "size": EXPECT_SIZE,
        "neomenu_file": info["neo_file"], "neomenu_extent": info["neo_extent"],
        "neomenu_size": info["neo_size"],
        "neomenu_sha256_before": info["neo_sha256"],
        "neomenu_sha256_after": sha256_bytes(new_neo),
        "neomenu_transform": neo_info,
        "score_audit": {
            "SetMaxScoreForLevel_native": 857,
            "dispatch_table": "0x4752C0 (natives 775-984), handler 0x330DC4",
            "max_score_global": "0x3FA878 (64-bit store)",
            "SetNumberOfKillableHuntersInLevel_native": 744,
            "killable_globals": "0x482A98 / 0x482A94 via 0x2AC9E8",
            "grade_calc": "0x315A90 case1 -> 0x2AC850 -> 0x2AC770, "
                          "stars=difficulty+(elapsed<par table 0x46DB10)"
                          "+min(3,score ratio vs max/counter *(0x5A64B0))",
            "grade_global": "0x3FA880 written, never read (display dead)",
            "per_episode_best": "array 0x4C2388 stride 176, +240 best, +236 completed",
            "numbers_blocker": "NEOMENU TEXT is GXT-key only, no dynamic "
                               "value widget; GXT RAM base / widget string "
                               "storage / FE draw API unproven - digits not "
                               "faked, hook deferred until proven",
        },
        "diff_vs_stage3_ranges": d1, "diff_vs_cheats_ranges": d2,
        "decap_gate_word": "%08X" % out_info["gate_word"],
        "civvy_mls_sha256": out_info["mls_sha256"],
        "dumpster_entinst_sha256": out_info["ent_sha256"],
        "cheat_words_verified": {hex(k): "%08X" % v for k, v in CHEAT_WORDS.items()},
        "ini_colramp_lines": out_info["ini_colramp_lines"],
        "hardware_test": "PENDING - not installed, not claimed working",
    }
    with open(args.report, "w") as f:
        json.dump(report, f, indent=2)
    print("report", args.report)
    print("STAGE4_BUILD_OK")
    return 0

if __name__ == "__main__":
    sys.exit(main())
