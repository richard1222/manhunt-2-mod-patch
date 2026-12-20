#!/usr/bin/env python3
"""Stage 13: Custom intro swap (owner-supplied clip), cumulative on Stage 12
(dirty hobo Leo + Danny Saber). Neptune only. BUILD + STAGE ONLY.

Owner supplied the MP4 himself (480p,
90.23 s TV-size OP). Retail intro slot = /MOVIES/STINGER.PSS
(extent 663010, 8,110,084 B, 8.575 s, capacity 3,961 sectors).
Custom PSS (stage13_intro.pss, built with pss_mux_general.py):
chorus dance segment 73.2667 s + 257 frames = 8.575 s exact retail
duration, MPEG-2 720x480 SAR 8:9 30000/1001 6 Mbit/s, letterboxed
16:9 -> 4:3, PCM s16le 48 kHz stereo in Sony SShd/SSbd private
stream, 493 x 16 KiB packs + B9. In-place overwrite, directory
size field updated, slack zeroed. Diff confined to STINGER extent
+ directory size bytes.
"""
import hashlib, json, os, shutil, struct

WORK = r"C:\Users\Public\manhunt2-restore-20261219"
BASE = os.path.join(WORK, "Manhunt2_USA_UNCENSORED_cheats_decap_civvy_dumpster_deagle_vending_ending_unlockall_norating_leopuppetnastier_dannysaber.iso")
OUT = os.path.join(WORK, "Manhunt2_USA_UNCENSORED_cheats_decap_civvy_dumpster_deagle_vending_ending_unlockall_norating_leopuppetnastier_dannysaber_renaiintro.iso")
PSS = os.path.join(WORK, "stage13_intro.pss")
BASE_SHA = "436e927f154daffb0683e1ea6c277a19b38cf386fd39c70648ded3517b1432a3"
PSS_SHA = "1bf7560418fbce05806f18a1c6794bdf78bb2904c29516b171007e02a6f688fb"
SIZE = 2657075200
EXTENT = 663010
CAPACITY = 3961 * 2048
DIR_REC = 540084  # STINGER.PSS;1 record in MOVIES dir sector (audit)

def sha256(path):
    h = hashlib.sha256()
    with open(path, "rb") as f:
        for blk in iter(lambda: f.read(8 * 1024 * 1024), b""):
            h.update(blk)
    return h.hexdigest()

assert os.path.getsize(BASE) == SIZE
assert sha256(BASE) == BASE_SHA, "stage12 base hash mismatch"
pss = open(PSS, "rb").read()
assert hashlib.sha256(pss).hexdigest() == PSS_SHA, "pss hash mismatch"
assert len(pss) <= CAPACITY, (len(pss), CAPACITY)
assert len(pss) % 16384 == 4 and pss[-4:] == b"\x00\x00\x01\xb9"
print("base + pss hash OK, pss", len(pss), "capacity", CAPACITY, flush=True)

shutil.copyfile(BASE, OUT)
with open(OUT, "r+b") as f:
    f.seek(DIR_REC)
    rec = bytearray(f.read(64))
    name_len = rec[32]
    name = bytes(rec[33:33 + name_len])
    assert name == b"STINGER.PSS;1", name
    extent_le = struct.unpack("<I", rec[2:6])[0]
    size_le = struct.unpack("<I", rec[10:14])[0]
    assert extent_le == EXTENT, extent_le
    print("dir record ok, retail size", size_le, flush=True)
    # write PSS in place, zero slack to extent capacity
    f.seek(EXTENT * 2048)
    f.write(pss)
    f.write(b"\x00" * (CAPACITY - len(pss)))
    # directory size both-endian
    rec[10:14] = struct.pack("<I", len(pss))
    rec[14:18] = struct.pack(">I", len(pss))
    f.seek(DIR_REC)
    f.write(bytes(rec[:18]))
    # spot checks: decap NOP + unlock-all words preserved
    f.seek(3222400)
    assert f.read(4) == b"\x00\x00\x00\x00", "decap NOP missing"
    f.seek(3763872)
    words = struct.unpack("<III", f.read(12))
    assert words == (0x24020001, 0x03E00008, 0x00000000), [hex(w) for w in words]
print("patched, spot checks OK", flush=True)

# diff confinement vs base
diff_ranges = []
with open(BASE, "rb") as a, open(OUT, "rb") as b:
    off = 0
    while True:
        ca, cb = a.read(4 * 1024 * 1024), b.read(4 * 1024 * 1024)
        if not ca:
            break
        if ca != cb:
            for i in range(len(ca)):
                if ca[i] != cb[i]:
                    if diff_ranges and off + i == diff_ranges[-1][1]:
                        diff_ranges[-1][1] += 1
                    else:
                        diff_ranges.append([off + i, off + i + 1])
        off += len(ca)
allowed = [(DIR_REC + 10, DIR_REC + 18), (EXTENT * 2048, EXTENT * 2048 + CAPACITY)]
bad = [r for r in diff_ranges
       if not any(lo <= r[0] and r[1] <= hi for lo, hi in allowed)]
print("diff ranges", len(diff_ranges), "outside allowed", len(bad), flush=True)
assert not bad, bad[:5]
assert os.path.getsize(OUT) == SIZE
out_sha = sha256(OUT)
print("OUT SHA256", out_sha)
report = {
    "stage": 13, "base_sha256": BASE_SHA, "pss_sha256": PSS_SHA,
    "pss_size": len(pss), "slot": "/MOVIES/STINGER.PSS;1",
    "extent": EXTENT, "capacity": CAPACITY,
    "diff_ranges": len(diff_ranges), "diff_outside_allowed": 0,
    "out": os.path.basename(OUT), "out_sha256": out_sha, "size": SIZE,
}
with open(os.path.join(WORK, "stage13_build_report.json"), "w") as f:
    json.dump(report, f, indent=2)
print(json.dumps(report, indent=2))
