# Current state — 2026-12-21

Manhunt 2 USA PS2 (SLUS_216.13) restoration by Richard (Saber), built with
Muse. This page supersedes the late-2026-12-20 current-state page for
status purposes; that page is kept as history.

"Built / staged / installed / hash-verified" never means working. Only
Richard's hardware test on his PS3 (PS2 netemu) settles that, and each item
below says which state it is in.

**No ISO, no game files, no leaked/beta assets are published anywhere in
this repo or its downloads.** Tools, scripts and documentation only. Bring
your own copy of the game. Everything restored was derived from Richard's
own retail disc or authored original; nothing was copied from leaked builds.

Community: Discord server https://discord.gg/kxjXMva2NG · Discord
unosdoppleganger · YouTube UnoModdingTeam · PSN Namishotasf.

## Latest build: Stage 42 — staged only, keep iterating

Stage 42 (`Manhunt2_stage42_saberface.iso`, SHA-256
`a1e7e722e49cf6a900af88b6bdf59c88ace85a7b8ae753ac62f7371099500187`,
2,930,851,840 bytes) is **staged on the owner's PC only. It is NOT installed
to the PS3 and NOT PS3-verified.**

On 2026-12-21 Richard chose to keep iterating on Saber rather than install
Stage 42 yet ("keep fixing them they still need fixing"). Model work
continues emulator-first; a later build will be transferred only when it
passes internal checks, with backup first and XMB / Cobra on / Player 1
confirmed. Do not treat Stage 42 as final or working.

### Safe House cutscene face — root cause and repair

Richard reported Saber had no face in the Safe House cutscene. Diagnosis of
the exact copies in Safe House (`LEVELS/A07_2T`):

- The full/small copy had a painted face but a vertically squashed head
  with a flat clamped crown.
- The head-only facial-animation copy was the broken one: Saber's authored
  head had been encoded into that small retail container without rescaling,
  so most head vertices clamped flat at the container bounds. Chin, jaw and
  mouth geometry was lost and the eyes anchored at the clamp plane — brows
  over a blank face. The same broken head-only variant existed in four
  other levels.

Stage 42 repairs all five copies by transplanting the sibling full-copy
head, compressed into the retail head-only container range, keeping the
container scale/translation/bounds and original skin weights, with
corrected face UV calibration and atlas cleanup (symmetric green eyes,
brows, small nose, centered mouth).

Proof limits, plainly: the repaired exact copies render with a visible
symmetric face offline, and Safe House loads and plays in PCSX2 with no
crash and no Danny revert. But the retail cutscene camera/pose never
clearly shows her face in captured frames — overhead, then head bowed with
hair/fringe covering the face, then gameplay from behind. So cutscene face
visibility at that moment is still limited by the retail camera/animation,
even though the painted face is present on both exact copies. PS3 hardware
behavior is unverified.

Other honest Stage 42 limits: flat crown inherited from the clamp, low-poly
blocky fringe/locks up close, small stray marks on the head-only copy,
compressed proportions, rigid hands, weapon grip unproven.

## Saber and Leo status

- **Saber** is an actual character model swap (not a skin), based on
  JustNerro's CC-BY Saber model supplied by Richard; character IP remains
  Type-Moon's, personal mod, Excalibur excluded. Stage 39 was installed and
  Richard still rejected the look ("still needs hands", "still looks like
  shit"). Stage 40 added real fingered hands and iterated face/hair;
  Stages 41-42 continued face/head work. All of Stages 40-42 are staged
  only, emulator-tested, not installed. Hands are rigid; grip unproven;
  head still low-poly up close.
- **Leo** is a mobster (hat, pinstripe, red tie) on retail geometry so
  shading stays human — the puppet direction was dropped. Richard confirmed
  Leo looks human/person-like in the emulator. Tommy gun texture was still
  dark in-room at Stage 38, and Leo gun-in-hand / firing remains
  **unproven** — not re-verified in Stages 40-42.
- Pre-rendered PSS movie cutscenes are video files and still show the
  original Danny/Leo; in-engine cutscene copies are replaced where
  possible.

## Restoration features carried in Stage 42

Preserved by construction (Stage 42 diff confined to Saber extents plus
ISO directory records): uncensoring, god mode + infinite ammo,
decapitation everywhere, Safe House civilian, dumpster execution, authored
vending-machine execution, authored Mercy kill/spare ending, unlock-all /
Relive episode access, updated credits (Danny puppet and Desert Eagle
entries removed), widescreen, camera-shake-off, skip-legal screens, wider
execution cameras, and the custom intro.

Hardware-confirmed so far: red-filter removal, level list, unlock-all
(Scene Selection, 2026-12-20), and the custom intro playing and loading on
PS3 netemu (2026-12-20). Everything else above is built/staged or
emulator-tested only until Richard's full playthrough/hardware test.
Mercy counter resets on save reload (fresh playthrough only); Mercy stays
unless his test shows it is an issue.

- **Desert Eagle: dropped.** Richard said "forget the Desert Eagle. I
  don't care" on 2026-12-20. It is not a current feature and credits no
  longer list it. Earlier stage scripts remain in the repo as history.
- **Secret levels:** exactly 16 retail level folders exist on disc; no
  hidden level is hiding there. History Museum, Sorority House, New House
  and Bonus 1 are retail-donor recreations with rethemed donor scripts,
  staged and listed in Relive — not restored originals, no new geometry
  claimed. History Museum hung in one emulator check.
- **Rating system:** removed at Richard's direction; rating numbers are
  deferred/not in the current build.
- **Harder AI and weapon placement:** deliberately excluded at Richard's
  direction.
- **Custom intro:** hardware-confirmed playing/loading on PS3 netemu, but
  intro audio still sounded bad on TV speakers. The retail-timing,
  all-intra audio redo is staged and **unproven** until Richard hears it on
  the PS3 TV. Intro is preserved in builds and skipped in emulator tests.

## Error logger — in progress, not claimed

A real-time error logger that can inject into the game and read errors, for
both Manhunt 2 and GTA San Andreas, was requested on 2026-12-21, extending
the existing mh2-crashlog-tool
(https://github.com/richard1222/mh2-crashlog-tool, v1.0 tools-only).
As of this update the new logger is **in progress only — not claimed built,
tested, or published.** A later emulator "can't read the disc" report that
morning was a test-setup issue under investigation, not a verdict on any
build.

## First-documented claim — narrow and search-based

Based on public search, this appears to be the first documented PS2-on-PS3
combination of: a custom intro movie swap verified on PS3 netemu, original
custom-geometry Saber and mobster Leo character replacements, mobster Leo
with a Tommy gun, and an original Mercy kill/spare ending. It is **not**
the first PS2 model swap generally — beta-asset restores and PC
replacements predate it. "First documented" means first found documented in
search, not absolute first ever, and the claim only lands after
hardware/full-playthrough proof.

## Boundaries

- No ISO, game files, extracted assets, or leaked/beta material published.
- No official/proprietary SDKs; open-source tooling only.
- Other authors' mods were feature-mapped, not copied; everything here was
  rebuilt from Richard's retail disc or authored original.
- Credits preserved: JustNerro (CC-BY) Saber source model. Discord:
  unosdoppleganger, https://discord.gg/kxjXMva2NG.

*Manhunt 2 is a trademark of Take-Two Interactive / Rockstar Games.
Unofficial fan patch, not affiliated. This repository contains no game
data.*


## Stage 70 — PS3-confirmed by Richard (2026-12-21)

Richard installed Stage 70 on his PS3 (hash-verified transfer, previous
copy backed up) and confirmed: **"it works fine."** That is the owner's
hardware verdict for this build — not a claim every feature is perfect.

- **New no-armor Saber body:** the armored JustNerro body (rigid pauldron
  slabs / huge shoulders, arms and hands that did not fit Danny) was
  replaced with a slim Quaternius Universal Base Characters body (CC0,
  Superhero Female, slimmed, dress only, no armor) fitted to Danny's
  skeleton, keeping Saber's blonde hair, blue dress and green eyes.
  JustNerro CC-BY head/face lineage and credit preserved; character IP
  remains Type-Moon's, personal mod.
- **Head/face fix (Stages 69-70):** head was crown-clamped, super small
  and sunk into the body with chin at shoulder level. Raised/enlarged
  on all 14 player DFF copies (gameplay + head-only cutscene copies),
  crown domed, face repainted (symmetric green eyes, brows, nose,
  mouth, fringe).
- **Bonus levels removed:** all four retail-donor recreations (History
  Museum, Sorority House, New House, Bonus 1) removed from the Relive
  list at Richard's direction — they were retail-donor recreations, not
  original cut levels; History froze and Bonus crashed on second load.
  Clone folders remain on disc, unreachable/reversible.
- **Desert Eagle:** back in Safe House from retail PS2 sources only;
  in her right hand, HUD 18/9, fire-no-freeze confirmed by Richard
  earlier (Stage 48 ammo-hook fix).
- **Known flaws, honestly:** chin long/pointy, crown still flat-ish,
  no distinct bun, hands still read dark blue, legs read blue tights,
  aim-pose grip not proven in emulator, intro audio still bad on TV,
  and the generic quit-to-Relive second-load crash is still unfixed
  (`QUIT_TO_BROWSER_AFTER_TLB_FAULT`, first fault `pc=0x2c87b8
  addr=0x49`). Fresh-boot levels play; second loads can crash to the
  PS2 browser.
- Stage 70 ISO (owner's copy, not published): 2,946,519,040 B,
  SHA-256 `2df4fc24ebfbc3bc5aa7aeb3bdbaaed86e26e06468ae9c3fda23793c4e6b66d7`.
- Error logger: mh2-crashlog-tool v1.3 live at
  https://github.com/richard1222/mh2-crashlog-tool (PS2 emulator +
  PS3 external observation; no EE injection/register read).
- Credits: JustNerro (CC-BY Saber model), Quaternius (CC0 base body),
  Richard / UnoModdingTeam. Discord: https://discord.gg/kxjXMva2NG
  (unosdoppleganger).


Full playthrough still pending; Mercy kept unless owner's test shows an issue. Episode rearrangement (Release Therapy first, Awakening last) is for another time, not in Stage 70.
