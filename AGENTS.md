# AGENTS.md — instructions for agents working in this repo

Owner: Richard (Saber). Game: Manhunt 2 USA PS2, SLUS_216.13.
This repo contains tools and documentation only. No game files.

## Read order

1. `llms.txt` — machine-readable index of everything.
2. `README.md` top section — status table and repository map. The
   original patch-layer documentation is preserved below it verbatim.
3. `docs/CURRENT-STATE-2026-12-21.md` — current honest status (Stage 70
   PS3-confirmed by Richard 2026-12-21, known flaws listed). The 2026-12-20 page is history.
4. `docs/PS2-RESTORATION-2026-12.md` — December 2026 restoration:
   seven stages, unlock-all, Stage 9 rating removal, puppet/Saber
   variants, boundaries, credits.
5. `docs/convert-audit/` — five lane reports before proposing any
   cross-platform conversion. Verdicts there are evidence-based;
   do not re-litigate without new evidence.
6. `CUTCONTENT_*.md` — earlier cut-content field notes.

## Status honesty (critical)

- "Built", "staged", "installed", "hash-verified" are offline/console
  byte claims. "Working/fixed" requires the owner's hardware test.
- As of 2026-12-21 evening: Stage 70 installed hash-verified on PS3,
  Richard confirmed it works fine. New no-armor Quaternius CC0 Saber
  body, head/face fix, bonus levels removed. Known flaws: chin
  long/pointy, hands dark blue, legs blue tights, second-load crash.
  Safe House cutscene face root cause was flattened head vertices;
  repaired exact copies render a face, but the cutscene camera never
  clearly shows it — proof is the exact-copy render. Leo gun-in-hand /
  Tommy firing unproven. Desert Eagle dropped. Secret levels are
  retail-donor recreations, staged. Intro audio redo staged/unproven.
  Real-time error logger (Manhunt 2 + GTA San Andreas) in progress —
  do not claim it built/tested/published until verified.
- Hardware-confirmed items are only: red-filter removal, level list,
  unlock-all, custom intro playing/loading on PS3 netemu.
- Mercy stays unless the owner's test shows it is an issue.

## Build rules

- Python 3, zero dependencies. Scripts operate on the owner's own
  retail ISO; paths at the top of each script are per-machine.
- Round-trip gate: any new container parser (MLS, ENTINST, NEOMENU,
  PMLC, TCDT/TXD, PSS) must rebuild the unmodified retail file
  byte-identically before it may edit anything.
- Cumulative stages: each stage builds on the previous ISO and must
  diff-audit clean — only intended extents change; uncensoring and
  cheats verified preserved every stage.
- Extent discipline: the disc is sector-packed. Relocate into free
  tail gap and re-point ISO9660 directory records; never shift
  existing extents. Note UDF bridge staleness as a risk.
- Install discipline (hardware): confirm console at XMB, Cobra on,
  controller Player 1 before writing. Back up the live file, upload
  to a temp name, download-back SHA-256 verify, then rename over the
  live name. If the live hash is unexpected, stop.
- Install scripts with home-network details are never published.

## Boundaries (non-negotiable)

- No leaked beta/prototype assets or design copies. Frisbee the puppet
  exists only in a leaked PSP prototype; the playable puppet here is
  original-authored. Same rule produced the authored vending
  execution and Mercy ending.
- No official/proprietary SDKs (Sony PS2/PSP, Nintendo Wii), however
  obtained. Open equivalents: ps2dev PS2SDK/gsKit, pspdev PSPSDK,
  devkitPro devkitPPC/libogc.
- No copying other authors' mods wholesale (e.g. Nostalgia Modpack,
  PC plugins). Re-author features from the retail disc; credit
  concepts (see restoration doc credits).
- No ISOs, extracted retail assets, keys, or personal/network details
  in commits. Plain readable text only; no base64 in docs.

## Stage map

| Stage | Script | Change |
|-------|--------|--------|
| 1 | stage1_build_decap.py | ELF branch NOP: decapitation in all levels |
| 2 | stage2_build_civvy.py | Commented Civvy spawn re-enabled (Safe House) |
| 3 | stage3_build_dumpster.py | Dumpster EnvExec pair moved to auditorium |
| 4 | stage4_build_rating.py | Authored rating page (removed in Stage 9) |
| 5 | stage5_build_deagle.py | Desert Eagle graft (HISTORY — dropped 2026-12-20) |
| 6 | stage6_build_vending.py | Authored vending execution |
| 7 | stage7_build_ending.py | Authored Mercy kill/spare ending |
| 8 | (ledger only) | Unlock-all: scene gate forced return 1 |
| 9 | (ledger only) | Rating page removed, Mercy page re-hosted |
| 10 | (ledger only) | Original puppet textures on Danny, all outfits |
| 11 | (ledger only) | Saber skin textures on Danny, all outfits |

## Test checklist (owner hardware test)

Player 1, Cobra on, launch from PS2ISO. Safe House first: Civvy,
dumpster + vending in auditorium. (Desert Eagle dropped — do not test for it.)
Decapitation outside the two original levels. Scene Selection: all
16 episodes selectable, load a late episode. Finish an episode: no
rating page; Mercy link on completed-save page. Fresh playthrough
for Mercy ending (counter resets on save reload). Record exact
verdicts per feature; do not generalize one pass to all stages.
