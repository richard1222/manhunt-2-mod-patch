# Category 4 — Nostalgia Modpack feature-by-feature map (2026-12-20)

PUBLIC DESCRIPTIONS ONLY. Nothing downloaded: no Nostalgia Modpack, no author
mod files, no leaked beta assets. Sources are public description text only.

## Sources and completeness — read this first

- **Only complete public feature list found: v1.5 (2024-06-03), by WhoIsPrice**,
  mirrored on Gamepressure:
  https://www.gamepressure.com/download/manhunt-2-nostalgia-modpack-v15/zf14dd2
  (10 headline bullets + a credits list of bundled component mods; both used below).
- **ModDB page is deleted** (search result for
  https://www.moddb.com/mods/manhunt-2-nostalgia-modpack/downloads/nostalgia-eec-154
  shows "Mod Deleted"), so no current official changelog is publicly readable.
- **No LibertyCity page found** for Nostalgia in search (LibertyCity Manhunt 2
  category exists: https://libertycity.net/files/manhunt-2/sort-titleA/ — the
  pack itself did not surface there).
- **Later versions exist but are only fragmentarily described in public text:**
  - 1.6.4/1.6.4.1 YouTube playthrough description: "Restored voice sets, like
    Project Militia Member 5! Beta music brought back, like Ritual Cleansing!
    More weapon variety, more executions, and plenty else!" + timestamps
    showing "Extended Credits"; played "with interactive executions".
    https://www.youtube.com/watch?v=TIribaczGdY
  - 1.6.8 exists (YouTube title/description only, no feature text):
    https://www.youtube.com/watch?v=UcQcLGizqYM
  - A standalone "Blood Decals Fix" .asi "taken from the Nostalgia Modpack"
    (fixes blood decals not appearing on player when Interactive Executions
    disabled / after an execution):
    https://community.pcgamingwiki.com/files/file/3676-manhunt-2-blood-decals-fix/
- Therefore: **the v1.5 list below is verifiable; everything 1.6.x beyond the
  quoted fragments is UNVERIFIABLE from public text** and is marked as such.
  "and more..." / "plenty else" features cannot be classified individually.

## Baseline: Richard's build (for [DONE] calls)

PS2 retail uncensored + 7-stage build installed 2026-12-20 (hardware test
pending): decapitation everywhere, Civvy innocent in Safe House, dumpster
execution placed in Safe House auditorium, original rating page (no numbers),
Desert Eagle grafted into Safe House, original vending execution, custom Mercy
ending; uncensor + god/infinite-ammo preserved. Ledger:
`~/workspace/manhunt2-restore-20261219/README.md`; menu/deep-dive:
`~/workspace/manhunt2-beta-restoration-menu-20261219.md` (its retail-disc audits
are the evidence base for the classifications below).

## Feature table

Legend: **[DONE]** = already in Richard's build · **[RE-AUTHOR]** = re-authorable
from retail disc (method + effort) · **[BETA-OUT]** = beta-asset-dependent, out ·
**[PC-ONLY]** = PC-only, out or PS2 equivalent noted.

| # | Nostalgia feature (public description) | Class | Notes / method / effort |
|---|---|---|---|
| 1 | Removed censorship — execution **filters** | **[DONE]** | Uncensor (COLRAMP) already in his ISO since 2026-12-18. |
| 2 | Removed censorship — execution **animations** (AO set, e.g. pliers tiers) | **[BETA-OUT]** (partial DONE) | Retail PS2 anims were replaced/stripped (pliers reuse flashlight set); AO anims exist only in leaked builds. Our decap-everywhere gate flip is the retail-disc subset — done. |
| 3 | Removed censorship — **textures/sounds** | **[BETA-OUT]** / **[RE-AUTHOR]** subset | Beta gore textures/sounds not on retail disc. Authored retexture of retail blood/wound textures is possible (TCDT writer proven Stage 5) — MEDIUM, cosmetic, original work not restoration. |
| 4 | Restored weapon: **Mace** | **[BETA-OUT]** | Credited as "Wii Exclusive Mace Mod" — other-platform/beta asset, no retail PS2 model found in disc audit. Substitute-model novelty spawn only. |
| 5 | Restored weapon: **Milkbottle** | **[BETA-OUT]** | Model beta/prototype only (deep-dive). Record/icon-class leftovers at best; authentic version impossible from retail. |
| 6 | Restored weapon: **Newspaper** | **[BETA-OUT]** | Anims/sounds/HUD icon survive retail, model does not. Substitute-model novelty only — MEDIUM, low value. |
| 7 | Restored weapon: **Razor** | **[RE-AUTHOR]** audit-first | Not settled by our disc audit. Method: grep WEAPTD/ENTTDATA/MODELS/TXD for razor record+model; if present, ENTINST/MLS placement (proven tooling) — EASY–MEDIUM. If model absent, drops to [BETA-OUT]. |
| 8 | Restored weapon: **Dildo** | **[BETA-OUT]** | WEAPTD record + anims/sounds/icon retail, model beta-only (disc audit confirmed no model). Substitute-model novelty only. |
| 9 | Restored weapons "**and more...**" | **UNVERIFIABLE** | Not named in public text. Known retail-disc dead-ends (acid bottle, camera, torch, machete, blackjack, ice axe, chainsaw-class) are icon/audio/name-only — all [BETA-OUT] authentic, novelty-substitute at best. |
| 10 | Improved textures/gore: **PS2 player + NPC models** | **[DONE]** (native) | PC pack imports PS2 models; Richard is *on* PS2 — he already has them. Nothing to do. |
| 11 | **Blood textures + beta blood models** | **[BETA-OUT]** / **[RE-AUTHOR]** subset | Beta blood models are beta assets. Authored blood retexture from retail textures: TCDT append/replace — MEDIUM, cosmetic. |
| 12 | **Project textures** (improved level textures) | **[PC-ONLY]** | PC texture-limit removal + hi-res replacements. PS2 equivalent = authored same-size retextures only; no resolution headroom. LOW value. |
| 13 | **Improved camera control** (AbsoluteCamera) | **[PC-ONLY]**, PS2 equiv **[RE-AUTHOR]** HARD | ASI camera mod. PS2 equivalent = ELF camera-code patch (code cave); unproven, crash-risky. Defer. |
| 14 | **Custom TVP camera** (execution cameras) | **[RE-AUTHOR]** EASY–MEDIUM | TVP.INI is retail-disc text data; authored camera pairs per execution. No new assets. Good candidate. |
| 15 | **Static camera** (component) | **[RE-AUTHOR]** MEDIUM–HARD | TVP/ELF work; description itself says "not perfect" on PC. Low priority. |
| 16 | **3-level (3-tier) gun executions** | **[BETA-OUT]** | Intact only in PSP 0.01 prototype; retail PS2 anim assets gone, code toggle alone insufficient (deep-dive). |
| 17 | Env execution: **Dumpster** | **[DONE]** | Stage 3: retail pairs found in A07_2T, one moved into Safe House auditorium. (Nostalgia also puts dumpster+vending in Red Light — see #30.) |
| 18 | Env execution: **Vending machine** | **[DONE]** (authored) | Stage 6 original vending execution. Note honestly: retail disc had *no* vending anims (audit), so ours is authored-original, not the beta anim — same player-facing feature, different provenance. |
| 19 | Env execution: **Picket spike** | **[BETA-OUT]** | Anims beta-only. An authored-original env execution reusing retail env-exec machinery/anims is conceivable but is new-asset/animation work — HARD, not a restoration. |
| 20 | Env execution: **Guillotine** | **[BETA-OUT]** | Same as picket: beta anims only (deep-dive dead-end list). |
| 21 | **Beta introduction + credits theme** (music) | **[BETA-OUT]** | Beta audio not on retail disc. No retail substitute. |
| 22 | **Wii cutscenes** (extended, Danny covered in blood) | **[BETA-OUT]** / other-platform | Wii assets, not retail PS2 disc. Subset: blood-covered Danny could be approximated by authored texture swap using retail blood textures — MEDIUM, cosmetic, cutscene-model risk. |
| 23 | **21:9 widescreen support** | **[PC-ONLY]**, PS2 equiv **[RE-AUTHOR]** | PC WidescreenFix. PS2 equivalent = ELF FOV/aspect patch class (widescreen-patch style) — MEDIUM, separate from Nostalgia; only if Richard wants it on his display. |
| 24 | **Custom weapon placement** | **[RE-AUTHOR]** EASY | ENTINST placement + MLS inventory edits, both proven (Stages 3/5). Pure authoring choice — Richard picks what goes where. Best value/effort on this list. |
| 25 | **Beta level scripts** (Semen123 component) | **[BETA-OUT]** / **[RE-AUTHOR]** subset DONE | Beta scripts are beta assets. Retail-disc subset already done our way: Civvy re-enable (Stage 2), Mercy ending (Stage 7). Further commented-out retail script content could be audited per level — MEDIUM, audit-first. |
| 26 | **Restored audio in A14 Sugar Factory** | **[BETA-OUT]** audit-first | If the audio is beta-sourced, out. Cheap check: audit A14 retail audio/script for dormant triggers before assuming — EASY audit. |
| 27 | **Fuse Box Fix** (bugfix component) | **[RE-AUTHOR]** audit-first | A bugfix, not content. Method: identify the retail fuse-box bug from public description (not detailed in text found — UNVERIFIABLE specifics), check if it exists on PS2 retail, MLS/ENTINST fix — EASY–MEDIUM if real on PS2. |
| 28 | **Optional improved/harder AI** | **[RE-AUTHOR]** MEDIUM | MLS AI parameters/goals + hunter placement edits with proven MLS tooling. Authored difficulty pass, Richard-tuned. |
| 29 | **Fixed level image preview / Orderly texture fix / PS2 menu SFX** | **[DONE]** (native) / **[PC-ONLY]** fixes | These fix PC-port regressions vs PS2. Richard's PS2 original doesn't have the regressions. Nothing to do. |
| 30 | **Vending + Dumpster in Red Light** (author's own placement) | **[RE-AUTHOR]** MEDIUM | Dumpster: retail street-replica pairs already sit in that geometry (Stage 3 finding) — placement/trigger audit in A07_TO. Vending: repeat Stage 6 authored placement in Red Light. Doubles env-exec coverage. |
| 31 | **Extended Executions (Re-Delivered) files/code** inside pack | **[BETA-OUT]** mostly | That pack's beta execution anims are beta assets; retail subset (decap) already [DONE]. |
| 32 | **PluginMH2 / ASI loader / No Texture Limit** (infrastructure) | **[PC-ONLY]** | PC plugin/loader infrastructure. PS2 equivalent is our ELF-patch + ISO-build pipeline — already exists. |
| 33 | 1.6.4: **restored voice sets** (e.g. Project Militia Member 5) | **[BETA-OUT]** | Beta voice audio not on retail disc (deep-dive: beta voices gone). |
| 34 | 1.6.4: **beta music** (e.g. Ritual Cleansing) | **[BETA-OUT]** | Beta audio, same as #21. |
| 35 | 1.6.4: "**more weapon variety, more executions, plenty else**" | **UNVERIFIABLE** | Not itemized in public text; cannot classify. Assume same split as v1.5 weapons/executions until a public list appears. |
| 36 | 1.6.4: **Extended Credits** | **[RE-AUTHOR]** EASY–MEDIUM | NEOMENU authored credits page (Stage 4/7 NEOMENU tooling proven) with retail GXT text. Original credits content, not beta assets. |
| 37 | **Blood decals fix** (extracted from pack) | **[PC-ONLY]**, PS2 equiv audit | Fixes a PC interactive-executions decal bug. Check whether PS2 retail even has the bug before any ELF work — likely native-correct. EASY audit, probably nothing to do. |
| 38 | **Interactive executions** (1.6.4 playthrough setting) | **[PC-ONLY]** / unverifiable | PC-version execution mode; no PS2 equivalent identified in public text. Out. |
| 39 | Innocent civilians / rating screen / Desert Eagle / kill-spare ending | **Not in Nostalgia public list** | Worth stating: three of Richard's seven stages (Civvy, rating page, Mercy ending) plus Deagle have *no counterpart* in the verifiable Nostalgia feature list. His pack already exceeds Nostalgia there. |

## Verdict

Nostalgia is a PC compilation whose headline restorations split cleanly:
the filter removal, dumpster and vending executions are **already done** in
Richard's build (vending as authored-original); the PS2-model/menu-SFX/preview
items are **native on his disc**; the AO execution anims, 3-tier gun executions,
picket/guillotine, beta weapons' models, beta voices/music/intro and Wii
cutscenes are **beta/other-platform assets and stay out** under the
retail-disc-only rule. What genuinely remains re-authorable is a short,
mostly-easy authoring list: custom weapon placement, TVP execution cameras,
Red Light env-exec placements, harder-AI pass, extended credits page, a razor
audit, and cosmetic authored retextures. Nothing on the verifiable list
requires Nostalgia's files — it can be matched feature-for-feature (where
retail allows) as Richard's own pack, and his build already covers ground
(innocents, rating, ending branch, Deagle) that Nostalgia's public list
doesn't claim.

## Recommended build order (re-authorable remainder)

1. **Custom weapon placement pass** (#24) — EASY, proven ENTINST/MLS tooling,
   immediate player-visible payoff; Richard picks placements.
2. **Red Light dumpster + vending** (#30) — MEDIUM; reuses Stage 3/6 methods,
   retail dumpster pairs already in the street geometry.
3. **Razor audit** (#7) — EASY check; build only if record+model are on disc.
4. **Custom TVP execution cameras** (#14) — EASY–MEDIUM, text-data only.
5. **Extended credits page** (#36) — EASY–MEDIUM, NEOMENU tooling proven.
6. **Harder/improved AI pass** (#28) — MEDIUM, authored MLS tuning.
7. **Audits**: A14 audio (#26), fuse-box bug on PS2 (#27), blood-decal bug on
   PS2 (#37) — EASY checks, build only if the retail disc supports it.
8. **Cosmetic authored retextures** (#3/#11 blood, #22 blood-Danny) — MEDIUM,
   optional, original work.
9. Deferred/hard: ELF camera control (#13), static camera (#15), 21:9-style
   FOV patch (#23), substitute-model novelty weapons (#6/#8) — only on
   Richard's explicit pick.

Each stage: backup first, preserve uncensor+cheats+prior stages, hash-verify,
Richard's hardware test settles it. Nothing here was downloaded or installed.
