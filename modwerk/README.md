# Drum Mode for Modwerk (port in preparation)

This folder is for the **Modwerk** version of Drum Mode: a module that links against Modwerk's own
Digitone mk1 base instead of elekloader's core-dn1 5.4 + seq-events. The elekloader version in the
rest of this repository stays the main one (it's in the elekloader Shop).

**Status (2026-11-30): not portable yet, waiting for the base's sequencer hooks.** Modwerk's base
for the Digitone mk1 is a draft ([repeat98/modwerk#2381](https://github.com/repeat98/modwerk/pull/2381),
base 3.0 = interface 2.2, OS 1.43 and 1.44). It runs in the emulator on OS 1.44, alone and with
KitBank (see [Emulator test of the base](#emulator-test-of-the-base)), but it doesn't have the
sequencer events, lanes and exports Drum Mode is built on. The maintainer has said these come next,
from the list we posted in [repeat98/modwerk#2170](https://github.com/repeat98/modwerk/issues/2170).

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
| `ev_gen_trig`, `ev_fire_notes`, `ev_fire_vel` | playing each drum with its own note and velocity, lane mutes, ratchets | seq-events | ❌ next |
| `sq_clock`, `sq_track_info`, `sq_rearm` | running light, playback in the corner strip, track length, rearm after edits | seq-events | ❌ next |
| lane parameters (`core_lane_set`, `core_lane_track`, `core_lane_lock`), ids 190 and 191 | per-pattern settings (on/off, mutes, kit number), the ROLL counts per step | core-dn1 5.1 | ❌ (only ids 182–184, no lanes) |
| `ev_pattern_op` | FUNC + YES / NO: settings follow the pattern, kit pins | core-dn1 | ❌ |
| `ev_boot_ui` | setup as the UI starts | core-dn1 | ❌ (could move to the first `ev_tick`) |
| `ev_render_params` | the clock for notes between steps (ratchets, note repeat) | core-dn1 3.3+ | ❌ (`ev_render_in` / `ev_render_out` may serve: to try) |
| Stock routines called directly | `TRIG_SET`, `STEP_NOTE` (recording), `MIDI_NOTE_ON` / `OFF` (pads), the OS task and semaphore (`src/rtos.s`) | addresses in Drum Mode | needs to be allowed by Modwerk's review, or exported by the base |

So the UI parts carry over (about a third of the code), but playback, recording, per-pattern
settings and ratchets need the missing rows. Without them, a "lite" Drum Mode could only offer pads
and a DRUM page: the stock would play the recorded steps as chords at one velocity, without lane
mutes, running light or ratchets. That isn't worth publishing, so the plan is to wait for the hooks.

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
- **02 pattern save/reload, 03 UI start and render clock, 04 lane parameters:** next.

## The plan

1. **Now:** follow the base's next steps; answer questions on the hooks (names, when they fire,
   OS 1.44 first); test drafts in digiemu and on the unit.
2. **When the base has the sequencer events, lanes and pattern-op:** build Drum Mode from the same
   source (`../src/drummode.c`) with a small layer for the names that differ (`modwerk/compat.h`),
   so both versions stay one code base. A Modwerk `build.json` replaces `mod.json`; the parameter
   ids move to the base's range.
3. **Module folder for Modwerk's review:** manifest, README, TESTING (emulator results, a hardware
   report from the unit), LICENSE, screenshots of the DRUM page, ROLL/RPT and the LEDs, a thumbnail
   (the Shop's `docs/banner/thumb.py` one fits), measured memory.
4. **Pull request** on repeat98/modwerk.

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
