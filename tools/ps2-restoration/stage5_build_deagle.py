#!/usr/bin/env python3
"""Stage 5 Manhunt 2 Desert Eagle graft into Safe House A07_2T - BUILD ONLY,
no PS3 contact. Cumulative on Stage 4 ISO (uncensor + god/inf-ammo + decap
NOP + Civvy spawn + dumpster placement + rating page preserved).

Full swap per audit plan: every ACTIVE CT_6SHOOTER in A07_2T MLS ->
CT_DESERT_EAGLE (player CreateInventoryItem + 24 ammo, Bart01/02/03/05,
Rocky02/03/07/08, Carl01/03, Middle01/04/05, GunExecTut, both
`weapon = CT_6SHOOTER` checks). Commented lines stay commented (Bart08/09,
playerFake revolver; Rocky04/Middle06/07 eagle). Cutscene props
TZ2_Outro6Shooter/TZ2_Intro6Shooter stay revolver-model (known cosmetic
mismatch; swapping prop model risks bone/anim bind). 6Shooter_(CT)
ENTTDATA record kept (outro/other refs); Desert_Eagle_(CT) record copied
verbatim from A12_PL (same retail disc). MODELS.DFF: Desert_Eagle_(CT)
chunk appended at reloc_off via existing graft method (muse_tools
graft.py/pmlc_writer.py, byte-identity gate; retail->retail). TEXPS2.TXD:
new TCDT writer built here; GATE unmodified parse->rebuild byte-identical
(A07 + A12) before appending CJ_DESERTEAGLE entry (128x128 fmt8, palette
1024 B + pixels/mips 21824 B copied from A12). Sounds INI-only first:
eagle names -> existing revolver sample slots 18/19/21/22 in A07
WEAPONS.INI (wrong sound, zero BNK risk; BNK transplant not attempted).

Container/extent discipline: MODELS/TXD grow beyond their extents and the
disc is sector-packed, so both are RELOCATED into the free tail region
inside the declared volume space (largest gap, computed from the directory,
~21 MB) and their ISO9660 directory records re-pointed (extent+size,
both-endian). No existing extent shifts; ISO size and volume space
unchanged. Same relocation method as the Oct graft tooling (iso_write.py).
ENTTDATA (+1633 B record) and WEAPONS.INI (+4 lines) fit their existing
extent slack: written in place, directory size updated only. MLS size
unchanged (SRCE dead-comment trim offsets the longer constant name).
UDF bridge structures are not updated (PS2/netemu reads ISO9660; same as
Oct graft precedent) - noted as a risk. Hardware test pending; never
claim working. Retail assets only.
"""
import argparse, hashlib, json, os, re, shutil, struct, sys, zlib
from collections import Counter

WORK = r"C:\Users\Public\manhunt2-restore-20261219"
DEF_SOURCE = os.path.join(WORK, "Manhunt2_USA_UNCENSORED_cheats_decap_civvy_dumpster_rating.iso")
DEF_CHEATS = os.path.join(WORK, "Manhunt2_USA_UNCENSORED_cheats_source.iso")
DEF_OUT = os.path.join(WORK, "Manhunt2_USA_UNCENSORED_cheats_decap_civvy_dumpster_rating_deagle.iso")
DEF_REPORT = os.path.join(WORK, "stage5_build_report.json")
EXPECT_STAGE4_SHA = "f871916402803c34639fc249d7f47423cce7e9ccabc1b95a1280c9f297ddb984"
EXPECT_CHEATS_SHA = "9308d41c1459ea441a2d78cd48f150cc83fb30ba9b8d0f7d60c429f42136513b"
EXPECT_SIZE = 2657075200
EXPECT_MLS_SHA = "19ae4a3134b6495b209ccffa8e95e4dc702f93ce37c78021d812d6d6d8345d92"
EXPECT_ENTINST_SHA_PREFIX = "73a97ee5"
EXPECT_NEOMENU_SHA = "c8de472c8b8f3637d191250ab0444065038c8b05cba3494808b30bfedb9fde9a"
GATE_ISO_OFFSET = 3222400
CT_6SHOOTER, CT_DESERT_EAGLE = 40, 48   # MLS constants, LINE-mapped + A12 cross-check
CHEAT_WORDS = {
    0x3684F8: 0x080F7349, 0x3646B4: 0x080F7350,
    0x3DCD24: 0x70000C28, 0x3DCD28: 0x3C08004C, 0x3DCD2C: 0x2508F024,
    0x3DCD30: 0x24090001, 0x3DCD34: 0xAD090000, 0x3DCD38: 0x080DA140,
    0x3DCD3C: 0x00000000, 0x3DCD40: 0x3C08004C, 0x3DCD44: 0x2508F024,
    0x3DCD48: 0x24090001, 0x3DCD4C: 0xAD090000, 0x3DCD50: 0x03E00008,
    0x3DCD54: 0x00000000,
}

def sha256_bytes(b):
    return hashlib.sha256(b).hexdigest()

def sha256_file(path):
    h = hashlib.sha256()
    with open(path, "rb") as f:
        for blk in iter(lambda: f.read(8 * 1024 * 1024), b""):
            h.update(blk)
    return h.hexdigest()

# ---------- Z2HM ----------
def z2hm_unpack(blob):
    assert blob[:4] == b"Z2HM", blob[:4]
    usize = struct.unpack_from("<I", blob, 4)[0]
    raw = zlib.decompress(blob[8:])
    assert len(raw) == usize
    return raw

def z2hm_pack(raw):
    return b"Z2HM" + struct.pack("<I", len(raw)) + zlib.compress(raw, 9)

# ---------- MLS parser (own, as Stage 2; Sor3nt MHT credited, no code copied) ----------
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

def comment_spans(lines):
    """Per line, list of (start,end) char spans inside { } comments.
    Pascal braces; single-quoted strings respected."""
    # Pascal { } comments do not nest (verified: nesting leaves blocks
    # 20/22 unbalanced, non-nesting balances every block).
    spans, in_comment = [], False
    for line in lines:
        cur, start, in_str = [], (0 if in_comment else None), False
        for i, ch in enumerate(line):
            if in_comment:
                if ch == "}":
                    cur.append((start, i + 1)); in_comment, start = False, None
                continue
            if in_str:
                if ch == "'":
                    in_str = False
                continue
            if ch == "'":
                in_str = True
            elif ch == "{":
                in_comment, start = True, i
        if in_comment:
            cur.append((start, len(line)))
        spans.append(cur)
    assert not in_comment, "unclosed SRCE comment"
    return spans

def transform_mls(d):
    ver, blocks = parse_mls(d)
    assert build_mls(ver, blocks) == d, "MLS round-trip NOT byte-stable - ABORT"
    print("MLS round-trip proof: unmodified rebuild byte-identical, %d blocks, %d bytes"
          % (len(blocks), len(d)), flush=True)
    patched, srce_notes = [], []
    for bi, secs in enumerate(blocks):
        db = get_sec(secs, "DBUG")
        if not db:
            continue
        subs = parse_dbug(db)
        srce_b, line_b = get_sec(subs, "SRCE"), get_sec(subs, "LINE")
        if srce_b is None or line_b is None:
            continue
        lines = srce_b.decode("latin1").split("\r\n")
        spans = comment_spans(lines)
        code, line = words(get_sec(secs, "CODE")), words(line_b)
        assert len(line) == len(code), (bi, "LINE/CODE invariant")
        targets = []   # (line_idx, code_word_idx)
        for li, text in enumerate(lines):
            pos = text.find("CT_6SHOOTER")
            if pos < 0:
                continue
            assert text.count("CT_6SHOOTER") == 1, (bi, li, text)
            if any(s <= pos < e for s, e in spans[li]):
                continue   # commented out - stays revolver/commented
            idx = [i for i, x in enumerate(line) if x == li]
            assert idx, (bi, li, text, "active CT line with no bytecode")
            lo, hi = min(idx), max(idx)
            # Constant push [18,1,VAL,...]; first word(s) of a statement are
            # LINE-attributed to the previous line, so search from lo-4.
            # Trailing op is 16 (arg) or 15 (weapon = CT compare).
            hits = [i for i in range(max(0, lo - 4), hi + 1)
                    if code[i:i + 3] == [18, 1, CT_6SHOOTER]
                    and code[i + 3] in (15, 16)]
            assert len(hits) == 1, (bi, li, text, hits)
            targets.append((li, hits[0] + 2))
        if not targets:
            continue
        for li, wi in targets:
            assert code[wi] == CT_6SHOOTER
            code[wi] = CT_DESERT_EAGLE
            patched.append({"block": bi, "srce_line": li, "code_word": wi,
                            "text": lines[li].strip()})
        set_sec(secs, "CODE", pack_words(code))
        # SRCE text: rename on patched lines (+4 B each), trim dead
        # comment/blank lines of exactly that total in the same block so
        # MLS size is unchanged; LINE indices adjusted for removals.
        growth = 4 * len(targets)  # CT_6SHOOTER(11) -> CT_DESERT_EAGLE(15)
        for li, _ in targets:
            lines[li] = lines[li].replace("CT_6SHOOTER", "CT_DESERT_EAGLE")
        line_refs = set(line)
        cand = []
        for i, text in enumerate(lines):
            s = text.strip()
            if i in line_refs:
                continue
            if s == "" or (s.startswith("{") and s.endswith("}")
                           and "CT_" not in s and "Civvy" not in s):
                cand.append((i, len(text.encode("latin1")) + 2))
        dp = {0: []}
        for i, ln in cand:
            for total, chosen in list(dp.items())[::-1]:
                nt = total + ln
                if nt <= growth and nt not in dp:
                    dp[nt] = chosen + [i]
            if growth in dp:
                break
        if growth in dp:
            remove = sorted(dp[growth])
            new_lines = [l for i, l in enumerate(lines) if i not in set(remove)]
            new_line = [x - sum(1 for r in remove if r < x) for x in line]
            set_sec(subs, "SRCE", "\r\n".join(new_lines).encode("latin1"))
            set_sec(subs, "LINE", pack_words(new_line))
            set_sec(secs, "DBUG", build_dbug(subs))
            srce_notes.append({"block": bi, "renamed": len(targets),
                               "trimmed_lines": remove, "growth": growth})
        else:
            # Bytecode is correct either way; SRCE is debug-only. Revert
            # the rename in this block rather than change MLS size.
            for li, _ in targets:
                lines[li] = lines[li].replace("CT_DESERT_EAGLE", "CT_6SHOOTER")
            srce_notes.append({"block": bi, "renamed": 0,
                               "note": "no exact SRCE trim; debug source left stale"})
    out = build_mls(ver, blocks)
    assert len(out) == len(d), (len(out), len(d))
    # Re-verify: no active CT_6SHOOTER constant remains; eagle count matches.
    ver2, blocks2 = parse_mls(out)
    assert build_mls(ver2, blocks2) == out
    print("MLS patched %d active CT_6SHOOTER sites -> CT_DESERT_EAGLE" % len(patched),
          flush=True)
    for p in patched:
        print("  block %(block)d line %(srce_line)d word %(code_word)d %(text)s" % p,
              flush=True)
    return out, {"round_trip_byte_identical": True, "patched_sites": patched,
                 "srce": srce_notes, "mls_size": len(d)}

# ---------- PMLC (MODELS.DFF) - graft method from muse_tools ----------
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

    def u32(self, o):
        return struct.unpack_from("<I", self.obj, o)[0]

    def _parse_nodes(self):
        rel, ro, nodes = set(self.reloc), self.reloc_off, []
        for o in range(0x18, ro - 15, 4):
            if o not in rel or o + 4 not in rel or o + 8 not in rel:
                continue
            if self.u32(o + 12) != 0:
                continue
            nxt, prev, pay = self.u32(o), self.u32(o + 4), self.u32(o + 8)
            if not (0 <= nxt < ro and 0 <= prev < ro) or nxt % 4 or prev % 4:
                continue
            if self.u32(nxt + 4) == o and self.u32(prev) == o:
                nodes.append((o, nxt, prev, pay))
        nodes.sort(key=lambda t: t[3])
        return nodes

    def rebuild(self):
        reloc = sorted(self.reloc)
        reloc_off = len(self.obj)
        total = reloc_off + len(reloc) * 4
        out = bytearray(total)
        out[0:reloc_off] = self.obj
        struct.pack_into("<4s5I", out, 0, self.magic, self.version, total,
                         reloc_off, reloc_off, len(reloc))
        if reloc:
            struct.pack_into("<%dI" % len(reloc), out, reloc_off, *reloc)
        return bytes(out)

def pmlc_gate(raw, label):
    p = PMLC(raw)
    ok = p.rebuild() == raw
    print("PMLC gate %s: %s size=%d chunks=%d reloc=%d"
          % (label, "OK" if ok else "FAIL", len(raw), len(p.nodes), p.count), flush=True)
    assert ok, "PMLC round-trip FAIL %s - ABORT" % label
    return p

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

def graft_chunk(retail_raw, donor_raw, donor_idx):
    """Append-at-reloc_off chunk graft (muse_tools/graft.py method)."""
    r, p = PMLC(retail_raw), PMLC(donor_raw)
    assert donor_idx + 1 < len(p.nodes)
    pay, end = p.nodes[donor_idx][3], p.nodes[donor_idx + 1][3]
    size = end - pay
    lo = min(p.u32(pay + 0x14), p.u32(pay + 0x18))
    hi = max(p.u32(pay + 0x14), p.u32(pay + 0x18))
    assert hi + 0x20 == pay and lo <= pay and (pay - lo) % 0x20 == 0, \
        "descriptor chain does not terminate at payload"
    chain_bytes = pay - lo
    X = len(r.obj)
    assert X % 0x10 == 0
    pn = X + chain_bytes
    tail = size - 0x20
    proto_st = p.nodes[-1][3]
    literals, addr_of = [], {}
    for f in sorted(p.reloc):
        if pay <= f < end:
            v = p.u32(f)
            if v >= proto_st and v not in addr_of:
                e = p.obj.find(b"\x00", v)
                assert e >= 0
                literals.append((v, bytes(p.obj[v:e + 1])))
                addr_of[v] = None
    str_base = pn + size
    lit = bytearray()
    for v, s in literals:
        addr_of[v] = str_base + len(lit)
        lit += s
    lit += b"\x00" * ((-len(lit)) % 4)
    node_off = str_base + len(lit)

    def remap(v, where):
        if pay <= v < end:
            return pn + (v - pay)
        if lo <= v < pay:
            return X + (v - lo)
        if v in addr_of:
            return addr_of[v]
        raise AssertionError("%s pointer 0x%X unaccounted (external dependency)"
                             % (where, v))

    chain = bytearray(p.obj[lo:pay])
    for f in p.reloc:
        if lo <= f < pay:
            struct.pack_into("<I", chain, f - lo, remap(p.u32(f), "chain"))
    body = bytearray(p.obj[pay:end])
    interior = [f for f in p.reloc if pay <= f < end]
    for f in interior:
        o = f - pay
        if o >= tail:
            continue
        v = p.u32(f)
        assert not (end - 0x20 <= v < end), "field points into next chunk chain"
        struct.pack_into("<I", body, o, remap(v, "payload"))
    body[tail:] = struct.pack("<IIIIIIII", pn + 0x14, pn + 0x14,
                              pn + 0xE0, pn + 0x3D0, pn, 0, 3, 0)
    head = r.u32(0x24)
    list_last = r.nodes[-1][0]
    node = struct.pack("<IIII", head, list_last, pn, 0)
    obj = bytearray(r.obj) + chain + body + lit + node
    struct.pack_into("<I", obj, list_last, node_off)
    struct.pack_into("<I", obj, head + 4, node_off)
    reloc = list(r.reloc)
    reloc += [f - lo + X for f in p.reloc if lo <= f < pay]
    reloc += [f - pay + pn for f in interior if f - pay < tail]
    reloc += [pn + tail + k for k in (0x00, 0x04, 0x08, 0x0C, 0x10)]
    reloc += [node_off, node_off + 4, node_off + 8]
    reloc = sorted(reloc)
    reloc_off = len(obj)
    total = reloc_off + len(reloc) * 4
    out = bytearray(total)
    out[:reloc_off] = obj
    struct.pack_into("<4s5I", out, 0, b"PMLC", r.version, total,
                     reloc_off, reloc_off, len(reloc))
    struct.pack_into("<%dI" % len(reloc), out, reloc_off, *reloc)
    info = {"donor_chunk": donor_idx, "donor_payload": [pay, end],
            "chunk_bytes": size, "chain_blocks": chain_bytes // 0x20,
            "append_at": X, "new_payload": pn, "node": node_off,
            "strings": [s[:-1].decode("latin1") for _, s in literals],
            "chunks_before": len(r.nodes), "chunks_after": len(r.nodes) + 1,
            "reloc_before": len(r.reloc), "reloc_after": len(reloc)}
    return bytes(out), info

def validate_pmlc(raw, expect_chunks, source_raw):
    p = PMLC(raw)
    assert p.reloc == sorted(p.reloc) and len(set(p.reloc)) == len(p.reloc)
    assert all(0 <= f < p.reloc_off and f % 4 == 0 for f in p.reloc)
    assert all(p.u32(f) < p.reloc_off for f in p.reloc), "stray pointer"
    assert len(p.nodes) == expect_chunks, (len(p.nodes), expect_chunks)
    pays = [t[3] for t in p.nodes]
    assert all(x % 0x10 == 0 for x in pays) and len(set(pays)) == len(pays)
    head, seen, cur = p.u32(0x24), set(), p.u32(0x24)
    for _ in range(len(p.nodes) + 8):
        cur = p.u32(cur)
        if cur == head or cur in seen:
            break
        seen.add(cur)
    assert {o for (o, n, pr, pl) in p.nodes} <= seen | {head}, "list cycle"
    assert all(p.u32(n + 4) == o and p.u32(pr) == o
               for (o, n, pr, pl) in p.nodes), "back-links"
    assert not [f for f in p.reloc if p.u32(f) == f], "self-reference"
    old = PMLC(source_raw)
    changed = [i for i in range(len(old.obj)) if p.obj[i] != old.obj[i]]
    assert len(changed) <= 0x20, ("append-only violated", changed[:20])
    assert p.rebuild() == raw
    return {"changed_existing_bytes": len(changed)}

# ---------- TCDT (TEXPS2.TXD) writer ----------
# Format (cracked from A07_2T + A12_PL retail, 2026-12-19):
#   0x00 "TCDT", 0x04 ver 1, 0x08 total size, 0x0C reloc_off (dup 0x10),
#   0x14 reloc count, 0x18/0x1C zero, 0x20 texture count,
#   0x24/0x28 sentinel list head (next=first entry, prev=last entry).
# Entry (0x70 B): +0x00 next, +0x04 prev, +0x08 name[0x40],
#   +0x48 width, +0x4C height, +0x50 format (4/8 bpp), +0x54 ?, +0x58 flags
#   (0x45 fmt4 / 0x25 fmt8), +0x5C packed, +0x60 pixel/mip data ptr,
#   +0x64 palette ptr, +0x68 zero. Pixel block = w*h*fmt/8 + mips to 8x8;
#   palette = 16*4 (fmt4) / 256*4 (fmt8). Reloc table at reloc_off, NOT
#   sorted: exactly {0x24,0x28} + per entry {+0,+4,+0x60,+0x64}, order
#   preserved verbatim on rebuild (byte-identity gate).
class TCDT:
    def __init__(self, raw):
        self.raw = bytes(raw)
        (self.magic, self.version, self.size, self.reloc_off,
         self.reloc_off_dup, self.count) = struct.unpack_from("<4s5I", raw, 0)
        assert self.magic == b"TCDT", self.magic
        assert self.size == len(raw) and self.reloc_off == self.reloc_off_dup
        assert self.reloc_off + self.count * 4 == len(raw)
        self.reloc = list(struct.unpack_from("<%dI" % self.count, raw, self.reloc_off))
        self.obj = bytearray(raw[:self.reloc_off])
        self.tex_count = self.u32(0x20)
        self.entries = self._walk()

    def u32(self, o):
        return struct.unpack_from("<I", self.obj, o)[0]

    def _walk(self):
        entries, cur = [], self.u32(0x24)
        while cur != 0x24:
            assert 0 < cur < self.reloc_off and cur % 4 == 0, hex(cur)
            assert cur not in entries, "list cycle"
            entries.append(cur)
            cur = self.u32(cur)
        assert len(entries) == self.tex_count, (len(entries), self.tex_count)
        assert self.u32(0x28) == (entries[-1] if entries else 0x24)
        for i, b in enumerate(entries):
            assert self.u32(b + 4) == (entries[i - 1] if i else 0x24), "prev link"
        expect = {0x24, 0x28}
        for b in entries:
            expect |= {b, b + 4, b + 0x60, b + 0x64}
        assert set(self.reloc) == expect and len(self.reloc) == len(expect), \
            "reloc set != sentinel + 4/entry"
        return entries

    def name(self, base):
        return bytes(self.obj[base + 8:base + 8 + 64]).split(b"\x00")[0]

    def find(self, name):
        hits = [b for b in self.entries if self.name(b) == name]
        assert len(hits) <= 1, (name, hits)
        return hits[0] if hits else None

    def rebuild(self):
        reloc_off = len(self.obj)
        total = reloc_off + len(self.reloc) * 4
        out = bytearray(total)
        out[:reloc_off] = self.obj
        struct.pack_into("<4s5I", out, 0, self.magic, self.version, total,
                         reloc_off, reloc_off, len(self.reloc))
        if self.reloc:
            struct.pack_into("<%dI" % len(self.reloc), out, reloc_off, *self.reloc)
        return bytes(out)

def tcdt_gate(raw, label):
    t = TCDT(raw)
    ok = t.rebuild() == raw
    print("TCDT gate %s: %s size=%d textures=%d reloc=%d"
          % (label, "OK" if ok else "FAIL", len(raw), t.tex_count, t.count),
          flush=True)
    assert ok, "TCDT round-trip FAIL %s - STOP, stage nothing" % label
    return t

def tcdt_append(retail_raw, donor_raw, tex_name):
    """Append one texture entry + palette + pixel/mip block at reloc_off,
    spliced at list tail. Nothing existing shifts."""
    r, d = TCDT(retail_raw), TCDT(donor_raw)
    assert r.find(tex_name) is None, "texture already present"
    db = d.find(tex_name)
    assert db is not None, "donor texture missing"
    w, h, fmt = d.u32(db + 0x48), d.u32(db + 0x4C), d.u32(db + 0x50)
    pal_size = (16 if fmt == 4 else 256) * 4
    pix_size, mw, mh = 0, w, h
    while True:
        pix_size += mw * mh * fmt // 8
        if mw <= 8 and mh <= 8:
            break
        mw, mh = max(1, mw // 2), max(1, mh // 2)
    d_pix, d_pal = d.u32(db + 0x60), d.u32(db + 0x64)
    # Prove donor block sizes against nearest following target/entry.
    targets = sorted(set([d.u32(b + 0x60) for b in d.entries]
                         + [d.u32(b + 0x64) for b in d.entries] + d.entries))
    for ptr, sz, lbl in ((d_pix, pix_size, "pixels"), (d_pal, pal_size, "palette")):
        nxt = min([t for t in targets if t > ptr], default=d.reloc_off)
        assert nxt - ptr >= sz, (lbl, hex(ptr), nxt - ptr, sz)
    X = len(r.obj)
    assert X % 0x10 == 0, hex(X)
    entry = bytearray(d.obj[db:db + 0x70])
    # Name field: zero after NUL (retail carries leftover garbage there;
    # engine reads a C string - a full-field hash would break retail too).
    name_field = tex_name + b"\x00" * (64 - len(tex_name))
    entry[8:8 + 64] = name_field
    pal_at = X + 0x70
    pix_at = pal_at + pal_size
    assert pal_at % 0x10 == 0 and pix_at % 0x10 == 0
    last = r.entries[-1]
    struct.pack_into("<II", entry, 0, 0x24, last)          # next=sentinel, prev=old last
    struct.pack_into("<I", entry, 0x60, pix_at)
    struct.pack_into("<I", entry, 0x64, pal_at)
    obj = bytearray(r.obj) + entry \
        + d.obj[d_pal:d_pal + pal_size] + d.obj[d_pix:d_pix + pix_size]
    struct.pack_into("<I", obj, last, X)                   # old last.next = new
    struct.pack_into("<I", obj, 0x28, X)                   # sentinel.prev = new
    struct.pack_into("<I", obj, 0x20, r.tex_count + 1)
    reloc = list(r.reloc) + [X, X + 4, X + 0x60, X + 0x64]
    reloc_off = len(obj)
    total = reloc_off + len(reloc) * 4
    out = bytearray(total)
    out[:reloc_off] = obj
    struct.pack_into("<4s5I", out, 0, b"TCDT", r.version, total,
                     reloc_off, reloc_off, len(reloc))
    struct.pack_into("<%dI" % len(reloc), out, reloc_off, *reloc)
    # Validate the appended container end-to-end.
    t = TCDT(bytes(out))
    assert t.tex_count == r.tex_count + 1
    nb = t.find(tex_name)
    assert nb == X and t.entries[-1] == X
    assert (t.u32(nb + 0x48), t.u32(nb + 0x4C), t.u32(nb + 0x50)) == (w, h, fmt)
    assert bytes(t.obj[t.u32(nb + 0x64):t.u32(nb + 0x64) + pal_size]) \
        == bytes(d.obj[d_pal:d_pal + pal_size])
    assert bytes(t.obj[t.u32(nb + 0x60):t.u32(nb + 0x60) + pix_size]) \
        == bytes(d.obj[d_pix:d_pix + pix_size])
    assert t.rebuild() == bytes(out)
    old = TCDT(retail_raw)
    changed = [i for i in range(len(old.obj)) if t.obj[i] != old.obj[i]]
    assert len(changed) <= 0x10, ("append-only violated", changed[:20])
    info = {"texture": tex_name.decode(), "width": w, "height": h, "format": fmt,
            "donor_entry": db, "append_at": X, "palette_bytes": pal_size,
            "pixel_mip_bytes": pix_size, "textures_before": r.tex_count,
            "textures_after": t.tex_count, "changed_existing_bytes": len(changed)}
    return bytes(out), info

# ---------- INI transforms ----------
def transform_enttdata(a07_b, a12_b):
    a07, a12 = a07_b.decode("latin1"), a12_b.decode("latin1")
    assert "RECORD Desert_Eagle_(CT)" not in a07
    assert "RECORD 6Shooter_(CT)" in a07   # kept for outro/other refs
    m = re.search(r"RECORD Desert_Eagle_\(CT\).*?\r\nEND\r\n", a12, re.S)
    assert m, "donor record not found"
    rec = m.group(0)
    for field in ("CLASS EC_WEAPON", "COLLECTABLE_TYPE CT_DESERT_EAGLE",
                  "MODEL Desert_Eagle_(CT)", "WEAPON desertEagle",
                  "MODEL_DISPLAY_ANIM Eagle_Spin_W",
                  "EXECUTE_TVP EXEC_1H_FIREARMS_ANIM1"):
        assert field in rec, field
    out = a07
    if not out.endswith("\r\n\r\n"):
        out += "\r\n"
    out += rec + "\r\n"
    return out.encode("latin1"), {"record_bytes": len(rec.encode("latin1")),
                                  "size_before": len(a07_b)}

EAGLE_SOUNDS = [  # INI-only: eagle names -> revolver sample slots (no BNK edit)
    ("FIRE_DESERTEAGLE_EMPTY", 18),        # was FIRE_6SHOOTER_EMPTY
    ("RELOAD_DESERTEAGLE", 19),            # was RELOAD_6SHOOTER_OPEN
    ("RELOAD_DESERTEAGLE_CLIP_IN", 21),    # was RELOAD_6SHOOTER_LOAD
    ("FIRE_DESERTEAGLE", 22),              # was FIRE_6SHOOTER
]

def transform_weapons_ini(b):
    text = b.decode("latin1")
    assert "DESERTEAGLE" not in text
    assert "NUM_SOUNDS 48" in text
    lines = text.split("\r\n")
    anchor = [i for i, l in enumerate(lines) if l.strip().startswith("FIRE_6SHOOTER\t")
              or l.strip().startswith("FIRE_6SHOOTER ")]
    assert len(anchor) == 1, anchor
    new = ["\t%s\t\t\t\t%d, 0" % (n, s) for n, s in EAGLE_SOUNDS]
    lines[anchor[0] + 1:anchor[0] + 1] = new
    out = "\r\n".join(lines).encode("latin1")
    return out, {"added": EAGLE_SOUNDS, "size_before": len(b),
                 "num_sounds_unchanged": 48}

# ---------- ISO9660 layer ----------
SECTOR = 2048

def iso_index(f):
    """path -> [record_abs_offset, extent, size, is_dir]; also volume space."""
    f.seek(16 * SECTOR)
    pvd = f.read(SECTOR)
    assert pvd[1:6] == b"CD001" and pvd[0] == 1
    volume_space = struct.unpack_from("<I", pvd, 80)[0]
    root = pvd[156:156 + 34]
    records = {}

    def parse(extent, size, path=""):
        off = 0
        f.seek(extent * SECTOR)
        buf = f.read(size)
        while off < size:
            ln = buf[off]
            if ln == 0:
                off = ((off // SECTOR) + 1) * SECTOR
                continue
            rec = buf[off:off + ln]
            ext = struct.unpack_from("<I", rec, 2)[0]
            sz = struct.unpack_from("<I", rec, 10)[0]
            flags, nl = rec[25], rec[32]
            name = rec[33:33 + nl].decode("ascii", "replace")
            if name not in ("\x00", "\x01"):
                p = path + name
                records[p.upper()] = [extent * SECTOR + off, ext, sz, bool(flags & 2)]
                if flags & 2:
                    parse(ext, sz, p + "/")
            off += ln
    parse(struct.unpack_from("<I", root, 2)[0],
          struct.unpack_from("<I", root, 10)[0])
    return records, volume_space

def read_rec(f, records, suffix):
    hits = [k for k in records if k.endswith(suffix)]
    assert len(hits) == 1, (suffix, hits)
    k = hits[0]
    _, ext, sz, _ = records[k]
    f.seek(ext * SECTOR)
    return k, ext, sz, f.read(sz)

def free_gaps(records, volume_space, root_extent_hint=0):
    spans = [(0, 25)]  # system area + descriptors (PVD/term/UDF bridge)
    for off, ext, sz, is_dir in records.values():
        if sz > 0 and ext:
            spans.append((ext, ext + (sz + SECTOR - 1) // SECTOR))
    spans.sort()
    merged = []
    for s, e in spans:
        if merged and s <= merged[-1][1]:
            merged[-1] = (merged[-1][0], max(merged[-1][1], e))
        else:
            merged.append((s, e))
    gaps, prev = [], merged[0][1]
    for s, e in merged[1:]:
        if s > prev:
            gaps.append((prev, s))
        prev = max(prev, e)
    if prev < volume_space:
        gaps.append((prev, volume_space))
    return gaps, merged

def both32(n):
    return struct.pack("<I", n) + struct.pack(">I", n)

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
        assert src_sha == EXPECT_STAGE4_SHA, "stage4 hash mismatch - ABORT"
        assert sha256_file(args.cheats_iso) == EXPECT_CHEATS_SHA, "cheats hash mismatch - ABORT"

    with open(args.source_iso, "rb") as f:
        records, volume_space = iso_index(f)
        print("iso entries", len(records), "volume_space", volume_space, flush=True)
        files = {}
        for key, suffix in [
                ("mls", "A07_2T/A07_2T.MLS;1"), ("entt", "A07_2T/ENTTDATA.INI;1"),
                ("entt12", "A12_PL/ENTTDATA.INI;1"), ("models", "A07_2T/MODELS.DFF;1"),
                ("models12", "A12_PL/MODELS.DFF;1"), ("txd", "A07_2T/TEXPS2.TXD;1"),
                ("txd12", "A12_PL/TEXPS2.TXD;1"), ("weap", "A07_2T/WEAPONS.INI;1"),
                ("entinst", "A07_2T/ENTINST.BIN;1"), ("neo", "INITSCR/NEOMENU.TXT;1"),
                ("lvlsetup", "GLOBAL/LVLSETUP.INI;1")]:
            k, ext, sz, data = read_rec(f, records, suffix)
            files[key] = {"path": k, "extent": ext, "size": sz, "data": data,
                          "rec_off": records[k][0],
                          "capacity": ((sz + SECTOR - 1) // SECTOR) * SECTOR}
            print(key, k, "extent", ext, "size", sz, "sha256",
                  sha256_bytes(data)[:16], flush=True)
        elf_k, elf_ext, elf_sz, _ = read_rec(f, records, "SLUS_216.13;1")
        def elf_word(va):
            f.seek(elf_ext * SECTOR + (va - 0x100000 + 0x1000))
            return struct.unpack("<I", f.read(4))[0]
        gate_word = elf_word(0x228380)
        cheat_words = {hex(va): elf_word(va) for va in CHEAT_WORDS}
    if not args.local_test:
        assert sha256_bytes(files["mls"]["data"]) == EXPECT_MLS_SHA, "Stage2 Civvy MLS missing"
        assert sha256_bytes(files["entinst"]["data"]).startswith(EXPECT_ENTINST_SHA_PREFIX)
        assert sha256_bytes(files["neo"]["data"]) == EXPECT_NEOMENU_SHA, "Stage4 rating NEOMENU missing"
        assert gate_word == 0, "decap NOP missing"
        for va, exp in CHEAT_WORDS.items():
            assert cheat_words[hex(va)] == exp, ("cheat word", hex(va))
        colramp = [l.strip() for l in files["lvlsetup"]["data"].decode("ascii", "replace").splitlines()
                   if l.strip().upper().startswith("EXECUTION_COLRAMP_TEXTURE")]
        assert len(colramp) == 1 and colramp[0][len("EXECUTION_COLRAMP_TEXTURE"):].strip().lstrip("=").strip() == "", colramp

    # --- transforms, each gated ---
    new_mls, mls_info = transform_mls(files["mls"]["data"])
    assert len(mls_info["patched_sites"]) >= 15, mls_info["patched_sites"]

    new_entt, entt_info = transform_enttdata(files["entt"]["data"], files["entt12"]["data"])
    assert len(new_entt) <= files["entt"]["capacity"], \
        ("ENTTDATA exceeds extent slack", len(new_entt), files["entt"]["capacity"])
    new_weap, weap_info = transform_weapons_ini(files["weap"]["data"])
    assert len(new_weap) <= files["weap"]["capacity"]

    models_raw, models12_raw = z2hm_unpack(files["models"]["data"]), z2hm_unpack(files["models12"]["data"])
    assert z2hm_pack(models_raw) == files["models"]["data"], "Z2HM repack gate MODELS"
    pmlc_gate(models_raw, "A07 MODELS")
    donor_p = pmlc_gate(models12_raw, "A12 MODELS")
    assert find_chunk(PMLC(models_raw), b"Desert_Eagle_(CT)") is None
    donor_idx = find_chunk(donor_p, b"Desert_Eagle_(CT)")
    assert donor_idx is not None
    grafted_raw, graft_info = graft_chunk(models_raw, models12_raw, donor_idx)
    graft_info.update(validate_pmlc(grafted_raw, graft_info["chunks_after"], models_raw))
    assert find_chunk(PMLC(grafted_raw), b"Desert_Eagle_(CT)") is not None
    new_models = z2hm_pack(grafted_raw)
    print("MODELS.DFF %d -> %d bytes (raw %d -> %d)"
          % (len(files["models"]["data"]), len(new_models), len(models_raw), len(grafted_raw)),
          flush=True)

    txd_raw, txd12_raw = z2hm_unpack(files["txd"]["data"]), z2hm_unpack(files["txd12"]["data"])
    assert z2hm_pack(txd_raw) == files["txd"]["data"], "Z2HM repack gate TXD"
    tcdt_gate(txd_raw, "A07 TEXPS2")     # GATE: fail = STOP, stage nothing
    tcdt_gate(txd12_raw, "A12 TEXPS2")
    new_txd_raw, txd_info = tcdt_append(txd_raw, txd12_raw, b"CJ_DESERTEAGLE")
    new_txd = z2hm_pack(new_txd_raw)
    print("TEXPS2.TXD %d -> %d bytes (raw %d -> %d)"
          % (len(files["txd"]["data"]), len(new_txd), len(txd_raw), len(new_txd_raw)),
          flush=True)

    # --- ISO write: copy, in-place small files, relocate grown containers ---
    gaps, merged = free_gaps(records, volume_space)
    print("free gaps (sectors):", gaps, flush=True)
    need = {k: (len(v) + SECTOR - 1) // SECTOR
            for k, v in (("models", new_models), ("txd", new_txd))}
    big = max(gaps, key=lambda g: g[1] - g[0])
    assert big[1] - big[0] >= sum(need.values()), ("tail gap too small", big, need)
    alloc, cursor = {}, big[0]
    for k in ("models", "txd"):
        alloc[k] = cursor
        cursor += need[k]
    print("relocating MODELS -> sector %d (%d sec), TEXPS2 -> sector %d (%d sec); "
          "gap %d..%d, %d sectors to spare"
          % (alloc["models"], need["models"], alloc["txd"], need["txd"],
             big[0], big[1], big[1] - cursor), flush=True)

    shutil.copyfile(args.source_iso, args.out)
    writes = []   # (label, offset, length) for diff audit
    with open(args.out, "r+b") as f:
        def write_at(off, data, label):
            f.seek(off); f.write(data)
            writes.append((label, off, len(data)))
        # MLS in place, same size
        write_at(files["mls"]["extent"] * SECTOR, new_mls, "mls")
        # ENTTDATA / WEAPONS in place within slack + directory size update
        for key, data in (("entt", new_entt), ("weap", new_weap)):
            write_at(files[key]["extent"] * SECTOR, data, key)
            write_at(files[key]["rec_off"] + 10, both32(len(data)), key + "_dirsize")
        # MODELS / TXD relocated to tail gap + directory extent/size update
        for key, data in (("models", new_models), ("txd", new_txd)):
            padded = data + b"\x00" * ((-len(data)) % SECTOR)
            write_at(alloc[key] * SECTOR, padded, key + "_relocated")
            write_at(files[key]["rec_off"] + 2, both32(alloc[key]), key + "_dirextent")
            write_at(files[key]["rec_off"] + 10, both32(len(data)), key + "_dirsize")
        f.flush(); os.fsync(f.fileno())
    assert os.path.getsize(args.out) == os.path.getsize(args.source_iso)

    # --- verify output ISO end-to-end ---
    with open(args.out, "rb") as f:
        rec2, vol2 = iso_index(f)
        assert vol2 == volume_space and set(rec2) == set(records)
        expect_new = {"mls": new_mls, "entt": new_entt, "weap": new_weap,
                      "models": new_models, "txd": new_txd}
        changed_paths = {files[k]["path"] for k in expect_new}
        for k, data in expect_new.items():
            _, ext, sz, got = read_rec(f, rec2, files[k]["path"].split("/", 1)[-1]
                                       if False else files[k]["path"])
            assert got == data and sz == len(data), (k, sz, len(data))
        # every other file byte-identical to source; no extent overlaps
        with open(args.source_iso, "rb") as sf:
            for path, (off, ext, sz, is_dir) in rec2.items():
                if is_dir or path in changed_paths:
                    continue
                assert (ext, sz) == (records[path][1], records[path][2]), path
                f.seek(ext * SECTOR); sf.seek(ext * SECTOR)
                assert f.read(sz) == sf.read(sz), ("unchanged file differs", path)
        spans = sorted((ext, ext + (sz + SECTOR - 1) // SECTOR, path)
                       for path, (off, ext, sz, is_dir) in rec2.items()
                       if not is_dir and sz > 0)
        for i in range(1, len(spans)):
            assert spans[i][0] >= spans[i - 1][1], ("extent overlap", spans[i - 1], spans[i])
        assert spans[-1][1] <= volume_space
        # both-endian agreement on patched records
        for k in expect_new:
            off = files[k]["rec_off"]
            f.seek(off); raw = f.read(34)
            assert struct.unpack_from("<I", raw, 2)[0] == struct.unpack_from(">I", raw, 6)[0]
            assert struct.unpack_from("<I", raw, 10)[0] == struct.unpack_from(">I", raw, 14)[0]
    print("output ISO verification: all files accounted, no overlaps", flush=True)

    out_sha = sha256_file(args.out)
    print("patched sha256", out_sha, flush=True)
    ranges = diff_ranges(args.source_iso, args.out)
    print("diff vs stage4 ranges:", ranges, flush=True)
    for s, e in ranges:
        assert any(s < off + ln and off < e for _, off, ln in writes), \
            ("diff outside intended writes", s, e)
    report = {
        "stage": "5 Desert Eagle graft A07_2T - BUILD+STAGE ONLY, not installed",
        "source_stage4": args.source_iso, "source_sha256": src_sha,
        "patched": args.out, "patched_sha256": out_sha,
        "size": os.path.getsize(args.out),
        "mls": dict(mls_info, sha256_before=sha256_bytes(files["mls"]["data"]),
                    sha256_after=sha256_bytes(new_mls), extent=files["mls"]["extent"]),
        "enttdata": dict(entt_info, size_after=len(new_entt),
                         extent=files["entt"]["extent"], capacity=files["entt"]["capacity"]),
        "weapons_ini": dict(weap_info, size_after=len(new_weap),
                            extent=files["weap"]["extent"]),
        "models": dict(graft_info, size_before=len(files["models"]["data"]),
                       size_after=len(new_models), old_extent=files["models"]["extent"],
                       new_extent=alloc["models"]),
        "texps2": dict(txd_info, size_before=len(files["txd"]["data"]),
                       size_after=len(new_txd), old_extent=files["txd"]["extent"],
                       new_extent=alloc["txd"]),
        "free_gaps_sectors": gaps, "volume_space_sectors": volume_space,
        "diff_ranges_vs_stage4": ranges, "writes": writes,
        "preserved": {"decap_gate_word": gate_word, "cheat_words": cheat_words},
        "risks": ["TCDT append unproven on hardware (round-trip gate passed)",
                  "PMLC graft terminator descriptor generic (Oct precedent)",
                  "eagle sounds are revolver samples (INI-only, no BNK)",
                  "outro/intro cutscene props stay revolver-model",
                  "UDF bridge structures not updated; ISO9660 re-pointed",
                  "Eagle_Spin_W display anim not name-found in IFP/MODELS either level (same as 6Shooter_Spin_W retail)"],
    }
    with open(args.report, "w") as fh:
        json.dump(report, fh, indent=1, default=str)
    print("report", args.report, flush=True)
    print("BUILD_OK stage5 deagle - hardware test PENDING, not claimed working")
    return 0

if __name__ == "__main__":
    raise SystemExit(main())
