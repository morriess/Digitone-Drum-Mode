# Drum Mode for Modwerk (port working in the emulator)

This folder is for the **Modwerk** version of Drum Mode: a module that links against Modwerk's own
Digitone mk1 base instead of elekloader's core-dn1 5.4 + seq-events. The elekloader version in the
rest of this repository stays the main one (it's in the elekloader Shop).

**Status (2026-11-30): Drum Mode runs on Modwerk's base in the emulator, with our patches to the base.**
Modwerk's base for the Digitone mk1 is a draft ([repeat98/modwerk#2381](https://github.com/repeat98/modwerk/pull/2381),
base 3.0 = interface 2.2, OS 1.43 and 1.44). It lacks the sequencer events, lanes and exports Drum Mode is
built on, so we wrote them as patches for the base ([`base-hooks/`](base-hooks/README.md)). With those, Drum
Mode 0.11.0 builds from the same source as a Modwerk module ([`module/`](module/)) and passes the whole
emulator suite (238 of 238 checks). Not tested on the unit yet, and the patches still need Modwerk's
maintainers to accept them.

**Since then (2026-12-29):** this port is of Drum Mode 0.11.0. Drum Mode 0.11.1-0.12.2 needs one more
thing the base doesn't offer and no patch here adds yet: **`ev_seq_midi`** (the sequencer's MIDI out
before it's queued), with which each drum plays at its own velocity and VAR varies it (0.12). The kits
also grew to 24 bytes (0.12), and 0.11.1's power-cycle fix calls the stock's rows save and writes the
project data gap itself, as core does (OS 1.44 addresses, see [docs/design.md](../docs/design.md)).
Modwerk's Digitone base was merged on 2026-12-08 (beta); patches 01-05 applied cleanly to it then.

## What the base offers, against what Drum Mode uses

Interface 2.2 (base 3.0) has 12 events, 5 tables and 4 exports. Drum Mode 0.11 uses:

| Drum Mode needs | For | elekloader (now) | Modwerk base 3.0 |
| --- | --- | --- | --- |
| `ev_key`, `ev_enc` | pads, pad + knob, knobs E and G, the DRUM page | core-dn1 | ✅ |
| `ev_tick`, `ev_draw` | the UI tick (30 Hz there, 60 Hz in core-dn1), the corner strip, the DRUM page, ROLL/RPT boxes | core-dn1 | ✅ |
| `ev_key_leds` | pads, selected lane, running light, grid LEDs | core-dn1 3.3+ | ✅ |
| `core_pages`, `core_page_shown` | the DRUM page (page 27) | core-dn1 | ✅ |
| `core_menu` | the Mod Menu entry DRUM MODE | core-dn1 | ✅ |
| `core_projdata` | the kits and their pins ("DRMK", up to 168 bytes) | core-dn1 | ✅ |
| `ev_gen_trig`, `ev_fire_notes`, `ev_fire_vel` | playing each drum with its own note and velocity, lane mutes, ratchets | seq-events | ✅ with patch 01 |
| `sq_clock`, `sq_track_info`, `sq_rearm` | running light, playback in the corner strip, track length, rearm after edits | seq-events | ✅ with patch 01 |
| lane parameters (`core_lane_set`, `core_lane_track`, `core_lane_lock`), ids 190 and 191 | per-pattern settings (on/off, mutes, kit number), the ROLL counts per step | core-dn1 5.1 | ✅ with patch 04 |
| `ev_pattern_op` | FUNC + YES / NO: settings follow the pattern, kit pins | core-dn1 | ✅ with patch 02-03 |
| `ev_boot_ui` | setup as the UI starts | core-dn1 | ✅ with patch 02-03 |
| `ev_render_params` | the clock for notes between steps (ratchets, note repeat) | core-dn1 3.3+ | ✅ with patch 02-03 |
| Stock routines called directly | `TRIG_SET`, `STEP_NOTE` (recording), `MIDI_NOTE_ON` / `OFF` (pads), the OS task and semaphore (`src/rtos.s`) | addresses in Drum Mode | works; still needs to be allowed by Modwerk's review, or exported by the base |

Without the patched rows, only the UI parts would carry over (about a third of the code): no playback,
recording, per-pattern settings or ratchets. That is why the patches came first.

Two rules of Modwerk shape the port:
- **No `requires`:** a module can't depend on another (seq-events can't come along). The sequencer
  events have to be in the base.
- **Sites in the base:** a stock spot that several modules want goes into the base as a hook, not
  into a module. (Modules that patch their own sites exist, e.g. KitBank, but the review prefers
  hooks.)

## Progress: writing the missing hooks

Rather than wait, we're writing the hooks Drum Mode needs as patches for Modwerk's base, to offer to its
maintainers: see [`base-hooks/`](base-hooks/README.md).

- **01, the sequencer events (2026-11-30): done.** elekloader's seq-events carried into the base; it builds
  (105 sites) and works in the emulator on OS 1.44 (a test module transposes MIDI track 1 through
  `ev_fire_notes`: C4 plays as C5).
- **02-03, pattern save/reload, UI start and render clock: done**, tested with the same test module.
- **04, lane parameters: done**, tested through Drum Mode.
- **05, a fix found on the way:** the base read elekloader's "variable size" flag on project data as a length
  and hung at boot; it now masks it.
- **Drum Mode on the patched base: done.** `module/` builds it from `../src/` with a few stock addresses as
  defsyms and a 3-line `compat.s`. All 15 emulator test sets pass (238 checks).

To build it: apply the patches to the PR branch, build the base, then
`modwerk/module/build.sh <stock OS 1.44 .syx> <base .elemod> <out .syx>`. The result is for your own unit only.

## The plan

1. **Done:** the hooks as patches, and Drum Mode built from the same source (`../src/drummode.c`) with
   `module/` (defsyms for the stock addresses, `compat.s` for `fw_view`), so both versions stay one code base.
2. **Now:** offer the patches to Modwerk's maintainers in [#2170](https://github.com/repeat98/modwerk/issues/2170);
   adjust to their names and review rules (a Modwerk `build.json` instead of `mod.json`, parameter ids, the
   stock routines Drum Mode calls). Test on the unit.
3. **Module folder for Modwerk's review:** manifest, README, TESTING (emulator results, a hardware
   report from the unit), LICENSE, screenshots of the DRUM page, ROLL/RPT and the LEDs, a thumbnail
   (the Shop's `docs/banner/thumb.py` one fits), measured memory.
4. **Pull request** on repeat98/modwerk, once the base has the hooks.

## Emulator test of the base

The draft's prebuilt base for OS 1.44 (`modwerk-base-digitone-532ae3d0.elemod`), linked with
elekloader against the stock OS 1.44 file and booted in digiemu on 2026-11-30:

- **Base alone:** lint OK (core 3.0, 90 sites, 7772 bytes of RAM). Boots, a synth track plays, page
  keys work, holding a track key shows no Mod Menu (no entries), SAVE PROJECT AS and LOAD PROJECT
  work, no halts.
- **Base + KitBank 0.2.0-experimental:** links (9544 bytes of RAM). The SETTINGS list ends with KIT
  PER BANK and it ticks; PTN + YES on A02 shows KIT LOCKED; after saving and loading the project
  KIT PER BANK is still ticked. No halts.
- **Not covered:** OS 1.43 (no OS file here), the DTIM0 timebase, audio quality of the render
  hooks, and anything only hardware shows.

Posted to repeat98/modwerk#2170. No firmware or Elektron files are kept here; the base comes from
Modwerk's repository.
