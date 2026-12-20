# Manhunt 2 PS2 feasibility prototype — Category 1: SKINS / MODELS (2026-12-20)

Retail USA disc ISO only (`~/workspace/manhunt2/Manhunt2_USA.iso`,
2,657,058,816 B, SHA-256
`8d59214e82dfea8f5a4b44b62d8ce9f34753ca09fc45fb3a8385ed2c5b72bdd2`) +
original-authored recolor. No leaked beta/Wii/PC mod assets, no Nostalgia
files, nothing sent to PS3. Prior ledger:
`~/workspace/manhunt2-restore-20261219/README.md` (Stage 5 TCDT writer +
PMLC graft, cumulative build installed, hardware test pending — this
prototype is separate and also **not hardware-tested**).

Script: `prototype_skins_models.py` (re-runnable, asserts every claim below).
Machine-readable evidence: `results.json`.

## Verdict

- **Skins/textures: POSSIBLE (proven offline).** Danny's body texture was
  decoded, recolored (green asylum jumpsuit → crimson), re-encoded and
  spliced in-place into a copy of his TXD; reparse + round-trip validate.
  Arbitrary new artwork is **possible-with-limits** (16/256-colour palette,
  power-of-two, GS swizzle, mip rules below).
- **Models: POSSIBLE-WITH-LIMITS.** Container round-trip, in-place edits and
  (Stage 5) append-only chunk grafts are proven offline. Converting a whole
  PC/Wii character model is **not drop-in**: geometry/bones/materials must be
  rebuilt in Leeds PS2 native form; open-source tooling exists but is
  experimental (BLeeds). No model conversion was attempted here, per bounds.

## Premise correction (important)

Manhunt 2 is **not** RenderWare-stream / DDS / TPL native on any platform.
It is the Rockstar **Leeds** engine (derived from RenderWare, `Rsl*` objects,
platform-specific geometry, relocatable memory-image chunks instead of RW
streams on PS2/PSP):
[Leeds Engine](https://gtamods.com/mediawiki/index.php?title=Leeds_Engine&oldid=17770),
[Relocatable chunk](https://gtamods.com/wiki/Relocatable_chunk).
PC uses `.mdl` models + `.tex` texture archives; PS2 uses `.DFF`/`.TXD`
extensions but the contents are Leeds `PMLC`/`TCDT` relocatable containers,
**not** RW clump (`0x10`) / texture-dictionary (`0x16`) streams
([RW stream format](https://www.grandtheftwiki.com/RenderWare_binary_stream_file);
that is Manhunt 1 / GTA-era). A Manhunt 2 TEX/TXD editor exists with platform
switching for PC/PS2/PSP/Wii and PC mip support
([ModDB](https://www.moddb.com/games/manhunt-2/addons/manhunt-2-textxd-editor),
[program list](https://libertycity.net/files/manhunt-2/programs/)), and an
MDL editor claims Wii/PSP/PS2/PC `.mdl`/`.dff` support
([ModDB](https://www.moddb.com/downloads/manhunt2-mdl-editor)) — i.e. the
same Leeds family per platform, with platform-native payloads inside.

## (a) Format comparison

### PS2 textures — `TEXPS2.TXD` / `GLOBAL/*.TXD`, magic `TCDT` (disc evidence)

Survey of all 45 TXD files on the retail disc (script, `results.json`):
44 parse + rebuild byte-identical; only `GLOBAL/PICS/GLOBAL.TXD` (13
textures, 48 relocs vs expected 54) is a different variant and was not
touched. 5,704 textures total: **5,024 fmt4 + 680 fmt8**, nothing else.

- Container: `TCDT` header (version 1, size, reloc-table offset ×2, reloc
  count), texture count at `+0x20`, sentinel-linked entry list at
  `+0x24/+0x28`; relocation table at end = `{0x24,0x28}` + per entry
  `{+0,+4,+0x60,+0x64}`. Usually Z2HM-wrapped (zlib) on disc; repacking
  retail raw is byte-identical.
- Entry (0x70 B): next/prev, name[64] at `+8`, width `+0x48`, height
  `+0x4C`, **fmt = bits-per-pixel (4 or 8)** `+0x50`, pitch bytes `+0x54`
  (= `w*fmt/8`; 11 exceptions, all 8×8 fmt4 with pitch 8), flags `+0x58`
  (`0x45` fmt4 / `0x25` fmt8 — cf. RW PAL4/PAL8 raster constants
  `0x4504/0x2504`), field `+0x5C` whose **low byte is the mip-level count**
  (1–6 on disc; upper bytes partly uninitialised-looking), pixel pointer
  `+0x60`, palette pointer `+0x64`.
- Pixels: GS palettised formats PSMT4/PSMT8
  ([TM2/GS registers](https://openkh.dev/common/tm2.html)). fmt4 = two
  indices/byte, **low nibble first**; fmt8 = one byte/index. Data is
  **GS column-swizzled, not scanline** — linear decode is visibly scrambled;
  the public PSMT8-vs-PSMCT32 / PSMT4-vs-PSMCT16 column bit-shuffle
  ([Coney RW research](https://ryubara.github.io/coney/research/formats/renderware/))
  decodes recognisably and re-encodes retail blocks **byte-identical**
  (player body/head, CJ_DESERTEAGLE, Bag_head levels ≥16 wide).
- Palette: RGBA bytes, **alpha 0–128, 128 = opaque** (all 16 player-body
  entries alpha 128). fmt4: 16 entries × 4 B, stored linear. fmt8: 256 × 4 B
  stored in **CSM1 order** (logical index `i` at stored slot with index bits
  3/4 swapped; [PS2 CLUT swizzle](https://ps2-edu.tensioncore.com/old/palt/palt.html)) —
  CJ_DESERTEAGLE only decodes correctly with CSM1 applied.
- Mips: stored after the base level, each level halved and swizzled the
  same way; block size = Σ `w·h·fmt/8` over `mip_count` levels predicts the
  on-disc gap for every texture except the eleven 8×8 fmt4 (64 B stored vs
  32 B predicted, i.e. minimum block). Player textures are mip_count 1
  (base only). **Limit:** the smallest 8-wide mip level does not decode with
  the column formula (it degenerates below 16 wide; Bag_head/CJ 8×8 levels
  incoherent, MAE 28–42 vs downscale, while ≥16 levels are exact/coherent).
  Its exact layout is uncracked — generate mips only down to 16, or copy a
  retail smallest level, until cracked.

### PC textures — `.tex` (Leeds), payload D3D-style

Not DDS files and not RW TXD. The TEX container holds named textures whose
PC payloads are Direct3D formats (DXT1/DXT5-class block compression and/or
uncompressed ARGB, with mip chains — the TEX editor advertises PC mip
support). DDS itself is just the Microsoft container for those payloads
(4×4 blocks, 8 B/block DXT1, 16 B/block DXT5, mip chain in header:
[Microsoft DDS layout](https://learn.microsoft.com/en-us/windows/win32/direct3ddds/dds-file-layout-for-textures)).
Conversion PC→PS2 therefore = decode DXT/ARGB to RGBA, resize to
power-of-two ≤512, quantize to 16 or 256 colours, alpha rescale 255→128,
generate mips, GS-swizzle, CSM1-order the fmt8 palette, build TCDT entry
(copying a same-shape retail entry template for the unknown `+0x5C` upper
bytes). Lossy at the quantization step; a 256-colour PC skin → fmt4 is the
biggest quality drop, fmt8 (680 retail examples) is the safer target.

### Wii textures — `.tex` (Leeds), payload GX

Not standalone TPL files in this game, but the payload encoding is the Wii
GX family that TPL also carries: tiled (not scanline) formats I4/I8/IA4/IA8/
RGB565/RGB5A3/RGBA8, palettised C4/C8/C14X2 (16-bit TLUT entries), and CMPR
(DXT1-like 4×4 blocks in 8×8 tiles), big-endian
([TPL format](https://mkwiiki.org/wiki/TPL_(File_Format)),
[GX texture formats](https://reverseengineering.wiki/index.php/Format:GX_texture_formats_(GameCube_and_Wii))).
Conversion = untile/decode GX (CMPR is lossy like DXT1; C8 palette is
16-bit RGB5A3/RGB565, so colours expand to PS2 RGBA with alpha rescale),
then the same quantize/swizzle/TCDT path as PC. No Wii asset was downloaded
or used here; this is format-level only.

### Models — PS2 `MODELS.DFF` / `GLOBAL/*.DFF`, magic `PMLC` (disc evidence)

- Leeds relocatable container: header (magic, version 1, size, reloc offset
  ×2, reloc count), body of compacted structs with file-offset pointers,
  relocation table at end. Level `MODELS.DFF` is Z2HM-wrapped and holds a
  linked list of model chunks (A07_2T: 106 chunks, 5,398 relocs); global
  character files (e.g. `GLOBAL/DASY.DFF`, Danny asylum) are raw PMLC,
  single model, no chunk list, 242 relocs, 35 `Bip01*` bone-name strings
  (spine/clavicles/arms/fingers — skinned character data is in there).
- Geometry is PS2-native (VU/GS-oriented packed vertex data, Leeds
  `RslGeometry` has no platform-independent form), materials reference
  textures **by name** (e.g. `CJ_6_SHOOT`, `player_bodA`), bones/weights and
  LOD copies (`_L0` names) are embedded. Stage 5 proved append-only chunk
  grafting between levels (Desert Eagle) offline.
- PC `.mdl`: same Leeds family, D3D vertex format, little-endian. Wii
  `.mdl`/`.dff`: GX vertex format, **big-endian**. A true RW `.dff`
  (Manhunt 1/GTA: clump/frame-list/geometry-list/atomics, skin plugin
  `0x116`, HAnim `0x11E`) is a different format again and would need full
  geometry/bone/material translation, not a header swap.
- Open-source tooling: **BLeeds** Blender importer/exporter for Leeds
  `.mdl/.dff` models and `.chk/.xtx/.tex` textures, explicitly experimental
  ([BLeeds](https://@github.com/spicybung/BLeeds)); Manhunt Toolkit (MHT,
  MIT) covers MLS/IFP/GLG/INST, not models; Magic.TXD/librw/DragonFF are
  RW-format tools (Manhunt 1), not Leeds. Closed/community: MDL Editor 2.0
  (Wii/PSP/PS2/PC), Allen's 3ds Max MDL/IFP/COL script (PC MDL export,
  DFF import). None was downloaded or run here.

## (b) Texture prototype — Danny skin recolor (done, offline)

Source: `GLOBAL/DASY.TXD` (extent 718538, 27,003 B packed / 43,640 B raw,
3 textures). Target `player_bodA`: 256×256, fmt4, pitch 128, mip_count 1,
entry `0x9D0`, pixels `0xA40` (32,768 B, SHA-256 `368b5306…`), palette
`0x30` (64 B). Index histogram / mean RGB (62.3, 89.3, 69.4) / palette in
`results.json`. `player_hedA` (128×128 fmt4) also decoded + re-encoded
byte-identical, unchanged.

- Decode: unswizzle + linear palette → `player_bodA_before.png`
  (green jumpsuit, shoe, skin — recognisable; linear-order decode is
  scrambled, proving the swizzle).
- Recolor (original-authored): 9 green-dominant palette entries
  (1,3,6,7,8,9,10,13,15) remapped to crimson, skin/shoe/neutral entries
  untouched, indices unchanged → `player_bodA_after.png`.
- Re-encode: indices re-swizzled and spliced back **byte-identical to
  retail**; only the 64 B palette block changed (27 diff bytes, offsets
  52–110). In-place discipline: raw size unchanged 43,640 B, texture count
  3, every entry field/offset unchanged, reparse round-trip byte-identical.
- Output: `DASY_recolor.TXD` (Z2HM-packed 27,005 B, SHA-256
  `90488463bc62ef28aa2c1607cb6aefcfe227a11737a5069ccee2ca840a19315b`;
  raw SHA-256 `3cd585dd…`) + `DASY_recolor_unpacked.bin`. Packed size is
  +2 B vs retail (zlib stream), still inside the file's 28,672 B extent
  capacity, so an ISO splice needs only a directory size update.
- fmt8/mip evidence: `CJ_DESERTEAGLE` (A12, 128×128 fmt8, 5 mips,
  16,384+4,096+1,024+256+64 = 21,824 B) decoded with CSM1 palette →
  `CJ_DESERTEAGLE_decode_check.png`, re-encode byte-identical; Bag_head
  mip levels ≥16 wide re-encode byte-identical and track box-downscales
  (MAE 4.5/3.8 at 64/32), 8×8 level uncracked as noted.

## (c) Model round-trip + trivial edit (done, offline)

- `LEVELS/A07_2T/MODELS.DFF`: raw 2,331,672 B (SHA-256 `734e2d4e…`),
  106 chunks, 5,398 relocs — unmodified rebuild **byte-identical**;
  relocs sorted/unique, all pointers in range, list back-links OK.
- Rename test on a copy: first `CJ_6_SHOOT` material string →
  `CJ_6_SHOOX` (1 diff byte, same length/size, SHA-256 `4c05003e…`),
  reparse + all structural checks pass, rebuild byte-identical to the
  edited copy (`A07_MODELS_rename_test_unpacked.bin`). This would break
  texture lookup if installed — structural test only, do not install.
- `GLOBAL/DASY.DFF` (Danny): 165,120 B raw PMLC (SHA-256 `a309be94…`),
  rebuild byte-identical; rename test `Danny_Ingame-DAsy` →
  `Danny_Ingame-DAsx` (1 byte) likewise validates
  (`DASY_rename_test.DFF`).
- What full PC/Wii → PS2 model conversion requires: parse Leeds MDL
  (endianness), extract geometry (positions/normals/UVs/colours), triangle
  strips, material splits + texture names, skeleton (bone names/hierarchy/
  inverse-bind), skin weights, LODs; rebuild as PS2-native packed geometry
  inside a PMLC chunk with correct descriptor chain, reloc table and list
  splice (Stage 5 graft method covers the splice, not geometry authoring);
  matching TCDT textures under the exact material names; entity record
  (`ENTTDATA`) pointing at the model; collision (`COL`) and animation
  (`IFP`) bone-name compatibility. BLeeds is the open-source route to
  evaluate first; expect experimental-exporter fixups and a hardware test
  per model. Vertex-scale-style edits are only safe once the packed vertex
  layout of a chunk is mapped — not done here, rename test used instead.

## Risks / limits

1. Nothing here is hardware-tested. The recolor is the lowest-risk class
   (same size/offsets/count, palette bytes only, Z2HM repack of retail is
   byte-identical) but still needs Richard's test before claiming working.
2. 8-wide mip layout uncracked; `+0x5C` upper bytes and `GLOBAL.TXD`
   variant unexplained — copy retail entry templates, don't invent fields.
3. Palette limits are real: fmt4 skins have 16 colours total (Danny body
   uses 15); arbitrary PC/Wii artwork will band unless fmt8 is used, and
   fmt8 entries must be appended (Stage 5 method, extent relocation) if the
   target TXD has no fmt8 slot to reuse.
4. Alpha is 0–128; PC/Wii alpha must be rescaled or transparency breaks.
5. Model rename/graft structural validity ≠ engine acceptance (name
   lookups, descriptor terminators, bone/anim binding are semantic).

## Next build step (proposed, needs Richard's go + XMB/Cobra/Player-1 gates)

1. Splice `DASY_recolor.TXD` into a copy of the cumulative ISO in-place
   (extent 718538, directory size 27,003 → 27,005), verify diff is only
   that extent + directory record, stage on Neptune, hardware-test Danny's
   asylum outfit (crimson jumpsuit, head/shoes unchanged).
2. In parallel (offline): PNG → TCDT requantizer (fmt4/fmt8, mip generation
   stopping at 16, CSM1 palette, entry-template copy) validated by
   round-tripping retail textures; crack the 8×8 mip layout from retail
   blocks.
3. Models: evaluate BLeeds export of one retail PS2 chunk re-imported
   unchanged (geometry identity check) before any PC/Wii model is touched.

## Files in this folder

`report.md`, `prototype_skins_models.py`, `results.json`,
`player_bodA_before.png`, `player_bodA_after.png`, `player_hedA_before.png`,
`CJ_DESERTEAGLE_decode_check.png`, `DASY_recolor.TXD`,
`DASY_recolor_unpacked.bin`, `A07_MODELS_rename_test_unpacked.bin`,
`DASY_rename_test.DFF`.
