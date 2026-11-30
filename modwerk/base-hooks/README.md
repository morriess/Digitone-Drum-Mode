# Hooks for Modwerk's Digitone base (proposals)

Patches against Modwerk's draft Digitone mk1 base ([repeat98/modwerk#2381](https://github.com/repeat98/modwerk/pull/2381),
commit `ccf9699`), adding what Drum Mode needs. They are proposals for Modwerk's maintainers; the base's
licence is GPL-3.0-or-later, and the code carried over from elekloader is GPL-2.0-or-later (compatible).

Apply them in order (01, 02-03, 04, 05) in a checkout of the PR branch with `git apply modwerk/base-hooks/<n>-*.patch`, then build with
`MODWERK_CROSS=m68k-linux-gnu- node scripts/elemod-base.mjs digitone --out <new folder>`.

| Patch | Adds | Status |
| --- | --- | --- |
| `01-sequencer-events.patch` | elekloader's seq-events 0.1, unchanged except for its three OS addresses (now base.json defsyms): the 8 fire events `ev_fire_step`, `ev_gen_trig`, `ev_fire_trig`, `ev_fire_cond`, `ev_gen_notes`, `ev_fire_notes`, `ev_fire_vel`, `ev_fire_locks`, the exports `sq_clock`, `sq_track_info`, `sq_stored`, `sq_rearm`, 15 sites, OS 1.43 and 1.44 | builds (105 sites, 10.6 KB RAM on 1.44); emulator-tested on 1.44 |
| `02-03-pattern-op-boot-ui-render-params.patch` | `ev_pattern_op` (FUNC + YES / NO in the pattern menu: op, pattern index, what), `ev_boot_ui` (once, as the UI task starts), `ev_render_params` (each audio block, about 1500 a second), from core-dn1; OS 1.43 and 1.44 | emulator-tested on 1.44 |
| `04-lane-parameters.patch` | lane parameters from core-dn1 5.1: `core_lane_lock`, `core_lane_track`, `core_lane_value`, `core_lane_set`; ids 182-191 (4 lanes at a time, compact), saved in the pattern's lock rows, cleared with the step and in a new project | emulator-tested on 1.44 (through Drum Mode) |
| `05-projdata-size-flag.patch` | a fix: the base now masks the top bit of a `core_projdata` size (elekloader's `CORE_PROJDATA_VARIABLE`). Without it a mod using the flag clears about 2 GB at boot and the unit hangs after the intro | emulator-tested on 1.44 |

## The test of 01

`../tests/sqtest/` is a 20-line module that subscribes `ev_fire_notes` and moves every note MIDI track 1
fires an octave up. Linked with the patched base for OS 1.44 and run in digiemu (`../tests/test_seq_events.py`,
2026-11-30): two trigs on MIDI track 1 at the default note C4 (60) play as **72**, the module saw 4 fires,
`sq_clock` runs, no halts.

## The test of 02-03

The same module also counts `ev_boot_ui`, `ev_render_params` and `ev_pattern_op` (`../tests/test_hooks.py`,
2026-11-30, OS 1.44): `ev_boot_ui` fires once, about 1500 render blocks a second, FUNC + YES gives op 0 and
FUNC + NO op 1, with the right pattern index.

## The test of 04 and 05: Drum Mode itself

Drum Mode 0.11.0 built as a Modwerk module (`../module/`) and linked with the base plus 01-05 for OS 1.44
(RAM about 66 KB of 128 KB: the base about 46 KB, Drum Mode about 20 KB). The repository's whole emulator
suite (`../../tests/`, 15 sets) passes on it: **238 of 238 checks**, the same as the elekloader build.
