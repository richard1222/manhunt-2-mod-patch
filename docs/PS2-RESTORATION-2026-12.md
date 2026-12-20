# Manhunt 2 PS2 restoration + conversion audit (December 2026)

By Richard (Saber), built with Muse. Base game: Manhunt 2 USA PS2
(SLUS_216.13), the owner's own uncensored copy with god mode and infinite
ammo baked in (2026-12-18). Everything below was derived from that retail
disc or authored original. No leaked beta assets, no official SDKs, no
other authors' mod files were used. No game files are published in this
repo — only our own tools and documentation. You need your own copy of
the game to use any of this.

Status: the seven-stage cumulative build was installed and hash-verified
on the owner's PS3 (PS2ISO) on 2026-12-20. Later the same day: unlock-all
levels added (Stage 8), then the rating screen was removed at the owner's
direction (Stage 9, installed and hash-verified), an original playable
puppet variant was staged/installing (Stage 10), a Saber skin variant was
staged (Stage 11), and a Leo-puppet + Danny-Saber variant entered build.
Hardware test is PENDING for all of it. Nothing here is claimed working
until that test passes.

Agent index: [../llms.txt](../llms.txt) · [../AGENTS.md](../AGENTS.md) ·
[README.md](README.md) (docs index) · [../README.md](../README.md)

## How we got here

1. Deep dive (2026-12-19): GitHub, forums, old YouTube, archive.org,
   Steam forums, dead Manhunt fan sites. Findings: the dumpster
   environmental execution animations are still in the retail game; the
   PC mod that restores it is one tiny placement file, which proves the
   assets ship on disc. Decapitation on PSP/Wii is a switch that was
   turned off, not missing animation. The end-of-level rating system
   still tracks style points; only the display was cut. The vending
   machine execution animation is NOT on the retail disc. Innocent NPCs
   were planned; no kill-or-spare ending was ever built by anyone.
2. Audit of the owner's actual disc files confirmed each verdict above
   from the bytes, including a crash-asset check: the severed-head model
   is global and present in every level, so flipping the decapitation
   gate cannot crash from a missing head.
3. The scrapped intro puppet (Frisbee): only his dialogue script
   commands survive on the retail disc. No model, texture, or record.
   The model exists only in the leaked PSP prototype, so it is not
   restorable from retail data and we did not use it. An original
   authored puppet would be new-asset work.
4. Build order was set by the owner: decapitation first, custom NPC
   ending last, debug displays dropped, our own vending execution
   authored from scratch instead of taking the leaked animation.

## The seven stages (cumulative, each diff-audited)

Every stage preserves the uncensoring (execution colour-ramp filter
removed) and the god mode / infinite ammo cheats, verified by hash and
byte-diff against the previous stage. Parsers for each container format
were written by us and proven by byte-identical round-trip of the
unmodified retail file before any edit was made.

### Stage 1 — Decapitation everywhere
Head-severing only worked in two levels because of one branch
instruction in the ELF (SLUS_216.13, VA 0x228380) gating it there.
That one word is NOP'd. The execution data for wire, shovel, circular
saw, hedge trimmer, hacksaw, katana, and fire axe was already in the
retail files. Whole-ISO diff vs source: exactly one word.

### Stage 2 — Civvy, the innocent NPC
Safe House (A07_2T) still contains a commented-out civilian spawn in
its script, exact code intact. We wrote an MLS (script container)
parser, proved byte-identical round-trip on all 16 level scripts, then
activated the spawn exactly as written: Civvy appears in the cinema
section and runs for the exit. He is an innocent you can kill or let
escape — narrower than the PC restoration, and the seed of Stage 7.

### Stage 3 — Dumpster environmental execution
Four complete dumpster execution pairs exist in A07_2T, but placed in
an out-of-bounds street replica the level never visits. Placement is
the only edit: one pair was moved into the auditorium west aisle
(authored placement, retail rotation/parameters kept). 14 diff bytes,
position fields only. The animations are unfinished/buggy in retail,
per The Cutting Room Floor — that is expected, not a bug we introduced.

### Stage 4 — Rating screen (original page)
Score tracking is live in retail: the game computes grade/stars at
episode complete and writes the result to memory that nothing reads.
The display layout is gone, so we authored our own NEOMENU rating page
(episode rating badge, Final Score / Style Points / Time Bonus / Total /
Previous labels, continue link) reachable from the completed-save page.
Known limit: the actual numbers are not hooked up yet — the menu text
system is key-based with no dynamic widget, and faking numbers was
rejected. Hooking the real values is deferred work.

### Stage 5 — Desert Eagle in Safe House
The Desert Eagle is a full retail weapon in four levels. In Safe House,
the revolver level, the script has commented-out Desert Eagle hunter
arms — the leftover people had heard about — but no model or sounds in
that level. So this was a graft, not an uncomment: script constants
swapped revolver to Desert Eagle for the player and hunters, the weapon
record copied from another level of the same disc, the model chunk
appended to MODELS.DFF, the texture appended with a new TCDT texture
writer (proven byte-identical round-trip on 44 of 45 disc texture
archives first), and the enlarged files relocated into free tail space
on the disc with directory records re-pointed. Known limits: eagle
sounds temporarily use revolver sample slots; cutscene props still show
the revolver model.

### Stage 6 — Vending machine execution (authored original)
The retail disc has the sounds, camera data, and execution names, but
not the animation. We authored our own execution instead of taking the
leaked one: original animation work in the game's own formats, placed
in the Safe House auditorium. This is a recreation in the spirit of the
cut content, not the cut content itself.

### Stage 7 — Mercy ending (original)
Rockstar planned innocent NPCs with a kill-or-spare branch and never
built the ending. We built our own: innocents in Safe House and Red
Light, kills vs spares counted, two outcomes at the final level with
original epilogue text. Known limit: the counter is session-scope and
resets if you reload a save, so v1 is a fresh-playthrough feature.
As far as our deep dive found, innocent NPCs had been restored on PC
before, but nobody had done this on PS2.

### Stage 8 — Unlock all levels
Scene Selection already exists in the front-end; its gate function
(ELF VA 0x2AC6A0) returns a per-episode completed byte. Three words at
the function entry force return 1, so all 16 episodes are selectable on
any profile. Save data untouched. Diff: 10 bytes.

### Stage 9 — Rating screen removed
Owner direction: "You can take out the rating system. I think that's
causing an issue." Stage 4's rating page and link removed from NEOMENU;
the Mercy innocent-ending page re-hosted on the completed-save page so
the ending stays reachable. Installed and hash-verified 2026-12-20
(SHA-256 f0e743c48044a3418af47a0f5bfbfe3157be462bbc1b8ab99d29d5c0761174e0).
Bisect order: rating out first; if it still fails, the Mercy/civilian
ending comes out next — not before a reported failure.

### Stage 10 — Original playable puppet (Danny)
Frisbee, Danny's original puppet personality before Leo, survives on
retail only as dialogue script commands; his model exists only in a
leaked prototype and was not used. Instead: original-authored puppet
textures (painted wooden face, hinged-jaw seams, pinstripe suit,
bowtie, jointed hands) on Danny's model/skeleton/animations, all 24
player body/head textures across every outfit and level copy.
Executions unchanged. Cumulative on Stage 9. Staged/installing;
hardware test pending.

### Stage 11 — Saber skin variant (Danny)
Original-authored textures matching the owner's Fate/stay night Saber
reference (blue dress, silver armor, blonde bun/braid, ahoge) on
Danny, all outfits. No ripped assets; a true model swap was assessed
possible-with-limits and unproven (see convert-audit/skins-models.md).
Staged, not installed; hardware test pending. A Leo-as-puppet +
Danny-as-Saber variant is in build.

## Install and test status

Installed 2026-12-20 to the owner's PS3 PS2ISO folder: XMB and Cobra
verified before and after, previous ISO backed up, temp-name upload,
download-back SHA-256 exact match, on-console spot checks passed.
Final cumulative ISO SHA-256:
5e4eb29cf21ff39048ac6921dbde518196d6daec1fd2f025e46208e58e80f09f
Hardware test pending: Safe House first (Civvy, dumpster and vending in
the auditorium, Desert Eagle instead of revolver), decapitation outside
the two original levels, Scene Selection all 16 episodes selectable,
finish an episode (no rating page after Stage 9; Mercy link on the
completed-save page), fresh playthrough for the Mercy ending.
Release decisions wait on that test.

## Conversion audit (2026-12-20)

Question: can the PC/Wii stuff that does not convert directly be made
to work on PS2? Full lane reports are in docs/convert-audit/.

Platforms: Manhunt 2 released on exactly four — PS2, PSP, Wii (2007,
M-rated censored), Windows PC (2009, AO uncut, since pulled). No PS3,
PS4/PS5, Xbox, or Switch release exists.

SDKs: the official Wii/PSP/PS2 SDKs are proprietary/leaked and were
not fetched. Open equivalents: devkitPro devkitPPC + libogc (Wii),
pspdev PSPSDK (PSP), ps2dev PS2SDK + gsKit (PS2). No SDK unlocks the
game — it is closed-source on all four. Open SDKs provide compilers and
hardware documentation for writing converters; game-format knowledge
comes from reverse engineering.

Comparison: same logical Leeds-engine formats everywhere (MLS scripts,
GLG, INST, IFP, GXT, INI, model/texture families), four physical
encodings. Wii is big-endian PowerPC, the odd one out. PSP and PS2 are
both MIPS little-endian but code and addresses do not interchange. PC
is x86. Textures: Wii GX tiled, PSP GE swizzled CLUT, PS2 GS paletted
TCDT (proven on this disc), PC DXT-family. Movies: PS2 PSS MPEG-2,
PSP PMF, PC Bink, Wii unverified. Patching: Wii Gecko codes, PSP
plugins, PS2 ELF patches, PC DLL plugins.

Betas (public documentation only, nothing downloaded): PSP 0.01
(February 2007) is earliest, Frisbee puppet still present. The May 2007
PS2 build is the AO cut; retail kept that code gated, which is how this
restoration re-derived it from retail. No Wii beta is publicly
documented. PC 2009 is an AO reference but not identical to May 2007.

The four categories:

1. Skins/models in PC format — skins POSSIBLE, proven offline: all 45
   disc texture archives surveyed, 44 rebuild byte-identical, 5,704
   textures. Danny's body texture was decoded, given an original
   crimson recolor (27-byte palette diff), and spliced back with
   byte-identical reparse. An author's original skin art converts the
   same way. Models POSSIBLE-WITH-LIMITS: geometry, bones, weights,
   and materials must be rebuilt PS2-native (the Desert Eagle graft is
   the template; a skinned character is far bigger and unproven).
   Beta/retail-ripped art is out of scope.
2. Cutscene swaps — FEASIBLE, prototype done. The disc has 24 PSS
   movies (55% of the disc), FMV episode bookends only. Swapping two
   retail cutscenes is a 20-byte directory change. An original test
   clip was re-encoded to PSS with our own muxer (tools/ps2-restoration/
   pss_mux.py) and decodes clean; whether the PS3 emulator accepts it
   is a hardware question. PC Bink movies need a full transcode chain,
   never a file swap.
3. PC plugins — MIXED. Runtime plugin loading (ASI/ModLoader) is
   impossible on retail PS2/emulator; the equivalent is baking features
   into the ISO, which is this project's whole pipeline. Camera-shake
   off is feasible now via INI. FOV is plausible via an INI value the
   ELF recognises, units unproven. 60fps is plausible, not proven, and
   the biggest risk: it gets hunted in an emulator first, never
   blind-patched on hardware. First-person is an INI approximation at
   best. Firearm execution tiers are blocked on beta assets.
4. Nostalgia Modpack wholesale — NOT copied. It was feature-mapped
   instead (39 features from the public list). Headlines are already
   done or native on PS2; most restorations need beta assets (out) or
   are PC-only (out). The re-authorable remainder: custom weapon
   placement, Red Light dumpster/vending, execution cameras, extended
   credits, harder AI, authored blood retextures. Innocent civilians,
   the rating screen, the Mercy ending, and the Desert Eagle are not in
   Nostalgia's public list at all.

Wii mods on PS2: yes for re-authoring, no for drop-in. No Wii bytes
load or run on PS2. Original texture art converts (decode, quantize,
TCDT splice — writer proven). Scripts are the most portable: concepts
transfer, big-endian bytecode does not, rebuild with the PS2 MLS
parser. Gecko codes get reimplemented per-feature as MIPS ELF patches,
the same pattern as the decapitation flip. Models and movies are
rebuild/re-encode projects.

## Boundaries

- No leaked beta/prototype assets, ever. If it only exists in a leak,
  it stays out or gets authored original.
- No official/proprietary SDKs. Open-source toolchains only.
- No other authors' mod files copied. Community documentation informed
  concepts; code and assets here are ours or from the owner's retail
  disc. Where a concept came from community work, it is credited below.
- No game files in this repo: no ISOs, no extracted retail textures,
  models, movies, or scripts. Tools and docs only.
- Nothing is claimed working before a hardware test. Built, installed,
  and hash-verified are the strongest claims made until then.

## Credits

- Sor3nt — Manhunt Toolkit (MHT) and format documentation; used as a
  reference/tool only, no code copied. Note MHT unpack crashes on this
  PS2 MLS, which is why our own parsers exist.
- ermaccer — PSP censorship patch concept; the decapitation-gate idea
  traces through community documentation of that work.
- Van / Sor3nt — dumpster and vending placement concepts on PC; ours
  were re-derived from the retail disc.
- DeBuGWoLf — filter-removal concept on PC (this build was already
  uncensored).
- The Cutting Room Floor and Manhunt wiki contributors — cut-content
  documentation that guided the audit.
- ps2dev, devkitPro, pspdev — open SDKs and hardware documentation.
- WhoIsPrice — Nostalgia Modpack public feature list (mapped, not used).

## Next steps

1. Hardware-test the installed seven-stage build. It gates everything.
2. Danny recolor skin splice test + PNG-to-TCDT requantizer.
3. Custom PSS test-pattern clip in place (proves the muxer on hardware).
4. Camera-shake-off INI, skip-legal, custom weapon placement.
5. Red Light dumpster/vending, execution cameras, credits page,
   harder AI.
6. FOV trace and 60fps hunt in an emulator; verdict before any bake.
7. Model conversion evaluation via open Leeds tooling.
Deferred: true first-person, firearm tiers (beta assets), novelty
weapons, compiled code-cave features.

## Tools in this update

tools/ps2-restoration/ contains our stage build scripts (decapitation,
Civvy, dumpster, rating, Desert Eagle, vending, Mercy ending) and the
cutscene prototypes (pss_mux.py, swap_prototype.py). They operate on
your own copy of the game; paths at the top of each script need
adjusting to your setup. Install scripts are deliberately not published
(they contain home-network details).

## Official open-source GitHub sources (verified 2026-12-20)

These are the legal open-source equivalents used for this work. The
official Sony (PS2/PSP) and Nintendo (Wii) SDKs are proprietary and are
not publicly or officially available; leaked copies are not linked or
used here, regardless of where they circulate.

- PS2: [ps2dev/ps2sdk](https://github.com/ps2dev/ps2sdk),
  [ps2dev/gsKit](https://github.com/ps2dev/gsKit),
  [ps2dev/ps2toolchain](https://github.com/ps2dev/ps2toolchain)
- PSP: [pspdev/pspsdk](https://github.com/pspdev/pspsdk)
- Wii: [devkitPro/libogc](https://github.com/devkitPro/libogc)
  (devkitPPC toolchain via devkitPro)


## Stages 12-14 (2026-12-20)

### Stage 12 - dirty hobo Leo puppet + Danny Saber (installed)
Original art only (nasty_puppet_art.py): cracked/chipped painted wood,
hollow black eyes, ear-to-ear grin, stained patched hobo clothes, rope
belt, dirt/grime/blood. All 26 Leo textures repainted; Danny Saber
textures unchanged from Stage 11. Installed hash-verified on PS3.
SHA-256 `436e927f154daffb0683e1ea6c277a19b38cf386fd39c70648ded3517b1432a3`

### Stage 13 - custom intro movie swap (HARDWARE-CONFIRMED 2026-12-20)
Boot intro `/MOVIES/STINGER.PSS` (8.575 s slot, 8,112,128 B capacity)
replaced in place with a custom PSS: MPEG-2 720x480 SAR 8:9, 30000/1001,
6 Mbit/s, 16:9 source letterboxed, PCM s16le 48 kHz stereo in Sony
SShd/SSbd private stream, trimmed to exact retail duration (257 frames).
Tools: `tools/ps2-restoration/pss_mux_general.py`,
`tools/ps2-restoration/stage13_build_intro.py`. No copyrighted clip in
this repo - bring your own.
Richard hardware-confirmed on his PS3 (PS2 netemu) 2026-12-20: custom
intro played, game loaded. First documented custom intro swap on PS3's
PS2 emulator (previously documented in PCSX2); "first documented", not
absolute first ever.
SHA-256 `322a3e8473a8d4d59f0a372394183788111e624d209834882eb1207a974ec4f7`

### Stage 14 - built/staged, NOT installed, test pending
Red Light dumpster + vending environmental executions, camera-shake-off,
skip-legal screens, credits page, wider TVP execution cameras. Harder AI
and weapon placement deliberately excluded. Known limit: Red Light
dumpster prop reads as a wooden box (real model chunk would not graft).
SHA-256 `c81a16db7629ea6190d05140aeda577d37c3968fe65ec3a1477388785ea2ddf6`
