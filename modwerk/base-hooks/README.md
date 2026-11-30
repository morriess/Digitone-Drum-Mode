# Hooks for Modwerk's Digitone base (proposals)

Patches against Modwerk's draft Digitone mk1 base ([repeat98/modwerk#2381](https://github.com/repeat98/modwerk/pull/2381),
commit `ccf9699`), adding what Drum Mode needs. They are proposals for Modwerk's maintainers; the base's
licence is GPL-3.0-or-later, and the code carried over from elekloader is GPL-2.0-or-later (compatible).

Apply in a checkout of the PR branch with `git apply modwerk/base-hooks/<n>-*.patch`, then build with
`MODWERK_CROSS=m68k-linux-gnu- node scripts/elemod-base.mjs digitone --out <new folder>`.

| Patch | Adds | Status |
| --- | --- | --- |
| `01-sequencer-events.patch` | elekloader's seq-events 0.1, unchanged except for its three OS addresses (now base.json defsyms): the 8 fire events `ev_fire_step`, `ev_gen_trig`, `ev_fire_trig`, `ev_fire_cond`, `ev_gen_notes`, `ev_fire_notes`, `ev_fire_vel`, `ev_fire_locks`, the exports `sq_clock`, `sq_track_info`, `sq_stored`, `sq_rearm`, 15 sites, OS 1.43 and 1.44 | builds (105 sites, 10.6 KB RAM on 1.44); emulator-tested on 1.44 |
| 02 pattern save/reload (`ev_pattern_op`) | the FUNC + YES / NO workers, from core-dn1 | to do |
| 03 UI start and render clock (`ev_boot_ui`, `ev_render_params`) | from core-dn1 | to do |
| 04 lane parameters (`core_lane_*`, more parameter ids) | per-pattern and per-step mod values in the pattern's lock rows, from core-dn1 5.1 | to do (the largest) |

## The test of 01

`../tests/sqtest/` is a 20-line module that subscribes `ev_fire_notes` and moves every note MIDI track 1
fires an octave up. Linked with the patched base for OS 1.44 and run in digiemu (`../tests/test_seq_events.py`,
2026-11-30): two trigs on MIDI track 1 at the default note C4 (60) play as **72**, the module saw 4 fires,
`sq_clock` runs, no halts.
