# Manhunt 2 PS2 — Category 2: Cutscene swaps feasibility prototype (2026-12-20)

Scope honoured: retail USA ISO only (`~/workspace/manhunt2/Manhunt2_USA.iso`,
2,657,058,816 B, 1,297,392 sectors, SHA-256
`8d59214e82dfea8f5a4b44b62d8ce9f34753ca09fc45fb3a8385ed2c5b72bdd2`) plus an
original generated test-pattern clip. No beta/leaked cutscenes, no PC mod
downloads, nothing sent to PS3, no full-ISO copy made. Prior ledger read:
7-stage cumulative build installed, hardware pending; Stage-5 tail-gap
relocation + ISO9660 directory repoint precedent applied below.

## Verdict

**FEASIBLE — high confidence for retail-to-retail swaps, good confidence for
new/original clips, hardware test still required for both.**

1. **Swap two existing retail FMVs: trivially feasible.** Every movie is a
   standalone file; swapping the two ISO9660 directory records' extent+size
   fields (both-endian, 20 changed bytes in one directory sector) exchanges
   them with zero data movement and zero size constraint. Prototype done and
   validated offline (below).
2. **Replace an FMV with a newly encoded clip: feasible with open tools.**
   Retail PSS is plain MPEG-2 Program Stream (video) + uncompressed PCM audio
   in a Sony private stream — *not* ADPCM in this title. ffmpeg encodes the
   video half exactly to spec; it has no PSS muxer and rejects the audio
   format, so a small custom muxer (written here, `pss_mux.py`) packetises
   ffmpeg's MPEG-2 ES + PCM into the retail packet structure. A 3 s original
   test pattern was encoded, muxed, ffprobe-validated and fully decoded
   (90/90 frames). Whether the PS2/netemu player accepts our mux is the one
   unproven link — needs a hardware test with the test pattern in the
   STINGER slot (short, boot-visible, easy to revert).
3. **PC/Wii cutscene → PS2: a transcode, not a file swap.** PC movies are
   Bink `.bik` (640×480 retail; `movies\stinger.bik`/`stinger_wide.bik` per
   PCGamingWiki). Bink 1 decodes in ffmpeg, so the path is
   decode → scale/fps-convert to 720×480@29.97 → re-encode as below →
   retime subtitles. Wii container was not verified from a disc in this
   audit (no Wii material touched); format-wise the same transcode applies
   whatever the source container, plus aspect/fps conversion. Direct
   `.bik`-into-`.PSS` renaming will not work — different codec, different
   container, PS2 player is an MPEG/IPU decoder.

## (a) Inventory — what is on the retail disc

ISO9660 walk (own parser; `iso_listing.txt`, `iso_inventory.json`):
587 entries / 524 files. Movie extensions present: **only `.PSS` (24 files,
1,464,516,704 B total — 55% of the disc)**. No `.IPU/.M2V/.SFD/.MOV/.BIK/.MPG`.
All under `/MOVIES/` (directory extent 263, 1,630 B), plus subtitle GXTs
under `/MOVIES/SUBS/<name>/US.GXT`.

| File | Extent | Bytes | MiB |
|---|---|---|---|
| A02_TH_I.PSS | 3212 | 29,638,660 | 28.27 |
| A02_TH_O.PSS | 17685 | 38,273,028 | 36.50 |
| A03_NE_I.PSS | 36374 | 64,126,980 | 61.16 |
| A03_NE_O.PSS | 67687 | 55,541,764 | 52.97 |
| A04_SM_I.PSS | 94808 | 38,895,620 | 37.09 |
| A04_SM_O.PSS | 113801 | 35,405,828 | 33.77 |
| A06_CI_I.PSS | 131090 | 13,582,340 | 12.95 |
| A07_TO_I.PSS | 137723 | 20,561,924 | 19.61 |
| A09_BU_I.PSS | 147764 | 24,018,948 | 22.91 |
| A10_BR_I.PSS | 159493 | 57,196,548 | 54.55 |
| A10_BR_O.PSS | 187422 | 29,343,748 | 27.98 |
| A11_ME_I.PSS | 201751 | 34,291,716 | 32.70 |
| A11_ME_O.PSS | 218496 | 113,541,124 | 108.28 |
| A12_PL_I.PSS | 273937 | 38,354,948 | 36.58 |
| A14_SU_I.PSS | 292666 | 43,008,004 | 41.02 |
| A15_CE_I.PSS | 313667 | 63,979,524 | 61.02 |
| A15_CE_O.PSS | 344908 | 242,319,364 | 231.09 |
| A16_TV_I.PSS | 463229 | 48,300,036 | 46.06 |
| A17_CR_I.PSS | 486814 | 11,796,484 | 11.25 |
| A17_CR_O.PSS | 492575 | 39,288,836 | 37.47 |
| A18_MA_I.PSS | 511760 | 63,979,524 | 61.02 |
| A18_MA_O.PSS | 543001 | 245,776,388 | 234.39 |
| STINGER.PSS | 663010 | 8,110,084 | 7.73 |
| TITLE.PSS | 666997 | 105,185,284 | 100.31 |

Notes:
- Every PSS size ≡ 4 (mod 2048) and ≡ 4 (mod 16384): files are N×16 KiB
  packs + 4-byte end code. Extents are sector-packed back-to-back
  (e.g. STINGER 663010+3961 sectors = 666971, where SUBS GXTs begin).
- `A15_CE_I.PSS` and `A18_MA_I.PSS` are **byte-identical duplicates**
  (SHA-256 `fd3d2558…f701a23`, both 63,979,524 B) — the same intro FMV
  stored twice. A15/A18 outros are the two huge files (~231/234 MiB,
  presumably ending+credits).
- ELF strings confirm the loader: `MOVIES/`, `.pss`, `stinger.pss`,
  `title.pss`, `MOVIES/SUBS/`, `movies/subtitles/`.

### FMV vs real-time cutscenes

MH2 mixes both. Episode intro/outro "bookends" are FMV where a PSS exists;
in-episode cutscenes are real-time (MLS scripts, `CutSceneStart`, camera
files — ELF has `CUTSCENE.CAM`, `BOOKEND_CUTSCENE_*`). Cross-tab of
SUBS folders vs PSS presence (`subs_crosstab.txt`):

- **No PSS (real-time or none):** A01_ES_I (has subtitle GXT — real-time
  intro with subs), A01_ES_O, A06_CI_O, A07_2T_I, A07_2T_O (Safe House —
  both real-time, consistent with Stage 2/3 findings), A07_TO_O, A09_BU_O,
  A12_PL_O, A14_SU_O, A16_TV_O. Their SUBS dirs are empty (96 B) except
  A01_ES_I.
- **PSS + subs:** all other intro/outro pairs listed above.
- Swapping FMVs therefore only affects bookend movies; real-time scenes
  cannot be "swapped" this way (they are scripted in-engine).

### Container/codec — verified from retail headers, not assumed

All 24 files share an identical head:
`000001ba 440004000401 012663f8` (MPEG-2 PS pack header, fixed mux rate),
system header `000001bb0009 80933100217fe0e706`, then video PES `000001e0`.
Extracted the 3 smallest (STINGER, A17_CR_I, A06_CI_I) and probed
(`ffprobe_retail.txt`, `pes_parse.txt`, `audio_parse*.txt`):

- **Video:** MPEG-2 Main profile, **720×480, SAR 8:9 (DAR 4:3),
  30000/1001 fps, progressive, sequence bitrate 6,000,000, VBV buffer
  1,835,008 bits**, B-frames present. Sequence header bytes
  `000001b3 2d01e024 0ea62380` identical in all sampled files.
  Durations: STINGER 8.575 s, A17_CR_I 12.446 s, A06_CI_I 14.348 s;
  total bitrate ≈7.57 Mbit/s.
- **Audio:** private stream `0xBD`, substream `A0`, Sony `SShd`/`SSbd`
  chunks: **48,000 Hz, 2 channels, signed 16-bit little-endian PCM**
  (≈1.536 Mbit/s). Proven by parsing: s16le deinterleaved samples are
  smooth (mean |Δ| ≈30–1,800, plausible RMS), big-endian interpretation is
  noise (mean |Δ| ≈13,000–22,000); byte rate matches PCM exactly, not
  4-bit ADPCM (which would be ~0.38 Mbit/s). **Correction to the usual
  assumption: this title's PSS audio is PCM, not ADPCM** — which makes
  re-encoding easier (no ADPCM encoder needed).
- **Packet structure:** 16,384-byte packs (pack headers only at
  16 KiB-aligned offsets; STINGER = 495 packs + end code). PES packets
  sized 4,096/4,082 to fill packs exactly; video PES optional header is
  always 10 bytes (PTS+DTS, or 0xFF stuffing), audio PES carries PTS +
  stuffing + `FF A0 00 00` before data; `0xBE` padding PES and a final
  `000001b9` end code. First PTS = 4098 (90 kHz), first DTS = 1095.
  ffprobe sees only the video stream (private audio is opaque to it) —
  audio validation needs the PES parser used here.

## (b) Prototypes

### B1. Retail-to-retail swap (STINGER ↔ A17_CR_I, different sizes)

Staged extracted-only (`swap_prototype.py/.txt`, `extracted/`, `swapped/`,
`movies_dir_original.bin`, `movies_dir_swapped.bin`):

- STINGER: extent 663010, 8,110,084 B, SHA-256 `12ff6bbf…e688958`.
  A17_CR_I: extent 486814, 11,796,484 B, SHA-256 `143e10ab…a8e8daf`.
- Directory records at ISO offsets 540084 (STINGER) and 539836 (A17_CR_I)
  in the MOVIES directory sector (extent 263). Swapping the 16-byte
  extent+size fields (both-endian) of the two records = **20 changed bytes**
  in one 2,048-byte sector; directory sector SHA-256
  `669c3c3f…cda3808` → `95e1a37e…cae323a`. No file data moves, no other
  extent touched, ISO size/volume unchanged. This is the cleanest possible
  swap and works for **any** pair regardless of size difference.
- Validation: swapped logical files hash-match the opposite retail files;
  ffprobe parses both (720×480, 29.97, durations exchanged 8.575↔12.446 s).
- Caveats that are content-level, not format-level: subtitle GXT stays with
  the slot (A17_CR_I subs are an 8-byte stub; STINGER has none — a swap
  involving a subtitled slot would show the wrong lines/timing), and the
  game may assume a duration (e.g. TITLE loop, stinger timing) — untested
  on hardware.

### B2. Extent/size handling for a replacement clip

- **In-place overwrite:** fits iff new size ≤ target extent capacity
  (sectors×2048). Example: STINGER (8,110,084) into A17_CR_I capacity
  11,798,528 fits with 3,688,444 B slack (update directory size field;
  leave slack bytes stale). Reverse (11,796,484 into 8,112,128) overflows
  by 3,684,356 B — cannot overwrite in place (next extent is live data).
- **Tail-gap relocation (Stage-5 precedent):** write the new file into the
  free tail gap and repoint its directory record (both-endian extent+size),
  no existing extent shifted. Retail gap: sectors 1287137–1297392 =
  **10,255 sectors / 21,002,240 B**. In the current cumulative Stage-7 ISO
  the gap is partly consumed (Stage 5/6 relocations): free from sector
  1288824 = **8,568 sectors / 17,547,264 B**. So in the live build a
  relocated replacement must be ≤17.5 MB (≈18 s at retail bitrate) unless
  it fits its target extent in place. Anything longer must fit in place —
  fine for most slots (median PSS ≈38 MB ≈40 s), but e.g. a new TITLE
  (105 MB slot) or outro must be authored to the slot size, which the
  encoder controls via bitrate/duration.
- UDF bridge structures are not updated by directory repointing (same noted
  risk as Stage 5; ISO9660 path is what the game/netemu uses — precedent
  already installed, hardware pending).

### B3. Re-encode an original clip to PSS with open tools

Attempts (`native_*.log`):
- ffmpeg has **no PSS muxer and no IPU encoder** (checked encoder/muxer
  lists, ffmpeg 8.1.2). `-f vob`/`-f mpeg` reject `pcm_s16le` and
  `adpcm_ima_wav` ("Unsupported audio codec… mp1/mp2/mp3/pcm_dvd/
  pcm_s16be/ac3/dts").
- `-f vob` + `pcm_dvd` succeeds (`test_native_dvdpcm.pss`, 2,562,048 B)
  but produces DVD-style LPCM private stream + different system header —
  not the Sony `SShd` layout; the PS2 player would very likely reject or
  mute it. Not a valid PSS substitute.
- **Working route:** ffmpeg MPEG-2 ES + raw PCM → custom muxer
  (`pss_mux.py`, original code) reproducing the retail packet structure:
  16 KiB packs, retail pack/system headers, E0 PES (hdrlen 10, PTS/DTS),
  BD PES with `FF A0 00 00` + `SShd`/`SSbd` + s16le PCM, BE padding, B9 end.

Test clip: generated `testsrc2` 720×480@30000/1001, 3 s + 440 Hz sine
48 kHz stereo. Video encode:
`-c:v mpeg2video -b:v 6M -minrate 6M -maxrate 6M -bufsize 1835008
-aspect 4:3 -g 15 -bf 2`. Result `test_pattern.pss`:
2,801,668 B (=171 packs×16384+4), SHA-256 `1131e8e9…8332e`.

Validation (`ffprobe_testpattern.txt`, `validate_testpattern.txt`):
- ffprobe: `mpeg2video Main 720×480 SAR 8:9 30000/1001, bit_rate 6000000`,
  format `mpeg`, duration 3.003 s, total bitrate 7,463,651 (≈retail 7.57M).
- Sequence header **byte-identical to retail**
  (`000001b32d01e0240ea62380…`); pack/system headers match retail template.
- Full decode: **90/90 frames, no DTS warnings**, 3.00 s.
- Own PES parser: 611×E0, 160×BD, 6×BE, 1×BB, all pack offsets
  16 KiB-aligned, B9 terminator; extracted PCM = exactly 576,000 B
  (3 s×48 kHz×2 ch×2 B), RMS 2047.5 (sine as authored).

Honest limits: no official Sony encoder/muxer was used; GOP structure
(15, bf=2), VBV behaviour, SCR/PTS cadence and pack interleave are
retail-*mimicking*, not retail-identical (e.g. retail first video PES uses
hdrlen 13, ours 10; retail SCR repeats across packs, ours advances per
pack). ffmpeg's MPEG-2 encoder is a real MPEG-2 encoder and the IPU is a
standard MPEG-2 decoder, so acceptance is plausible — but **only a
hardware test proves the game's player (and netemu streaming) accepts it**.
Audio is the bigger unknown: if the player validates `SShd` fields strictly,
our header (copied field values) should pass; if it expects ADPCM for some
slots, we'd get noise/mute — retail evidence says PCM for sampled slots.

## (c) What a PC/Wii cutscene swap would require, format-wise

1. **Decode source:** PC `.bik` (Bink 1, 640×480, proprietary wavelet codec
   + Bink audio) decodes with ffmpeg's Bink decoder. Renaming/transplanting
   the file is impossible — PS2 has no Bink decoder in this title.
2. **Convert:** scale 640×480 → 720×480 (SAR 8:9), fps → 30000/1001
   (PC/Wii sources may be 30/60 fps — frame-rate conversion or duplicate/
   drop), audio → 48 kHz s16le stereo PCM.
3. **Re-encode + mux** exactly as B3, authored to fit the target slot
   (in-place capacity, or ≤17.5 MB tail-gap in the cumulative build).
4. **Subtitles:** retime/replace `/MOVIES/SUBS/<slot>/US.GXT`
   (LINE0…/PAUSE0… keys with timing fields) to the new clip, or stub it —
   otherwise retail lines appear over the new movie.
5. **Wii:** container not verified in this audit (no Wii disc/material
   touched, per boundaries). The requirement is the same transcode chain;
   only the decode step differs by source container, plus any
   aspect/fps/colour differences. Anyone claiming a Wii file drops in
   directly is wrong for the same codec reason as PC.

## Risks

- **Hardware acceptance unproven** for both prototypes (swap is
  near-certain — same retail bytes, only directory pointers move; new-mux
  acceptance is the real question). Nothing here is claimed working.
- Duration assumptions in game code (TITLE loop point, stinger sync,
  skip logic) unknown; a much longer/shorter replacement may be cut off
  or hang waiting — test with STINGER first.
- Subtitle mismatch on swapped/replaced slots (above).
- Tail-gap budget in cumulative build is 17,547,264 B total, shared with
  any future relocations — one medium movie exhausts it; in-place authoring
  is the scalable route.
- UDF structures stale after directory repoint (Stage-5 precedent risk).
- Netemu streaming of a relocated movie extent: same mechanism as Stage-5
  MODELS/TXD relocation, still hardware-pending overall.

## Next step (recommended)

One hardware test that settles the big unknown: build a variant ISO from
the cumulative Stage-7 image with `test_pattern.pss` (2.8 MB, fits in
place) written over the STINGER extent + directory size update, install
via the usual gated route (XMB + Cobra + Player 1, backup first), and
launch — test pattern + 440 Hz tone at boot = custom PSS mux accepted;
black screen/hang/mute = mux needs work, restore backup. Only after that,
author a real replacement clip to slot size. The retail↔retail directory
swap can ride along in the same test build if Richard wants it proven too.

## Artefacts (this folder)

`report.md`, `iso_listing.txt`, `iso_inventory.json`, `subs_crosstab.txt`,
`ffprobe_retail.txt`, `ffprobe_swapped.txt`, `ffprobe_testpattern.txt`,
`pes_parse.txt`, `audio_parse.txt`, `audio_parse2.txt`,
`swap_prototype.py/.txt`, `movies_dir_original.bin`,
`movies_dir_swapped.bin`, `extracted/` (3 smallest retail PSS),
`swapped/` (logical swap), `pss_mux.py/.txt`, `test_video.m2v`,
`test_audio.pcm`, `test_pattern.pss`, `test_native_dvdpcm.pss`,
`native_vob.log`, `native_adpcm.log`, `validate_testpattern.txt`,
`hashes.txt`.
