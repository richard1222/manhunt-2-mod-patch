# v2.2 — Stage 70 PS3-confirmed (2026-12-21)

**Download:** `manhunt2-ps2-restoration-v2.2-tools.zip` — build tools,
scripts, docs and hashes only. **No ISO, no game files, no copyrighted
video/audio, no leaked/prototype assets.** You need your own retail
Manhunt 2 USA PS2 copy (`SLUS_216.13`) and your own prior-stage inputs.
Python 3 scripts, no .exe. Adjust paths at the top of each script.

Richard installed Stage 70 on his PS3 (hash-verified, previous copy
backed up) and confirmed **"it works fine"** on 2026-12-21. GitHub was
updated only after that confirmation, per his instruction.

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


## What's in the zip

- `README.md`, `llms.txt`, `AGENTS.md` — entry point, agent index, rules.
- `docs/CURRENT-STATE-2026-12-21.md`, `docs/RELEASE-v2.2.md`,
  `docs/RELEASE-v2.1.md` — current status and release notes.
- `tools/` — earlier stage scripts plus Stage 67-70 scripts
  (Quaternius body, hands, head, head/face paint and splice). Later
  scripts assert input hashes of the owner's prior-stage ISOs, which
  are not included; they document the method.

## Credits & links

- Richard / UnoModdingTeam — https://github.com/richard1222
- Discord: unosdoppleganger — https://discord.gg/kxjXMva2NG
- PSN: Namishotasf
- JustNerro — CC-BY Saber model (Sketchfab), head/face lineage.
- Quaternius — CC0 Universal Base Characters body (Stage 67-70).
- Error logger: https://github.com/richard1222/mh2-crashlog-tool

*Manhunt 2 is a trademark of Take-Two Interactive / Rockstar Games.
Unofficial fan patch, not affiliated. No game data in this package.*
