# v2.0 — Manhunt 2 PS2 Restoration (December 2026)

**Download:** `manhunt2-ps2-restoration-v2.0-tools.zip` (build tools, scripts,
docs and hashes). **No ISO, no game files, no copyrighted video/audio, no
leaked assets are included.** You need your own retail Manhunt 2 USA PS2 copy
(`SLUS_216.13`) and your own video file for the custom intro. A binary
xdelta-style patch is deliberately NOT shipped: the cumulative diff relocates
whole game containers (models/textures/movies), so a binary patch would embed
copyrighted game data. Tools + instructions + hashes only.

This is also, to our knowledge, the **first documented uncensored Manhunt 2
PS2 patch** and the **first documented custom intro movie swap running on the
PS3's PS2 emulator** (see Stage 13). "First documented" is the claim — not
absolute first ever.

## What's in the current build (cumulative, Stage 13)

Base: uncensored build (red execution filter removed, v1.0) + god mode +
infinite ammo baked in.

1. **Decapitation everywhere** — one-word ELF gate flip; sever-capable
   weapons (wire, shovel, circular saw, hedge trimmer, hacksaw, katana,
   fire axe) can sever in every level, not just the two retail allows.
2. **Civvy innocent NPC restored** — the commented-out Safe House civilian
   spawn re-enabled exactly as written in the retail script.
3. **Dumpster environmental execution** — retail animation/placement pairs
   moved into the playable Safe House auditorium.
4. **Rating screen** — built, then **removed** in Stage 9 (suspected restart
   cause). Not in this release build.
5. **Desert Eagle grafted into Safe House** — full weapon (model, texture,
   record, sounds mapped) replacing the revolver for player and hunters.
6. **Vending machine execution (authored original)** — the retail animation
   does not exist on disc, so this one was created from scratch. Not a
   restoration, not leaked content.
7. **Mercy ending (authored original)** — innocents in Safe House and Red
   Light; kills vs spares counted. Spare every innocent:
   *"Mercy. No innocent died by Danny's hand."* Kill an innocent:
   *"Leo's way. The innocent are dead, and Leo is smiling."* Killing Civvy
   pops *"Leo approves."*
8. **Unlock-all** — all 16 episodes open in Scene Selection on a fresh
   profile; save data untouched. **Hardware-confirmed working 2026-12-20.**
9. **Rating removed** (see 4).
10. **Danny Saber skin / Leo dirty-hobo skin** — original painted textures
    (Saber-inspired Danny; dirty hobo Leo). Skins only: proportions,
    skeletons and animations unchanged.
11. **Custom intro movie swap** — retail boot intro (`/MOVIES/STINGER.PSS`,
    8.575 s slot) replaced with a custom-authored PSS: source clip trimmed
    to the exact retail duration (257 frames), letterboxed 16:9→4:3,
    MPEG-2 720x480 SAR 8:9, PCM 48 kHz stereo in the Sony SShd/SSbd
    private stream, written in-place into the intro slot.
    **Hardware-confirmed on a real PS3 (PS2 netemu) 2026-12-20** — the
    custom intro played and the game loaded. First documented custom
    intro swap on the PS3's PS2 emulator (previously documented in PCSX2).

Stage 13 ISO SHA-256 (owner's build, for verification):
`322a3e8473a8d4d59f0a372394183788111e624d209834882eb1207a974ec4f7`

## Hardware-confirmed vs in progress (honest status)

- **Confirmed:** uncensor (v1.0), unlock-all, custom intro swap.
- **Built/installed/hash-verified, owner hardware test pending:** decapitation,
  Civvy, dumpster, Desert Eagle, vending, Mercy ending, skins, god/ammo in
  this cumulative build.
- **In progress, NOT in this release:** Stage 14 (Red Light dumpster/vending
  executions, camera-shake-off, skip-legal screens, credits page, wider TVP
  execution cameras), true Saber model swap (fix in progress), mobster Leo
  model with gun (in progress). The puppet Leo look was dropped.

## Limits

- Mercy counter is session-scoped: it resets on save reload. Fresh
  playthrough only.
- Desert Eagle sounds use revolver sample slots; outro cutscene prop stays
  the revolver model.
- Dumpster execution animation is retail-unfinished.
- Skins are 16-colour palette textures; cutscene close-ups use the same art.

## Apply instructions

1. Dump your own retail Manhunt 2 USA PS2 disc to ISO. Keep a pristine backup.
2. Unzip the tools package; Python 3 required, no other dependencies for the
   stage build scripts.
3. Apply stages in order with the `stageN_build_*.py` scripts (each asserts
   input hashes and verifies its diff is confined to intended areas).
4. For the intro: supply your own clip, trim to 8.575 s, mux with
   `pss_mux_general.py`, write in-place with the Stage 13 script.
5. Verify your output hashes against the ledger in the package.
6. Play on PS2 / PCSX2 / PS3 PS2 emulator from your own copy.

## Credits & links

- Richard / UnoModdingTeam — GitHub: https://github.com/richard1222
- Discord: unosdoppleganger — server: https://discord.gg/kxjXMva2NG
- PSN: Namishotasf — add me
- Saber model work in progress is based on JustNerro's CC-BY Saber model
  (credited; not included in this release).
- Sor3nt's MHT credited as a reference tool; no code copied. Open-source
  PS2SDK/PSPSDK/libogc only — no official/leaked SDKs, no beta assets.

*Manhunt 2 is a trademark of Take-Two Interactive / Rockstar Games. Unofficial
fan patch, not affiliated. This repository contains no game data.*
