#!/usr/bin/env python3
"""Stage40 Saber quality pass build (2026-12-20). Base Stage39.
Neptune staged only, NO PS3 install. Real finger hands rigid to hand
slots 29/39-equivalents, head symmetrize/taper/smooth + Lane A fuller
hair/fringe (5 angled wedges, crown/bun volume, fuller locks/ahoge;
A14 no-fringe/no-ahoge cap exception), smaller symmetric green
eyes/thin straight brows/no blush, priority mips, corrected stripify.
Leo untouched. Credit JustNerro CC-BY."""
import hashlib, json, os, shutil, struct, sys
sys.path.insert(0, r"C:\Users\Public\saber-stage40-20261220")
sys.path.insert(0, r"C:\Users\Public\saber-facehands-20261220")
sys.path.insert(0, r"C:\Users\Public\saber-audit-20261220\stage31")
import stage40_core as c

W = r"C:\Users\Public\manhunt2-restore-20261219"
SRC = os.path.join(W, "Manhunt2_stage39_proportions.iso")
OUT = os.path.join(W, "Manhunt2_stage40_saberquality.iso")
SRC_SHA = "73687c0dc294f8e7327c8abffbe4017d730848cde27f1d187fcc70e1b9efaaa8"
OUTDIR = r"C:\Users\Public\saber-stage40-20261220"
FILES = os.path.join(OUTDIR, "files"); os.makedirs(FILES, exist_ok=True)
SECTOR = 2048
DFFS = ["GLOBAL/DASY.DFF;1", "GLOBAL/DSFE.DFF;1", "GLOBAL/BROKEN.DFF;1",
        "GLOBAL/DBKN.DFF;1", "LEVELS/A02_TH/MODELS.DFF;1", "LEVELS/A04_SM/MODELS.DFF;1",
        "LEVELS/A06_CI/MODELS.DFF;1", "LEVELS/A07_2T/MODELS.DFF;1",
        "LEVELS/A14_SU/MODELS.DFF;1", "LEVELS/A15_CE/MODELS.DFF;1",
        "LEVELS/A18_MA/MODELS.DFF;1"]
TXDS = ["GLOBAL/DASY.TXD;1", "GLOBAL/DSFE.TXD;1", "GLOBAL/BROKEN.TXD;1",
        "GLOBAL/DBKN.TXD;1", "LEVELS/A02_TH/TEXPS2.TXD;1", "LEVELS/A04_SM/TEXPS2.TXD;1",
        "LEVELS/A06_CI/TEXPS2.TXD;1", "LEVELS/A07_2T/TEXPS2.TXD;1",
        "LEVELS/A14_SU/TEXPS2.TXD;1", "LEVELS/A15_CE/TEXPS2.TXD;1",
        "LEVELS/A18_MA/TEXPS2.TXD;1"]
ATTEMPTS = [{},
            {"palm_seg": 6, "finger_seg": 5},
            {"palm_seg": 6, "finger_seg": 4, "hand_detail": 0.5,
             "fringe": False, "lock_seg": 5, "seam_relax": True,
             "hair_extra": False},
            {"palm_seg": 6, "finger_seg": 4, "hand_detail": 0.5,
             "fringe": False, "locks": False, "seam_relax": True,
             "hair_extra": False}]

assert c.sha(SRC) == SRC_SHA, "stage39 hash mismatch"
# hair/fringe iteration: rebuild same filename; back up prev Stage40
PREV_SHA = "f7861b28d2eab5a5f7ddc9f6d518c8a4418466d761841e9bdae6f27537cf8097"
if os.path.exists(OUT):
    assert c.sha(OUT) == PREV_SHA, "existing stage40 not prev build"
    bak = os.path.join(OUTDIR, "Manhunt2_stage40_prev_f7861b28.iso")
    if os.path.exists(bak):
        assert c.sha(bak) == PREV_SHA, "prev backup hash mismatch"
        os.remove(OUT)
    else:
        os.rename(OUT, bak)
    print("prev stage40 backed up", bak, flush=True)
with open(SRC, "rb") as f:
    rec = c.iso_index(f)
    exts = sorted({r[1] for r in rec.values()})
    def read(path):
        r = rec[path]; f.seek(r[1]*SECTOR); return f.read(r[2])
    def cap_of(path):
        r = rec[path]; nxt = min([x for x in exts if x > r[1]], default=None)
        return (nxt - r[1]) * SECTOR if nxt else os.path.getsize(SRC) - r[1]*SECTOR
    orig = {p: read(p) for p in DFFS + TXDS}

edited, report = {}, {}
for p in DFFS:
    cap = cap_of(p); chosen = None
    for ai, params in enumerate(ATTEMPTS):
        out, stats = c.edit_dff(orig[p], p, params)
        print(p, "attempt", ai, len(orig[p]), "->", len(out), "cap", cap, flush=True)
        if len(out) <= cap:
            chosen = (out, stats, ai, params); break
    assert chosen, (p, "no attempt fits cap", cap)
    edited[p], stats, ai, params = chosen
    stats["attempt"] = ai; stats["params"] = params; stats["cap"] = cap
    report[p] = stats
for p in TXDS:
    edited[p], painted = c.repaint_txd(orig[p])
    report[p] = {"painted": painted, "old": len(orig[p]), "new": len(edited[p]),
                 "cap": cap_of(p)}
    print(p, [x["name"] for x in painted], len(orig[p]), "->", len(edited[p]),
          "cap", cap_of(p), flush=True)
    assert len(edited[p]) <= cap_of(p), p

writes = []
for p in DFFS + TXDS:
    if edited[p] == orig[p]:
        report[p]["skipped"] = "unchanged"; continue
    local = p.replace("/", "_").replace(";1", "")
    with open(os.path.join(FILES, local), "wb") as fh: fh.write(edited[p])
    report[p]["local"] = local
    report[p]["sha256"] = hashlib.sha256(edited[p]).hexdigest()
    writes.append((p, edited[p]))

shutil.copyfile(SRC, OUT)
allowed = []
with open(OUT, "r+b") as f:
    for p, data in writes:
        rec_off, ext, sz, _ = rec[p]
        cap = cap_of(p)
        assert len(data) <= cap, (p, len(data), cap)
        f.seek(ext*SECTOR); f.write(data)
        allowed.append((ext*SECTOR, ext*SECTOR+len(data)))
        for off, val in ((rec_off+10, struct.pack("<I", len(data))),
                         (rec_off+14, struct.pack(">I", len(data)))):
            f.seek(off); f.write(val); allowed.append((off, off+4))
diff = outside = 0
with open(SRC, "rb") as a, open(OUT, "rb") as b:
    pos = 0
    while True:
        ca, cb = a.read(1 << 22), b.read(1 << 22)
        if not ca: break
        if ca != cb:
            for i in range(len(ca)):
                if ca[i] != cb[i]:
                    diff += 1
                    if not any(s <= pos+i < e for s, e in allowed): outside += 1
        pos += len(ca)
print("diff", diff, "outside", outside); assert outside == 0
rep = {"src": SRC, "src_sha256": SRC_SHA, "out": OUT, "out_sha256": c.sha(OUT),
       "size": os.path.getsize(OUT), "diff_bytes": diff, "outside_allowed": outside,
       "allowed_ranges": allowed, "files": report,
       "credit": "Saber head/hair source JustNerro CC-BY",
       "note": "Neptune staged only, NOT PS3 installed"}
json.dump(rep, open(os.path.join(OUTDIR, "stage40_report.json"), "w"), indent=1)
print(json.dumps({k: rep[k] for k in ("out", "out_sha256", "size", "diff_bytes",
                                      "outside_allowed")}, indent=1))
print("OK", len(writes), "files")
