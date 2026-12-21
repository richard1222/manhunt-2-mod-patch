# v2.1 — Manhunt 2 PS2 Restoration status + tools update (2026-12-21)

**Download:** `manhunt2-ps2-restoration-v2.1-tools.zip` — build tools,
scripts, docs and hashes only. **No ISO, no game files, no copyrighted
video/audio, no leaked assets are included.** You need your own retail
Manhunt 2 USA PS2 copy (`SLUS_216.13`), your own prior-stage build inputs
for the later stage scripts, and your own video file for the custom intro.
There is no GUI patcher .exe in this package; the tools are Python 3
scripts with no other dependencies. Adjust the paths at the top of each
script to your machine.

This update corrects and supersedes the v2.0 release notes where they
conflict. In particular: the serial is `SLUS_216.13`, the package is
Python scripts (no .exe), and the current build state is Stage 42 staged
only — see below. Nothing in this release claims Stage 42 is installed or
working on PS3.

## Current state (honest)

- **Stage 42 staged only, not installed, not PS3-verified.** Safe House
  cutscene no-face root cause was flattened/clamped head vertices in the
  exact head-only copy (plus the same variant in four other levels);
  Stage 42 repairs those copies and the repaired exact copies render with
  symmetric green eyes, brows, nose and mouth. Proof limit: the retail
  cutscene camera never clearly shows her face (head bowed, hair covering
  it), so proof is the exact-copy render plus emulator gameplay, not a
  clean cutscene shot. Richard chose on 2026-12-21 to keep iterating
  rather than install yet.
- **Saber** is an actual model swap based on JustNerro's CC-BY model
  (credit preserved; character IP Type-Moon, personal mod). Real fingered
  hands since Stage 40; hands rigid, weapon grip unproven, head low-poly
  up close.
- **Leo** is a mobster with hat on retail geometry; Richard confirmed he
  looks human in the emulator. Tommy gun texture was dark in-room and
  Leo gun-in-hand / firing is unproven.
- **Hardware-confirmed:** red-filter removal, level list, unlock-all, and
  the custom intro playing/loading on PS3 netemu (2026-12-20). Intro audio
  still sounded bad on TV; the retail-timing audio redo is staged and
  unproven.
- **Restoration features in the cumulative build:** uncensoring, god mode
  + infinite ammo, decapitation everywhere, Safe House civilian, dumpster
  execution, authored vending execution, authored Mercy ending,
  unlock-all/Relive, widescreen, updated credits, custom intro. Mercy
  counter resets on save reload.
- **Desert Eagle dropped** at Richard's direction; not a current feature.
  Earlier scripts remain as history.
- **Secret levels** (History Museum, Sorority House, New House, Bonus 1)
  are retail-donor recreations, staged/listed in Relive, not restored
  originals. History Museum hung in one emulator check.
- **Error logger** for Manhunt 2 and GTA San Andreas is in progress,
  extending mh2-crashlog-tool; not claimed built/tested/published in this
  release.

Full detail: `docs/CURRENT-STATE-2026-12-21.md` in the repo and in this
package.

## First-documented claim

Narrow and search-based only: first documented PS2-on-PS3 combination of
custom intro verified on PS3 netemu, original custom-geometry Saber and
mobster Leo replacements, mobster Leo with Tommy gun, and original Mercy
ending. Not the first PS2 model swap generally. The claim only lands after
hardware/full-playthrough proof.

## What's in the zip

- `README.md`, `llms.txt`, `AGENTS.md` — entry point, agent index, rules.
- `docs/CURRENT-STATE-2026-12-21.md`, `docs/RELEASE-v2.1.md` — this
  status and these notes.
- `tools/` — stage build scripts from v2.0 (Stages 1-15, intro muxer)
  plus Stage 40/41/42 Saber build scripts. Later scripts assert input
  hashes of the owner's prior-stage ISOs, which are not included; they
  document the method and will only run against matching inputs.

## Apply instructions (summary)

1. Dump your own retail Manhunt 2 USA PS2 disc to ISO. Keep a pristine
   backup.
2. Unzip; Python 3 required, no other dependencies.
3. Apply stages in order, adjusting paths; each script asserts input
   hashes and verifies its diff is confined to intended areas.
4. For the intro, supply your own clip and mux it with the included
   tools; no copyrighted clip is included.
5. Emulator-test first. Hardware installs need backup, XMB, Cobra on,
   Player 1, temp-name upload and hash verification before rename.

## Credits & links

- Richard / UnoModdingTeam — GitHub: https://github.com/richard1222
- Discord: unosdoppleganger — server: https://discord.gg/kxjXMva2NG
- PSN: Namishotasf
- Saber source model: JustNerro (CC-BY, Sketchfab), supplied by Richard.
- Open-source PS2SDK/PSPSDK/libogc only — no official/leaked SDKs, no
  beta assets.

*Manhunt 2 is a trademark of Take-Two Interactive / Rockstar Games.
Unofficial fan patch, not affiliated. This package contains no game data.*
