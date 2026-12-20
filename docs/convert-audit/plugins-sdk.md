# Manhunt 2 PS2 — Category 3: PC plugin equivalents + open-source PS2 SDK check (2026-12-20)

BUILD/STAGE ONLY. Nothing installed to PS3, no ISO built, no leaked beta assets,
no Sony official/proprietary SDK touched. PluginMH2 was used as public
README/feature reference only — no code copied, no binaries downloaded.
Target: retail USA SLUS_216.13 (local ELF 3,703,880 B, SHA-256
60ccd924de085f1d322c789eed91b6b59c75207f430fbd3544769814ceb3488a; one PT_LOAD
VA 0x100000, file off 0x1000; .text 0x100000–0x3ef738, .data 0x3f0580,
.rodata 0x43a300). Prior proven pipeline: decap NOP VA 0x228380, god/inf-ammo
caves 0x3DCD24, MLS/ENTINST/NEOMENU/TXD/DFF grafts (see ../README.md).
Debug displays: dropped by Richard — not revisited.

## Plain SDK statement for Richard

Yes, there is a legal open-source PS2 SDK (ps2dev/PS2SDK + gsKit) and I cloned
it here for headers/docs. It lets us write our own EE/IOP code (compiler,
pad/file/memory-card/graphics libraries) — useful later for bigger code-cave
features. It does NOT give us Sony's official tools, Rockstar/RenderWare
source, or a way to convert PC models/textures/movies by itself; our current
ISO patch pipeline is still the way Manhunt 2 gets modded. No official/leaked
Sony SDK was downloaded.

## (a) PC plugin feature catalog (public descriptions)

ermaccer Manhunt2.PluginMH2 (README + PCGamingWiki): 60 FPS patch (removes
30 fps cap, INI `fFOVFactor` for FOV), Clean Headshots (long-distance
headshots, heads only explode for shotgun/sniper), Firearms Executions Unlock
(all 3 tiers; "only a code toggle, extra assets might be required"), Decals
Fix (decals no longer vanish on ground contact), First Person Mode (INI +
key, static/360 camera compromise, optional first-person executions via
disable-execution-camera), misc: disable camera shake, restore rats
(cockroaches), skip legal screen/intro, FOV change. Older video description
also lists free camera + show coordinates (debug-class; dropped here).
Loaders: Ultimate ASI Loader (proxy DLL dinput8/d3d9, loads .asi from root/
scripts/plugins) is how PluginMH2-class plugins and Absolute Camera (mouse
camera rework, improved FOV/crosshair) and DiscordPlugin load on PC;
ModLoader (Manhunt 1 PluginMH precedent, MH2 variants) swaps files from a
modloader folder at runtime. PSP precedent (not ermaccer): PPSSPP 60fps cheat
USA `0x2027F02C: 0x1000FFE2 -> 0x00000000` (NOP a `beq $zero,$zero,-30`
loop branch), "Cheat Status: No issues"; ermaccer's PSP CensorshipPatch is a
.prx plugin (decap/smash/blood-pool/filter) — same feature class as our
already-proven PS2 decap NOP.

## (b) PS2 equivalents — verdicts with ELF evidence

Probe scripts/outputs: `elf_probe.py/.txt`, `elf_probe2.py/.txt` (own code,
read-only on the ELF).

### 1. 60 FPS — PLAUSIBLE, NOT PROVEN. Highest value, highest risk.
- Prior recon (Oct, re-verified counts today): no CP0-Count timer poll, no
  vsync busy-wait; pacing is semaphore/thread based. WaitSema (syscall 0x44,
  thunk 0x3c9860) has 50 callers, SignalSema (0x42) 82; VBLANK_START handlers
  at 0x205f18 (frame counters 0x400aa0/0x4017d0 every vblank) and 0x21ac50.
  PS2SDK `syscallnr.h` independently confirms CreateSema 0x40 / SignalSema
  0x42 / iSignalSema -0x43 / WaitSema 0x44 / AddIntcHandler 0x10.
- No 1/30, 1/60, 33.33ms or 16.67ms float exists anywhere in the ELF as data.
  BUT 1/30 is baked as lui/ori immediates (0x3d088889) at 8 sites
  (0x24fa44, 0x25ac3c, 0x25ad24, 0x28c740, 0x28d6b0, 0x28f554, 0x2a212c,
  0x33efdc; a 9th lui site loads a different low half) and 1/60 once
  (0x3202f8). Several are tiny "multiply by 1/30" helpers — fixed-step
  assumptions exist in code, so unlocking the wait alone may double some
  systems while others (dt-driven) stay correct.
- The exact PSP word 0x1000FFE2 occurs only twice in PS2 .text (0x3a3c34,
  0x3c0758, generic library loops among 234 beq-zero backward branches) —
  no transferable single-NOP found. PC patch is a sleep-timer constant;
  PS2 has no equivalent constant. No PCSX2 60fps pnach for SLUS-21613 found
  in public search.
- Crash/quality risks explicit: 2x game speed (physics, AI reaction,
  execution QTE windows, anim), audio desync, semaphore deadlock if the
  wrong WaitSema is NOP'd (freeze, not just speed), and PS3 netemu EE
  headroom — even a correct 60fps patch may not hold 60 on Richard's PS3
  (PCSX2 already struggles with this title; PC 60fps note says "sped up
  animations"). Route: PCSX2-first hunt for the per-frame WaitSema/counter
  gate (wait-for-2-vblanks shape), pnach prototype, speed/QTE/audio checks,
  only then bake into ISO. Do not blind-NOP WaitSema sites on hardware.

### 2. FOV change — PLAUSIBLE VIA INI KEY, VALUE UNPROVEN. No blind patch made.
- ELF recognises `CAMERA_DEFAULT_ZOOM` (string VA 0x473e40, single xref
  lui 0x31c890) among CAM_* keys, but no retail LVLSETUP.INI in the ISO sets
  it (grep: ELF hit only; CAM_DEFAULT1/CAM_SHAKE_* do appear in INI at ISO
  offset ~1472906153). Units/default/range unknown — guessing a value into
  an ISO would be a blind patch, so none was made.
- Float hunt: no FOV-radians constants (only pi/4, pi/2 in math tables);
  degree-like .data cluster at 0x3f88b4.. (65,65,50,60,170,60,3,4,80,60,40)
  is written by init code ~0x1cc69c and read ~0x1cd890 — a globals struct,
  not proven to be camera FOV. 60.0 appears 15x, 65/70/75/80 once/twice —
  none claimable as FOV without xref-to-camera proof.
- Retail already has a `widescreen` ON/OFF setting (NEOMENU switch, string
  VA 0x46be70, xref 0x29be2c) — aspect handling exists; FOV widening beyond
  that needs the zoom key traced (parser default after 0x31c890) or a PCSX2
  INI experiment. Low crash risk once the key is understood (camera/aim
  coupling is the known side effect, see INI comment below).

### 3. Disable camera shake — FEASIBLE NOW, LOW RISK (prototype staged).
Retail LVLSETUP.INI RECORD CAM_SETTINGS carries all CAM_SHAKE_* amplitude/
frequency/smoothness triples (stand/sneak/sprint/crawl/execution/scripted).
Zeroing amplitudes is a pure INI edit in our proven pipeline.
`prototype_cam_shake_off.txt` has the exact before/after lines. Not built
into an ISO; count how many of the 17 LVLSETUP.INIs carry CAM_SETTINGS first.

### 4. First-person mode — APPROXIMATION ONLY via INI; true plugin mode NOT feasible cheaply.
CAM_POS_OFFSET_FROM_PLAYER is 0.0,-0.01,-3.08 in INI; moving it toward the
head approximates FP, but the INI itself warns "changing the camera settings
breaks aiming (see CAmmoWeapon::GetFiringDirection)". Execution camera,
look-around, weapon viewmodel and collision are separate systems the PC
plugin rewires at runtime. Verdict: INI experiment possible, expect broken
aim/clipping; a real FP mode = large code-cave project, not a patch.

### 5. Free camera / coordinates — NOT pursued (debug-class, dropped by Richard; also large cave-code work).

### 6. Clean headshots — FEASIBLE, MEDIUM. Same class as proven decap gate:
find headshot/explode decision in ELF, gate by weapon class + remove range
limit. Needs weapon-id table tracing; risk is wrong-branch freezes. No
string anchor found ("headshot" absent), so entry is via damage code xref.

### 7. Firearms executions 3 tiers — CODE TOGGLE PLAUSIBLE, ASSETS THE BLOCKER.
PC README itself warns extra assets may be required; retail PS2 tier-2/3
firearm anims were cut early (prior research). Without retail assets this
stays parked — no leaked-beta asset use per boundaries.

### 8. Decals fix — FEASIBLE, MEDIUM. `pictures/decals/` string VA 0x46cc00,
xref 0x2a2b34 anchors the decal system; lifetime/ground-contact kill logic
is the target. Risk: decal pool exhaustion/VRAM if lifetimes extend.

### 9. Restore rats/cockroaches — PLAUSIBLE, MEDIUM-LOW. `cockroach` string
VA 0x4764d8 (xref 0x34e964) sits with CJ_RAT/FXRAT1/CJ_CROW particle names;
`cockroach` also appears in every level's data in the ISO. Likely a spawn/
particle-enable flag or MLS/ENTINST presence question — audit per level
before assuming an ELF gate. Risk: particle budget.

### 10. Skip legal screen / intro — FEASIBLE, LOW-MEDIUM. `legal` FE page
string VA 0x469600, xref lui 0x27c900 in front-end flow code; skip = branch
around page display or NEOMENU flow edit (NEOMENU editing already proven).
Intro movie skip on PS2 = PSS file/flow handling, separate check. Risk:
front-end state machine expecting the page (soft-lock at boot) — PCSX2 first.

### 11. ModLoader / ASI runtime loading — IMPOSSIBLE as-is on retail PS2/netemu; equivalent already proven.
PC loaders need a writable filesystem, DLL injection and a process that
loads external code. Retail PS2 game ELF under PS3 netemu loads fixed IOP
modules from disc, has no plugin directory, no external-file code loading,
and Richard's environment has no homebrew EE loader in the loop. The PS2
equivalent is exactly our pipeline: bake ELF/INI/MLS/asset edits into the
ISO (proven stages 1–7) — every plugin feature above is a bake-in, not a
toggle. Future cave code can be compiled with the open EE toolchain and
injected the same way god/inf-ammo caves were; PS2SDK even ships an ERL
relocatable-library loader, but the retail game will never call it — we
would be the loader, via ISO.

### 12. Absolute Camera (mouse) — N/A on PS2 pad. Discord plugin — already
covered by SaberDiscordRPC. Debug menu — dropped by Richard.

## (c) Open-source PS2SDK — what it gives, what it doesn't

Cloned shallow (headers/docs only, nothing built or run):
- `ps2sdk/` 21 MB, commit f59ffda0353e847c113978693cf4bce13bf6c22b,
  Academic Free License 2.0. EE side: kernel/syscall headers (syscallnr.h —
  used above), libc glue, draw/graph/libgs, dma, packet/packet2, math3d,
  mpeg, font, input, elf-loader/erl, sbv patches, RPC clients: pad
  (libpad.h), memorycard (libmc), fileXio, cdvd, hdd, audsrv/ps2snd,
  keyboard/mouse/multitap, network (ps2ip). IOP side: cdvd, memorycard,
  hdd/fs, usb, sio, sound, network, dev9, security, system modules (IRX
  sources). Common headers: EE/IOP/GS/GIF/VIF/DMA register definitions.
- `gsKit/` 12 MB, commit 19e43bcfb40a1ab76feab170385334122e0fe648 — C
  interface to the Graphics Synthesizer (ee/gs, ee/dma, ee/toolkit).
- Compiler: NOT installed (no mips64r5900el-ps2-elf-gcc / mipsel-ps2-irx-gcc
  on this box, none found in workspace; ps3toolchain is unrelated). ps2dev
  publishes prebuilt toolchain releases and a Docker image; building
  ps2toolchain from source is the heavy path — deferred until a cave-code
  feature actually needs compiled EE code. EE gcc/binutils availability:
  yes, via ps2toolchain-ee/-iop/-dvp prebuilts.
- Official-SDK-only (not obtained, not needed): Sony proDG debugger/
  performance analyzer, official libraries/docs, movie (PSS) encoder,
  licensed RenderWare SDK. None of these are required for our patch work.
- Helps model/texture/movie/ELF work? ELF: yes indirectly — syscall numbers,
  EE register/GS definitions and a future EE compiler for cave code.
  Models/textures/movies: no — DFF/TXD/PSS are RenderWare/Rockstar formats;
  our own parsers (PMLC/TCDT round-trips) remain the tools. gsKit would only
  matter for writing a standalone PS2 homebrew app, not for patching MH2.

## Build order (recommended)
1. Camera-shake-off INI build (prototype staged; count LVLSETUP carriers,
   bake, hardware test with next cumulative build).
2. Skip-legal NEOMENU/branch hunt in PCSX2, then bake.
3. CAMERA_DEFAULT_ZOOM parser trace -> FOV INI experiment in PCSX2.
4. Cockroach/rat per-level audit (data first, ELF second).
5. Clean-headshots + decals ELF hunts (damage/decal xrefs).
6. 60fps: PCSX2 WaitSema-gate hunt + pnach; speed/QTE/audio/netemu-headroom
   verdict before any ISO bake. Biggest prize, do not rush onto hardware.
7. Only if a feature needs real compiled cave code: install prebuilt
   ps2toolchain-ee, compile position-independent EE code, inject via caves.

## Sources
PluginMH2 README (local copy, read-only) + https://github.com/ermaccer/Manhunt2.PluginMH2 ;
https://www.pcgamingwiki.com/wiki/Manhunt_2 ;
https://forums.ppsspp.org/showthread.php?pid=110452 (PSP 60fps cheat);
https://github.com/ermaccer/Manhunt2.CensorshipPatch ;
https://github.com/ThirteenAG/Ultimate-ASI-Loader/releases ;
https://www.nexusmods.com/manhunt2/mods/1/ (Absolute Camera);
https://github.com/orgs/ps2dev/repositories ; PS2SDK/gsKit clones above.
Local: ../README.md ledger, ~/workspace/research_notes/manhunt2-cutcontent-60fps-20261018/report.md,
~/workspace/manhunt2/60fps_recon_rev2.md (prior recon, counts re-verified).
