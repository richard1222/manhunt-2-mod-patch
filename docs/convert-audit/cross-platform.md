# Manhunt 2 cross-platform comparison — Wii vs PSP vs PS2 vs PC (2026-12-20)

Documentation-only. No official/leaked SDK fetched, no beta/mod file downloaded.
Retail PS2 reference: Richard's disc + ledger `~/workspace/manhunt2-restore-20261219/README.md`
+ sibling `cutscenes/iso_listing.txt` (524 files: 24 PSS, 45 TXD, 23 DFF, 16 MLS,
16 IFP, 37 BNK, 32 AFS, 3 ADX, 98 INI, SLUS_216.13) and `plugins-sdk/elf_probe.txt`.
Unverified = public docs thin/conflicting; do not treat as proven.

## 0. Every confirmed retail platform — there are exactly four

| Platform | Release | Studio | Notes |
|---|---|---|---|
| PlayStation 2 | NA 29 Oct 2007, EU 31 Oct 2008 | Rockstar London | M-rated censored console cut |
| PlayStation Portable | NA 29 Oct 2007, EU 31 Oct 2008 | Rockstar Leeds | M-rated; samurai sword/katana, flashlight, bottle |
| Wii | NA 29 Oct 2007, EU 31 Oct 2008 | Rockstar Toronto | M-rated; motion QTEs, tutorial, mace (Wii-only), razor + whisky bottle (Wii/PC) |
| Microsoft Windows | NA 6 Nov 2009, Direct2Drive (later GamersGate), since pulled | Rockstar London | AO uncut, scoring retained, mouse QTEs |

No other retail release found: **no PS3, PS4/PS5 PS2-Classics, Xbox/Xbox 360/One,
Switch, Steam/GOG/PS Store re-release of Manhunt 2.** The PS4 PS2-Classic and Xbox
back-compat title is *Manhunt 1* (2016), commonly confused with 2. PSDevWiki lists
Manhunt 2 only as a user-tested PS2-Classics-emulator compatibility entry (PAL
"Major Issues", frame-rate drops) — that is homebrew emulation of the PS2 disc image,
not a Sony release. Modding implication: if it ever ran on PS3/PS4 it would be the
**PS2 build inside an emulator wrapper** — same SLUS_216.13 ELF, same formats,
no new SDK/format column; Richard's PS3 route (PS2ISO/netemu) is exactly that class.
An Xbox version was reportedly planned/finished circa 2006 and cancelled — never
released, no retail column, no beta documentation relied on here.
Engine: RenderWare on all four.

## 1. Four-way table

| Axis | Wii | PSP | PS2 (proven local) | PC (Windows) |
|---|---|---|---|---|
| CPU / arch / endian | Broadway PPC 750CL, 729 MHz, **big-endian**; Starlet ARM I/O | Allegrex MIPS32 4K + VFPU, 222–333 MHz, **little-endian** | Emotion Engine R5900 MIPS III 64-bit + VU0/VU1, **little-endian**; IOP R3000 | x86 (Pentium 4-era min), **little-endian** |
| GPU | Hollywood, GX fixed-function TEV, 24 MB MEM1 + 64 MB MEM2, 3 MB EFB/texture cache | GE, fixed-function GU, 2 MB eDRAM, 480×272 | Graphics Synthesizer, 4 MB eDRAM, no shaders, paletted textures native | DirectX-era GPU, programmable-ish, DDS/DXT norm |
| MH2 textures | TXD/TEX-family archive, GX formats inside (I4/I8/IA/RGB565/RGBA8/CMPR = DXT1-like, tiled/swizzled GX layout) — editor has Wii mode; exact MH2 per-texture format mix **unverified** | TXD-family, GE CLUT paletted (4/8-bit) + swizzled tiles; editor has PSP mode | **TEXPS2.TXD, TCDT chunks, fmt4/fmt8 paletted + palette + mips** (ledger round-trip proven, 44/45 TXDs) | **TEX** archive (not TXD), mipmaps supported in editor; DXT/DDS-style compression likely, exact codec **unverified** |
| MH2 models | MDL/DFF-family; MDL Editor claims Wii support; big-endian variant **unverified** internally | MDL/DFF-family; MDL Editor claims PSP support | **MODELS.DFF, PMLC chunks in Z2HM container**, append-graft proven (Desert Eagle, stage 5) | MDL/DFF-family; MDL Editor + 3ds Max MDL/IFP/COL importer claim PC support |
| Level geometry | BSP-family, BE (**unverified** detail) | BSP-family (**unverified**) | SCENE1/2/3.BSP + COL.COL + MAT.BIN + MAPAI.GRF per level | BSP; a public PS2→PC BSP converter exists (beta+retail), proving geometry is convertible, not identical |
| Movies | **Unverified MH2-specific.** Bink Video + CRI middleware credited for the game generally; THP is the usual Wii format but **not confirmed for MH2 — do not assume THP** | PMF (PSP Movie Format, H.264/ATRAC in PSMF) per Manhunt Wiki file list | **24× .PSS** in /MOVIES (MPEG-2 video, IPU-decodable, 720×480 sibling ffprobe) + SUBS/*.GXT | **Unverified MH2-specific**; Bink (.bik) is the credited middleware and the Manhunt 1 PC norm — likely, not proven here. WMV not evidenced |
| Script | MLS level script, BE bytecode variant (MHT claims Wii) | MLS, LE (MHT claims PSP) | **MLS bytecode + embedded SRCE source**, own-parser round-trip byte-identical all 16 levels; natives e.g. SetMaxScoreForLevel=857 | MLS, LE (MHT claims PC; Nexus mods modify PC .mls) |
| Containers / data | GLG, INST, IFP, GXT (BE, 12-char keys), INI/TXT — MHT claims all | GLG/INST/IFP, GXT (LE, 8-char keys), FAS audio | **ENTINST.BIN / ENTTDATA.INI, NEOMENU.TXT, GAME.GXT/SCC, LVLSETUP.INI, WEAPONS.INI, IFP anims, LSD lipsync, FXB** | GLG, LSD, FXB, Context_map.bin, GXT (LE, 12-char keys), INI |
| Audio | DSP ADPCM; FSB3.1 with DSP mini-header documented by vgmstream for MH2 Wii (FMOD bank, Nintendo codec) | FAS + BNK (PS2-ADPCM-like VAS in AFS per vgmstream notes) | **ADX music (CRI), AFS speech/ambient archives (nested AFS→AHX/MP2), BNK+INI SFX banks, CRI_ADXI.IRX** | FSB + FEV (FMOD Ex banks/events), .snd |
| Executable | main.dol, PPC BE, inside signed/encrypted Wii disc partitions (Trucha/Riivolution to replace files) | EBOOT.BIN PRX/ELF MIPS LE in UMD ISO, signed retail; CFW plugins | **SLUS_216.13 ELF MIPS LE**, 3,703,880 B, 1 PT_LOAD VA 0x100000; IRX IOP modules | Manhunt2.exe x86 PE + DLL/ASI-style plugins (ermaccer PluginMH2, DebugMenu) |
| Code patching | Gecko/Ocarina codes (WiiRD, Gecko OS), Riivolution XML file replacement + memory patches; addresses PPC/BE | PRX seplugins (ermaccer CensorshipPatch, ULUS10280/ULES00756), CWCheat codes, ISO INI edits | ELF word patches + code caves (ledger decap NOP, god/ammo), PNACH/Action Replay historically, INI edits baked into ISO | ASI/DLL injection, exe patching, loose-file override in install folders |

Key pattern: **same game, same logical formats (MLS/GLG/INST/IFP/GXT/INI/MDL/TXD-family),
four physical encodings.** Wii is the odd one out on endianness alone; PSP/PS2/PC are
all little-endian but differ in GPU texture encoding, audio codec, and executable ISA
(PSP vs PS2 share MIPS family but different CPUs, calling conventions, and addresses —
code is not interchangeable even there).

## 2. SDK comparison — official vs open

| Platform | Official SDK (proprietary — NOT fetched) | Open equivalent | What open gives you |
|---|---|---|---|
| Wii | Nintendo Revolution (RVL) SDK, licensed devkit, CodeWarrior PPC | **devkitPro: devkitPPC (GCC powerpc-eabi) + libogc** | C/C++ compiler, GX graphics, Wiimote, audio, IOS/file access, DOL homebrew; format docs via Wiibrew |
| PSP | Sony PSP SDK / ProDG, licensed | **pspdev: PSPSDK + psp-gcc (mipsallegrex)** | C/C++, GU graphics, PRX module system, EBOOT.PBP packaging (prxgen/mksfo/pack-pbp) — exactly how ermaccer-style plugins are built |
| PS2 | Sony PS2 SDK (EE/IOP compilers, licensed) | **ps2dev: PS2SDK + mips64r5900el-ps2-elf-gcc + gsKit** | EE C/C++, GS graphics, IOP/IRX, pad/memcard/CDVD libraries |
| PC | Visual Studio + DirectX SDK (ordinary commercial) | MinGW/MSVC, any x86 toolchain | Full native development; ASI/DLL plugin pattern |

Relevance to MH2 modding, honestly: **the SDKs do not unlock the game.** MH2 is closed
RenderWare code on every platform; no SDK, official or open, contains its source,
its MLS native table, or its PMLC/TCDT writers. What open SDKs actually give:
(1) a compiler for the right ISA if you write a plugin/loader/homebrew tool
(PSP PRX, Wii DOL, PS2 ELF/IRX); (2) hardware documentation (GX texture tiling,
GE swizzle, GS CLUT) needed to write converters; (3) assemblers/disassemblers
for patching. Everything game-specific still comes from reverse engineering —
Sor3nt's Manhunt Toolkit (MHT, PHP, MIT; claimed PC/PS2/PSP/Wii for
MLS/IFP/GLG/INST), MDL Editor (claimed all four), TEX/TXD Editor (PS2/PSP/Wii
switching + PC mips), GXT tools (Wii = PC format but big-endian). Note the ledger
caveat: MHT unpack crashes on Richard's PS2 MLS under PHP 8.3 — claimed support
≠ proven support; own parsers with byte-identical round-trip are the standard here.

## 3. Beta / prototype comparison (public documentation only)

| Build | Documented publicly | What retail kept / lost |
|---|---|---|
| PSP Prototype 0.01, 4–5 Feb 2007 (ULET-00726) | Earliest known, closest to Rockstar Vienna cut; real-time cutscenes (buggy), low-quality audio, heavy Manhunt 1 reuse, Frisbee/puppet model+textures, Leo cutscene model with modeled eyes/mouth, broken flashback textures | Retail PSP: prerendered PMF cutscenes, Frisbee model gone (ledger: retail PS2 has only FrisbeeSpeech* script, no model), Vienna content largely replaced |
| PS2 beta, 9–10 May 2007 (SCEE leak, Sep 2007) | Pre-censorship AO cut: unfiltered executions, scoring/rating, different TITLE.PSS Rockstar intro (muted in-game), Manhunt/GTA III pickup sounds, decapitation unrestricted | Retail PS2: execution colour-ramp/blur/shake/fade filters, scoring display removed (ledger stage 4: tracking code live, display dead), decap gated to A11/A04-health-check (ledger stage 1 gate VA 0x228380), pickup sound changed. This is the build Richard's restoration re-derives from retail data — not from beta assets |
| PSP May 2007 build | Referenced in tasking; public documentation found is thin vs 0.01 and the PS2 May build — **unverified as a distinct documented build here**; do not cite specifics | — |
| Wii beta | **No publicly documented leaked Wii beta build found.** Wii differences are retail-documented only: mace/razor/whisky bottle, tutorial, extra dialogue/hunters, manhole execution in Ghosts, motion QTEs | Retail Wii kept the decap/head-explosion code but gated/censored like PS2/PSP — the Wii AO Edition mod re-enables it in retail files, crediting ermaccer's PSP patch for understanding what to edit |
| PC (2009) | Not a beta, but the AO reference: uncut executions + scoring retained, razor/whisky bottle + katana, mouse QTEs | Closest retail to the pre-censorship cut; still not identical to May 2007 PS2 (dialogue/audio files differ per Wii AO author) |

Cross-platform retail retention summary: the censorship was mostly **gating, not
deletion** — filters are INI values (EXECUTION_COLRAMP_*), decap/head-smash code
survives on PS2/PSP/Wii and was re-enabled independently on each (PS2 ledger NOP,
PSP ermaccer PRX: ramps off, decap + head-smash in melee and executions, blood
pools persist; Wii AO Edition: same list via Riivolution). Scoring survived as
dead display code on PS2 and live on PC. Content genuinely absent from a retail
platform (Frisbee model, katana on Wii, mace off Wii) cannot be "unlocked" there.

## 4. Wii mod → PS2 verdict, per type

Richard's "there should be a way" — **yes for data/art re-authoring, no for drop-in.**
A Wii mod is a bundle of BE PPC patches + GX-encoded assets + BE script/data.
None of those bytes run or load on PS2. Each layer has its own path:

| Wii mod component | Verdict | Conversion path / blocker |
|---|---|---|
| Texture / skin (author's original art) | **Possible** | Decode GX (CMPR/RGBA/paletted, un-tile) → PNG → quantize to PS2 fmt8/fmt4 palette + mips → splice into TEXPS2.TXD TCDT (writer proven, stage 5). Watch PS2 resolution/VRAM budget; CMPR artifacts carry over. **Beta-ripped or retail-ripped Wii textures: out** — only author's own original art converts cleanly |
| Model (MDL/DFF) | **Possible, real work** | Geometry/UVs/bones/materials must be re-exported (MDL Editor / 3ds Max importer claims both platforms) and rebuilt as PS2 PMLC chunk in MODELS.DFF + ENTTDATA record + TXD textures — the Desert Eagle graft is the proven template for a weapon; a skinned character with bones/weights/IFP anims is a much bigger job, unproven here. Wii-exclusive weapons (mace) also need MLS/WEAPTD/execution data authored, not just the mesh |
| Script / data edits (MLS, INI, GLG, INST, GXT) | **Most portable layer** | Concepts and SRCE source transfer; bytecode does not — BE vs LE, native IDs/offsets must be re-checked, rebuild with PS2 MLS parser (round-trip proven). INI/TXT edits (LVLSETUP, NEOMENU) transfer almost verbatim. GXT: re-encode LE, 8-char keys vs Wii 12 |
| Code patches / Gecko codes | **Reimplement, never transfer** | Gecko code = PPC BE memory writes at Wii addresses. PS2 needs the same *logic* found in SLUS_216.13 MIPS and patched as ELF words/caves (decap NOP is the example: same gate concept, found independently). Effort = full RE per feature; ermaccer PSP→Wii AO port proves the concept-transfer pattern, and its author still had to find every Wii edit himself |
| Movies | **Blocked / re-encode only** | Wii movie format itself unverified (Bink?); PS2 needs MPEG-2 PSS for IPU. Even with a decode, re-encoding to PSS at 720×480 with correct stream layout is its own project (sibling cutscenes audit); subtitles GXT re-encode LE |
| Audio | **Re-encode only** | Wii DSP/FSB → decode WAV → PS2 ADX/AFS/BNK banks with INI sample tables; sample-slot counts fixed (ledger WEAPONS.INI NUM_SOUNDS=48) so new sounds displace or alias existing slots. Wii AO author explicitly deferred PC→Wii audio import as "very different, a lot of work" — same wall in reverse |
| Riivolution XML / file replacement list | **Useful as a manifest only** | Tells you *which* files/logic the mod touches — a map for re-authoring on PS2, not an installer |

Bottom line: a Wii mod converts to PS2 the way a song converts between instruments —
same composition, every part re-played. Skins and script/data ideas are cheap;
models are medium; code features are full reverse-engineering per feature;
movies/audio are re-encode projects. Anything sourced from beta assets stays out
regardless of platform.

## Sources (public)
- https://en.wikipedia.org/wiki/Manhunt_2 — platforms, studios, dates, RenderWare
- https://www.rockstargames.com/games/Manhunt2 — PC/Wii/PS2/PSP list
- https://gta-top.com/en/manhunt — no MH2 re-release; MH1 PS4/Xbox distinction; PC pulled
- https://www.psdevwiki.com/ps4/index.php?title=PS2_Classics_Emulator_Compatibility_List&oldid=277631 — MH2 emulator-only entry, not official
- https://www.mobygames.com/game/34341/manhunt-2/ — Bink/CRI middleware, Wii exclusives
- https://manhuntgame.fandom.com/wiki/Removed_and_Changed_Content_in_Manhunt_2 — PS2 May 2007 + PSP 0.01 documentation, Frisbee, weapon exclusives (fan wiki, under construction — corroborate before citing specifics)
- https://manhuntgame.fandom.com/wiki/TXD — TEX vs TXD, per-platform file lists (PC FSB/FEV/GLG, PS2 ADX/BNK, PSP FAS/PMF, Wii DSP)
- https://libertycity.net/files/manhunt-2/programs/various-programs/ — MHT/MDL Editor/TEX-TXD Editor/PS2→PC BSP converter claimed platforms
- http://github.com:443/santiago046/mh2-gxttool + https://github-wiki-see.page/m/santiago046/manhunt2-translation-resources/wiki/GXT-File-Format — GXT endian/key-length per platform
- https://github.com/ermaccer/Manhunt2.CensorshipPatch — PSP PRX changes list
- https://github.com/ConnorrrGaming/Manhunt_2_AO_Edition_For_Wii — Wii decap/filter restoration, Riivolution, audio-import difficulty
- https://github.com/ermaccer/Manhunt2.PluginMH2 — PC ASI/DLL plugin pattern
- https://www.theregister.com/on-prem/2007/10/22/manhunt-2-leaked-by-sony-europe-employee/275046 + https://www.gamespot.com/articles/unedited-manhunt-2-leaked-by-scee-employee/1100-6235422/ — PS2 beta leak provenance
- https://wiki.freepascal.org/Wii + https://blog.allpurposem.at/tag:gcn — Broadway/Hollywood/GX/TPL/CMPR, libogc
- https://www.psdevwiki.com/psp/Allegrex + https://reverseengineering.wiki/index.php/Platform:PlayStation_Portable — Allegrex LE, PRX/EBOOT, PSPSDK
- https://de4th.dev/jazz2/docs/consoles.html — devkitPPC+libogc / pspdev / ps2dev toolchains side by side
- https://hcs64.com/mboard/forumlong.php?showthread=62578 — PS2 AFS→AHX speech structure
- Local: ledger README (stages 1–7), cutscenes/iso_listing.txt, plugins-sdk/elf_probe.txt
