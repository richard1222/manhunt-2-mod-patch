#!/usr/bin/env python3
"""Stage 1 Manhunt 2 decapitation gate flip - BUILD ONLY, no PS3 contact.

Runs on Neptune. Source = 2026-12-18 uncensored+cheats ISO.
Change: exactly one ELF word, VA 0x228380 bne 0x1485006f -> NOP 0x00000000.
Aborts before writing if source hash / gate word / cheat words / INI mismatch.
"""
import hashlib, json, os, shutil, struct, sys

SRC_DIR = r"C:\Users\Public\manhunt2-cheats-20261218"
SRC = os.path.join(SRC_DIR, "Manhunt2_USA_UNCENSORED_cheats.iso")
ORIG_BACKUP = os.path.join(SRC_DIR, "Manhunt2_USA_UNCENSORED_original.iso")
WORK = r"C:\Users\Public\manhunt2-restore-20261219"
SOURCE_COPY = os.path.join(WORK, "Manhunt2_USA_UNCENSORED_cheats_source.iso")
OUT = os.path.join(WORK, "Manhunt2_USA_UNCENSORED_cheats_decap.iso")
REPORT = os.path.join(WORK, "stage1_build_report.json")

EXPECT_SRC_SHA = "9308d41c1459ea441a2d78cd48f150cc83fb30ba9b8d0f7d60c429f42136513b"
EXPECT_ORIG_SHA = "a0cb4ab430634b8de2fb49d4ddc814711f7297e956ad148069db4dbb421dde68"
EXPECT_SIZE = 2657075200
GATE_VA = 0x228380
GATE_ORIG = 0x1485006F
GATE_NEW = 0x00000000

# All 15 words written by 2026-12-18 cheat build (13 differ from stock,
# 2 cave delay-slot NOPs were already zero). Entry + ammo + both caves.
CHEAT_WORDS = {
    0x3684F8: 0x080F7349,  # entry j cave
    0x3646B4: 0x080F7350,  # ammo store -> jal cave2 (infinite ammo)
    0x3DCD24: 0x70000C28, 0x3DCD28: 0x3C08004C, 0x3DCD2C: 0x2508F024,
    0x3DCD30: 0x24090001, 0x3DCD34: 0xAD090000, 0x3DCD38: 0x080DA140,
    0x3DCD3C: 0x00000000,
    0x3DCD40: 0x3C08004C, 0x3DCD44: 0x2508F024, 0x3DCD48: 0x24090001,
    0x3DCD4C: 0xAD090000, 0x3DCD50: 0x03E00008, 0x3DCD54: 0x00000000,
}

def sha256(path):
    h = hashlib.sha256()
    with open(path, "rb") as f:
        for b in iter(lambda: f.read(8 * 1024 * 1024), b""):
            h.update(b)
    return h.hexdigest()

def iso_files(f):
    """ISO9660 walk -> {path: (extent, size, flags)}"""
    f.seek(16 * 2048); pvd = f.read(2048)
    assert pvd[1:6] == b"CD001", "no ISO9660 PVD"
    root = pvd[156:156 + 34]
    def parse(extent, size, path=""):
        out = {}; off = 0
        f.seek(extent * 2048); buf = f.read(size)
        while off < size:
            ln = buf[off]
            if ln == 0:
                off = ((off // 2048) + 1) * 2048; continue
            rec = buf[off:off + ln]
            ext = struct.unpack_from("<I", rec, 2)[0]
            sz = struct.unpack_from("<I", rec, 10)[0]
            flags = rec[25]; nl = rec[32]
            name = rec[33:33 + nl].decode("ascii", "replace")
            if name not in ("\x00", "\x01"):
                out[path + name] = (ext, sz, flags)
                if flags & 2:
                    out.update(parse(ext, sz, path + name + "/"))
            off += ln
        return out
    return parse(struct.unpack_from("<I", root, 2)[0],
                 struct.unpack_from("<I", root, 10)[0])

def inspect(path):
    """Return dict: elf extent/size, gate+cheat words, INI facts. Read-only."""
    with open(path, "rb") as f:
        files = iso_files(f)
        elf_key = [k for k in files if "SLUS_216.13" in k.upper()]
        assert len(elf_key) == 1, elf_key
        elf_ext, elf_size, _ = files[elf_key[0]]
        f.seek(elf_ext * 2048); magic = f.read(4)
        assert magic == b"\x7fELF", magic
        def iso_off(va):
            return elf_ext * 2048 + (va - 0x100000 + 0x1000)
        def word(va):
            f.seek(iso_off(va)); return struct.unpack("<I", f.read(4))[0]
        ini_key = [k for k in files if k.upper().startswith("GLOBAL/LVLSETUP")]
        assert len(ini_key) == 1, ini_key
        ini_ext, ini_size, _ = files[ini_key[0]]
        f.seek(ini_ext * 2048); ini = f.read(ini_size)
        all_ini_sha = {}
        for k in sorted(files):
            if "LVLSETUP" in k.upper():
                e, s, _ = files[k]
                f.seek(e * 2048)
                all_ini_sha[k] = hashlib.sha256(f.read(s)).hexdigest()
        ini_lines = [l.strip() for l in ini.decode("ascii", "replace").splitlines()
                     if "COLRAMP" in l.upper()]
        return {
            "elf_file": elf_key[0], "elf_extent": elf_ext, "elf_size": elf_size,
            "gate_iso_offset": iso_off(GATE_VA), "gate_word": word(GATE_VA),
            "cheat_words": {hex(va): word(va) for va in CHEAT_WORDS},
            "ini_file": ini_key[0], "ini_extent": ini_ext, "ini_size": ini_size,
            "ini_sha256": hashlib.sha256(ini).hexdigest(),
            "all_lvlsetup_ini_sha256": all_ini_sha,
            "ini_colramp_lines": ini_lines,
        }

def check_preserved(info, label):
    for va, exp in CHEAT_WORDS.items():
        got = info["cheat_words"][hex(va)]
        assert got == exp, f"{label} cheat word {hex(va)} {got:08X} != {exp:08X}"
    tex = [l for l in info["ini_colramp_lines"]
           if l.upper().startswith("EXECUTION_COLRAMP_TEXTURE")]
    assert len(tex) == 1, (label, info["ini_colramp_lines"])
    # Uncensored form is the bare name (no '='); accept name-only or empty value.
    val = tex[0][len("EXECUTION_COLRAMP_TEXTURE"):].strip().lstrip("=").strip()
    assert val == "", f"{label} uncensor INI not empty: {tex[0]!r}"

def main():
    os.makedirs(WORK, exist_ok=True)
    for p in (SOURCE_COPY, OUT):
        if os.path.exists(p):
            print("ABORT exists, not overwriting:", p); return 2
    assert os.path.getsize(SRC) == EXPECT_SIZE, os.path.getsize(SRC)
    src_sha_before = sha256(SRC)
    print("source sha256", src_sha_before, flush=True)
    assert src_sha_before == EXPECT_SRC_SHA, "source hash mismatch vs ledger - ABORT"

    src_info = inspect(SRC)
    print("elf", src_info["elf_file"], "extent", src_info["elf_extent"],
          "size", src_info["elf_size"], flush=True)
    print("gate VA %#x iso_offset %d word %08X" % (
        GATE_VA, src_info["gate_iso_offset"], src_info["gate_word"]), flush=True)
    assert src_info["gate_word"] == GATE_ORIG, "gate word mismatch - ABORT, no write"
    check_preserved(src_info, "source")
    print("source uncensor INI + all 15 cheat words OK", flush=True)
    print("ini lines", src_info["ini_colramp_lines"], flush=True)

    shutil.copyfile(SRC, SOURCE_COPY)
    assert sha256(SOURCE_COPY) == EXPECT_SRC_SHA
    shutil.copyfile(SOURCE_COPY, OUT)
    print("copies made", flush=True)

    # Re-confirm gate in the actual output file before the single write.
    out_info = inspect(OUT)
    assert out_info["gate_word"] == GATE_ORIG
    assert out_info["gate_iso_offset"] == src_info["gate_iso_offset"]
    with open(OUT, "r+b") as f:
        f.seek(out_info["gate_iso_offset"])
        assert struct.unpack("<I", f.read(4))[0] == GATE_ORIG
        f.seek(out_info["gate_iso_offset"])
        f.write(struct.pack("<I", GATE_NEW))
        f.flush(); os.fsync(f.fileno())
    print("one word patched", flush=True)

    final = inspect(OUT)
    assert final["gate_word"] == GATE_NEW
    check_preserved(final, "patched")
    assert final["ini_sha256"] == src_info["ini_sha256"], "GLOBAL INI changed!"
    assert final["all_lvlsetup_ini_sha256"] == src_info["all_lvlsetup_ini_sha256"], \
        "a LVLSETUP.INI changed!"
    assert os.path.getsize(OUT) == EXPECT_SIZE

    # Whole-ISO diff vs source copy: exactly one word.
    diff = []
    with open(SOURCE_COPY, "rb") as a, open(OUT, "rb") as b:
        off = 0
        while True:
            ca, cb = a.read(8 * 1024 * 1024), b.read(8 * 1024 * 1024)
            if not ca:
                break
            assert len(ca) == len(cb)
            if ca != cb:
                for i in range(0, len(ca), 4):
                    if ca[i:i+4] != cb[i:i+4]:
                        diff.append((off + i, struct.unpack_from("<I", ca, i)[0],
                                     struct.unpack_from("<I", cb, i)[0]))
            off += len(ca)
    print("whole-iso diff words", len(diff),
          [(d[0], "%08X" % d[1], "%08X" % d[2]) for d in diff], flush=True)
    assert len(diff) == 1 and diff[0][0] == src_info["gate_iso_offset"]
    assert diff[0][1] == GATE_ORIG and diff[0][2] == GATE_NEW

    out_sha = sha256(OUT)
    src_sha_after = sha256(SRC)
    orig_sha = sha256(ORIG_BACKUP)
    assert src_sha_after == EXPECT_SRC_SHA, "source changed!"
    assert orig_sha == EXPECT_ORIG_SHA, "original backup changed!"
    print("patched sha256", out_sha, flush=True)
    print("source untouched", src_sha_after, flush=True)
    print("original backup untouched", orig_sha, flush=True)

    report = {
        "stage": "1 decapitation gate flip - BUILD+STAGE ONLY, not installed",
        "source": SRC, "source_sha256": src_sha_before, "size": EXPECT_SIZE,
        "source_copy": SOURCE_COPY, "patched": OUT, "patched_sha256": out_sha,
        "original_backup": ORIG_BACKUP, "original_backup_sha256": orig_sha,
        "elf_file": src_info["elf_file"], "elf_extent": src_info["elf_extent"],
        "elf_size": src_info["elf_size"],
        "gate_va": hex(GATE_VA), "gate_iso_offset": src_info["gate_iso_offset"],
        "gate_word_before": "%08X" % GATE_ORIG, "gate_word_after": "%08X" % GATE_NEW,
        "whole_iso_diff_words": [
            {"offset": d[0], "before": "%08X" % d[1], "after": "%08X" % d[2]}
            for d in diff],
        "cheat_words_verified": {hex(k): "%08X" % v for k, v in CHEAT_WORDS.items()},
        "ini_file": src_info["ini_file"], "ini_sha256": src_info["ini_sha256"],
        "all_lvlsetup_ini_count": len(src_info["all_lvlsetup_ini_sha256"]),
        "all_lvlsetup_ini_sha256": src_info["all_lvlsetup_ini_sha256"],
        "ini_colramp_lines": src_info["ini_colramp_lines"],
        "hardware_test": "PENDING - not installed, not claimed working",
    }
    with open(REPORT, "w") as f:
        json.dump(report, f, indent=2)
    print("report", REPORT)
    print("STAGE1_BUILD_OK")
    return 0

if __name__ == "__main__":
    sys.exit(main())
