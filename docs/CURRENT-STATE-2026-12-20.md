# Current state — 2026-12-20 (late)

Manhunt 2 USA PS2 (SLUS_216.13) restoration by Richard (Saber), built with
Muse. This page is the detailed, honest status as of late 2026-12-20.
"Built / staged / installed / hash-verified" never means working — only
Richard's hardware test on his PS3 (PS2 netemu) settles that, and each item
below says which state it is in.

**No ISO, no game files, no leaked/beta assets are published anywhere in
this repo.** Tools, scripts and documentation only. Bring your own copy of
the game. Everything restored was derived from Richard's own retail disc or
authored original; nothing was copied from leaked builds.

Community: Discord server https://discord.gg/kxjXMva2NG · Discord
unosdoppleganger · YouTube UnoModdingTeam · PSN Namishotasf.
Latest release: v2.0 (tools package) —
https://github.com/richard1222/manhunt-2-mod-patch/releases/tag/v2.0

## The seven restoration stages (cumulative, on the uncensored base)

Base: Richard's uncensored PS2 build with god mode + infinite ammo baked in.

1. **Decapitation everywhere** — one branch gated severing to two levels;
   flipped. Execution data for wire/shovel/circular saw/hedge trimmer/
   hacksaw/katana/fire axe was already on the retail disc, and the
   severed-head model is global in every level.
2. **Civvy innocent NPC (Safe House)** — the civilian spawn was commented
   out in script with the exact code present; re-enabled.
3. **Dumpster execution** — animations present in retail; placement fix.
4. **Original rating screen** — style-point tracking present, display cut;
   screen restored, then **removed again later** (see below).
5. **Desert Eagle graft (Safe House)** — full weapon exists in four levels
   (model/sounds/9-round record); Safe House had commented-out hunter arms
   but no model/sounds, so it was grafted in replacing the revolver.
6. **Vending machine execution (authored original)** — the retail disc does
   NOT contain this animation, so this is newly authored, not restored and
   not taken from any leaked build.
7. **Mercy ending (authored original, Richard's design)** — kill/spare
   ending data does not exist in retail and nobody had built it. Innocents
   in Safe House + Red Light; kills vs spares counted; two outcomes at the
   final level. Exact epilogue text:
   - Spare all: "Mercy. No innocent died by Danny's hand."
   - Kill an innocent: "Leo's way. The innocent are dead, and Leo is smiling."
   - Killing Civvy pops: "Leo approves."
   - Limit: the counter resets on save reload — fresh playthrough only.

Installed and hash-verified on Richard's PS3 on 2026-12-20 after a bug audit
found no bugs. Rating numbers were deferred; see rating removal below.

## Unlock-all + rating removal

- **Unlock-all**: all 16 episodes in Scene Selection, save untouched.
  **Hardware-confirmed working by Richard on 2026-12-20** ("Its working").
- **Rating system removed**: Richard suspected the restored rating screen
  caused a restart, so it was taken out. Mercy was deliberately kept —
  it only comes out if his test shows it is an issue.
- Installed and hash-verified on PS3.

## Custom intro movie — hardware-confirmed, first documented on PS3 netemu

Richard supplied his own clip (Monogatari "Renai Circulation" Nadeko dance);
the retail intro slot is only 8.6 s, so it was trimmed to the chorus dance,
letterboxed, audio kept, muxed as a custom PSS (MPEG-2) matching retail
format byte-for-byte where it matters. **Richard hardware-confirmed on
2026-12-20 that it played and the game loaded on his PS3's PS2 emulator.**
Custom PS2 intro videos were previously documented in PCSX2; to our
knowledge this is the first documented one on PS3 netemu. "First
documented" is the claim, not absolute first ever. No copyrighted clip is
in this repo — bring your own.

## Saber true-model swap (Danny -> Saber, Fate/stay night) v1-v5

Not a skin: Danny's actual model replaced. Source model by JustNerro
(CC-BY), supplied by Richard; Excalibur left out. Rigged to Danny's
35-bone skeleton. Progression, honestly:

- **v1** — first true-model build, emulator headless boot clean. Richard:
  "That's not it... It looks wrong."
- **v2** — proportions/face/hair/skirt/rig/atlas fixes; in PCSX2 gameplay
  she was blown-out white/cyan. Cause found: vertex color was white;
  retail Danny is (0,0,0,128). Richard: still messed up, a little better,
  getting close.
- **v3** — vertex-color fix plus **per-level and in-engine cutscene Danny
  copies replaced** (global DSFE/BROKEN/DBKN and per-level MODELS.DFF
  entries), so in-engine cutscenes show Saber. **Limit: pre-rendered PSS
  movie cutscenes are video files and cannot change** — Danny stays Danny
  there. Skirt/armor still low-poly shards.
- **v4** — higher face count, taller, arms toward Danny hand positions,
  deeper colors. Skirt armor plates still shardy pyramids, chest busy.
  Richard pinpointed the problem areas: **legs, upper body, and arms.**
- **v5 (current)** — kept v4 head/hair, replaced the entire body with
  authored clean geometry: lofted blue dress torso, smooth steel
  breastplate, pauldrons, gold collar/belt, tube arms (blue sleeves,
  silver gauntlets, skin mitten hands), navy thigh tubes, silver greave
  shins, steel shoes, smooth cone skirt with layered steel tassets.
  No shards. Honest limits: breastplate plain, mitten hands, shoes thin
  front-on, bind arms angled — Richard: "I like it but why does she look
  funky?" Preview renders look rougher than in-game; **v5 is untested in
  emulator/hardware** and staged only, not installed. Install is gated on
  Richard's preview approval + PS3 at XMB, Cobra on, controller Player 1.

Pipeline note: identity repack of all six global DFFs is byte-identical
(container proven); geometry is rebuilt PS2-native. BLeeds was not run.

## Mobster Leo (puppet direction dropped)

Earlier Leo puppet attempts were rejected by Richard (including a dummy
design that scared him — parked, not in any build; no broken/horror
previews are shown anymore). Current direction, Richard's pick: 1920s
mobster Leo, original design, normal Leo proportions — fedora geometry
(wide brim, front dip, flat crown, red band), charcoal pinstripe suit,
white shirt, red necktie, pocket square, stern brows, cheek scar, jaw
stubble, and a **Tommy gun in his right hand** (receiver, barrel, drum
magazine, foregrip, wooden stock) rigged rigid to the R_hand bone.
PCSX2 boot test clean (intro/title/new game/Awakening/pause/quit/relaunch,
no crash), but Leo himself was not sighted in Awakening, so his in-game
look is unproven and PCSX2 passing does not prove PS3 netemu acceptance.
Staged only, not installed.

## Usable Tommy gun — building/testing, NOT claimed working

Richard wants to actually use the Tommy gun ("Yeah fuck the revolver").
In progress: functional Tommy gun via weapon graft — the same technique as
the Desert Eagle graft — using the in-game SMG's shooting behaviour
(full-auto, drum magazine) with the authored Tommy model, placed on Leo's
level, combined with Saber v5 + mobster Leo for PCSX2 emulator testing.
**Status: building/testing in PCSX2 as of 2026-12-20 late. Not claimed
working until Richard's test.**

## Stage 14 (built/staged, not installed)

Red Light dumpster/vending environmental executions, camera-shake-off,
skip-legal screens, credits page, wider TVP execution cameras. Harder AI
and weapon placement deliberately kept out (Richard's pick). Limit: the
Red Light dumpster prop looks like a wooden box; the real model would not
graft.

## Weapons audit (picks pending)

Easy wins: Safe House shotgun (hunter arm commented out), sledgehammer,
flare gun, katana re-enable; graftable: crossbow, sniper, sawn-off,
hacksaw, fire axe, hedge trimmer, circular saw. Authored resurrections
(stats/anims survive, no model): nail gun, chainsaw, dildo, cleaver,
machete, ice pick, cut-throat razor, bladed baseball bat. Unused weapon
records exist for more, but models do not. Frisbee puppet: no model/
texture/animation on retail disc, only dialogue commands survive; copying
its design from leaked material was declined — original designs only.

## First-documented combo claim (carefully worded)

To our knowledge, nobody has documented this combination on PS2 before:
custom intro movie on PS3 netemu (hardware-confirmed), authored Mercy
ending, true character model swap, mobster Leo, and a usable authored
Tommy gun. The combo claim is **pending Richard's hardware test** of the
model/Tommy builds; only the intro and unlock-all are hardware-confirmed
so far. "First documented" means first we can find documented anywhere —
not a guarantee nobody did it privately.

## Boundaries

- No ISO, game files, extracted assets, or leaked/beta material published.
- No official SDKs; open-source tooling only (PS2SDK etc.).
- Nostalgia Modpack and other PC/Wii mods were feature-mapped, not copied;
  everything here was rebuilt from Richard's retail disc or authored.
- Credits preserved: JustNerro (CC-BY) Saber source model; see README and
  docs/PS2-RESTORATION-2026-12.md for full credits.


## Update — Stage 23 hardware test and staged fixes (2026-12-20 morning)

Stage 23 combined ISO (Saber v6, mobster Leo all copies, usable Tommy,
first intro-audio fix, Stage 14, unlock-all, rating removed, Mercy,
restoration stages, uncensoring, god mode, infinite ammo) was installed
and hash-verified on Richard's PS3, then hardware-tested by Richard:

- Intro plays, but audio still sounds bad on TV speakers. First stereo/
  louder fix FAILED. Stage 24 audio redo (all-intra MPEG-2 matching
  retail timing/lead, gentler gain) is built and staged, NOT installed.
- Leo outfit/colors landed (mobster reads), but whole model looks
  puppet-like / triangular polygons / early-alpha rough draft. Leading
  hypothesis: damaged/flattened vertex normals from generic tooling.
  Geometry/crash rebuild in progress, emulator-first, no rough previews.
- Safe House (Leo's part) crashed the entire PS3. Full suspect audit in
  progress: Leo container integrity, Tommy graft, Desert Eagle graft,
  vending execution, dumpster execution, decap gate, and Mercy-ending
  script interaction (Richard's suspect). Mercy stays unless evidence
  or his test shows it is an issue. Do not relaunch Safe House yet.
- Saber arms sit in the air at the shoulders. v7 arms fix staged, NOT
  installed; arms in motion not yet emulator-verified (Continue
  Treatment crashes in PCSX2 on both v7 and the prior base control).
- Tommy-gun firing remains untested.
- Secret/deleted levels audit: no hidden level exists on the disc —
  exactly 16 level folders, all in Scene Selection. History Museum,
  Sorority House, New House, original ending and bonus levels survive
  as names only; geometry/scripts stripped. Authored recreations from
  retail assets (labeled recreations, not restored originals) are in
  progress at Richard's direction.
- First-documented wording with exclusions is in README.md. No ISO,
  game files, or leaked material are published. Discord:
  https://discord.gg/kxjXMva2NG · Saber model by JustNerro (CC-BY).
