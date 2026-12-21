#!/usr/bin/env python3
"""Stage42 Saber Safe House cutscene face fix build (2026-12-20). Base Stage41
(hash-asserted, copied to OUT); Saber DFF/TXD extents regenerated
from Stage39 inputs with stage42_core and spliced in, so diff vs
Stage41 is confined to Saber extents + directory size records and
every other Stage41 feature is preserved by construction.
Neptune staged only, NO PS3 install. Leo untouched.
Credit JustNerro CC-BY."""
import hashlib, json, os, shutil, struct, sys
sys.path.insert(0, r"C:\Users\Public\saber-stage42-20261220")
sys.path.insert(0, r"C:\Users\Public\saber-facehands-20261220")
sys.path.insert(0, r"C:\Users\Public\saber-audit-20261220\stage31")
import stage42_core as c

W = r"C:\Users\Public\manhunt2-restore-20261219"
BASE = os.path.join(W, "Manhunt2_stage41_saberquality.iso")
IN39 = os.path.join(W, "Manhunt2_stage39_proportions.iso")
OUT = os.path.join(W, "Manhunt2_stage42_saberface.iso")
BASE_SHA = "fc8228359bb8c327cf59fc98f3c8399a2a9bd5942ff638887dbb5ad52f5c48d2"
IN39_SHA = "73687c0dc294f8e7327c8abffbe4017d730848cde27f1d187fcc70e1b9efaaa8"
OUTDIR = r"C:\Users\Public\saber-stage42-20261220"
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
            {"palm_seg": 5, "finger_seg": 3, "hand_detail": 0.5,
             "fringe": True, "fringe_lite": True, "lock_seg": 4,
             "seam_relax": True, "hair_extra": True, "tries": 64},
            {"palm_seg": 5, "finger_seg": 4, "hand_detail": 0.5,
             "fringe": True, "fringe_lite": True, "lock_seg": 4,
             "seam_relax": True, "hair_extra": False, "tries": 64},
            {"palm_seg": 5, "finger_seg": 4, "hand_detail": 0.5,
             "fringe": False, "locks": True, "lock_seg": 4,
             "seam_relax": True, "hair_extra": False, "tries": 64}]

assert c.sha(BASE) == BASE_SHA, "stage41 base hash mismatch"
assert c.sha(IN39) == IN39_SHA, "stage39 input hash mismatch"
assert not os.path.exists(OUT), "stage42 out already exists; refusing overwrite"
with open(IN39, "rb") as f:
    rec39 = c.iso_index(f)
    def read39(path):
        r = rec39[path]; f.seek(r[1]*SECTOR); return f.read(r[2])
    orig39 = {p: read39(p) for p in DFFS + TXDS}
with open(BASE, "rb") as f:
    rec = c.iso_index(f)
    exts = sorted({r[1] for r in rec.values()})
    def cap_of(path):
        r = rec[path]; nxt = min([x for x in exts if x > r[1]], default=None)
        return (nxt - r[1]) * SECTOR if nxt else os.path.getsize(BASE) - r[1]*SECTOR
    # sanity: extents identical layout between stage39 and stage41
    for p in DFFS + TXDS:
        assert rec[p][1] == rec39[p][1], (p, "extent moved")

edited, report = {}, {}
for p in DFFS:
    cap = cap_of(p); chosen = None
    for ai, params in enumerate(ATTEMPTS):
        out, stats = c.edit_dff(orig39[p], p, params)
        print(p, "attempt", ai, len(orig39[p]), "->", len(out), "cap", cap, flush=True)
        if len(out) <= cap:
            chosen = (out, stats, ai, params); break
    assert chosen, (p, "no attempt fits cap", cap)
    edited[p], stats, ai, params = chosen
    stats["attempt"] = ai; stats["params"] = params; stats["cap"] = cap
    stats["headroom"] = cap - len(edited[p])
    report[p] = stats
for p in TXDS:
    edited[p], painted = c.repaint_txd(orig39[p])
    report[p] = {"painted": painted, "old": len(orig39[p]), "new": len(edited[p]),
                 "cap": cap_of(p), "headroom": cap_of(p) - len(edited[p])}
    print(p, [x["name"] for x in painted], len(orig39[p]), "->", len(edited[p]),
          "cap", cap_of(p), flush=True)
    assert len(edited[p]) <= cap_of(p), p

writes = []
for p in DFFS + TXDS:
    local = p.replace("/", "_").replace(";1", "")
    with open(os.path.join(FILES, local), "wb") as fh: fh.write(edited[p])
    report[p]["local"] = local
    report[p]["sha256"] = hashlib.sha256(edited[p]).hexdigest()
    writes.append((p, edited[p]))

shutil.copyfile(BASE, OUT)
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
with open(BASE, "rb") as a, open(OUT, "rb") as b:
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
print("diff_vs_stage41", diff, "outside", outside); assert outside == 0
rep = {"base": BASE, "base_sha256": BASE_SHA, "inputs39": IN39,
       "inputs39_sha256": IN39_SHA, "out": OUT, "out_sha256": c.sha(OUT),
       "size": os.path.getsize(OUT), "diff_bytes_vs_stage41": diff,
       "outside_allowed": outside, "allowed_ranges": allowed, "files": report,
       "credit": "Saber head/hair source JustNerro CC-BY",
       "note": "Neptune staged only, NOT PS3 installed"}
json.dump(rep, open(os.path.join(OUTDIR, "stage42_report.json"), "w"), indent=1)
print(json.dumps({k: rep[k] for k in ("out", "out_sha256", "size",
                                      "diff_bytes_vs_stage41", "outside_allowed")}, indent=1))
print("OK", len(writes), "files")
