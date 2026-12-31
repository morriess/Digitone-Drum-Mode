# Drum Mode: building and testing

How to build the firmware, run the emulator tests, and find your way around the repo. Back to the
[README](../README.md).

## Building

You need your own copy of the stock Digitone OS 1.44 `.syx` from Elektron, plus
git, python3 and an m68k cross toolchain (`m68k-elf-gcc` or `m68k-linux-gnu-gcc`;
on Debian/Ubuntu: `apt install gcc-m68k-linux-gnu`).

```
./build.sh /path/to/Digitone_and_Digitone_Keys_OS1.44.syx
```

This fetches [elekloader](https://github.com/irpina/elekloader) at a fixed commit
(core-dn1 5.4, seq-events-dn1 0.1), builds them and the mod in `src/`, checks they
combine, and writes `out/Digitone_OS1.44_DrumMode.syx`, shown as OS version
**D122** on the unit (the label follows the version: D100 = 0.10, D110 = 0.11.0, D111 = 0.11.1, D112 = 0.11.2, D113 = 0.11.3, D120 = 0.12.0, D121 = 0.12.1, D122 = 0.12.2).

## Testing in the emulator

The tests run the real firmware in [digiemu](https://github.com/irpina/digiemu),
press keys and check the MIDI the Digitone sends:

```
git clone https://github.com/irpina/digiemu ~/digiemu
cd ~/digiemu && uv sync && tools/install-patched-unicorn.sh
for t in tests/test_*.py; do
    DIGIEMU=~/digiemu uv run --project ~/digiemu python "$t" out/Digitone_OS1.44_DrumMode.syx
done
```

Each test set takes a few minutes; screenshots land in its work folder. All 18 sets pass on
0.12.2 (2026-12-29, 288 checks; test_reboot with POWER_OFF_IMAGE=1, test_kits_upgrade with
0.11.2's firmware as the old one).

## Layout

| Path | What |
| --- | --- |
| `src/mod.json` | Mod manifest: events it subscribes to, what it needs |
| `src/drummode.c` | The mod |
| `build.sh` | Builds the firmware from your stock OS file |
| `tests/emu_session.py` | Drives the firmware in digiemu: keys, MIDI out, screen |
| `tests/test_live_lanes.py` | The pads: notes, chords, note-offs, FUNC + pad, the corner (21 checks) |
| `tests/test_assign_notes.py` | Setting notes and velocities, saving with the project (21 checks) |
| `tests/test_live_record.py` | Live recording: step timing, chords, playback, no stray stock trigs (15 checks) |
| `tests/test_lane_mute.py` | Lane mutes: playback without muted lanes, chords, the strip (10 checks) |
| `tests/test_strip_playback.py` | The strip blinking on playback, on time; not over menus (11 checks) |
| `tests/test_grid_edit.py` | Lane select, grid editing with pages, the trig key LEDs (26 checks) |
| `tests/test_drum_page.py` | The DRUM pages: knobs set notes and velocities, the pages underneath untouched (15 checks) |
| `tests/test_drum_off.py` | A beat with Drum Mode on, off and on again: what plays, what's kept, step 1 at once (17 checks) |
| `tests/test_other_pattern.py` | Recording and the DRUM pages on a pattern far from A01 (H02) (7 checks) |
| `tests/test_lane_select.py` | A pad selects its lane, its key lit; not in live recording (15 checks) |
| `tests/test_reload.py` | A pattern reload brings back the saved kit; a refused reload changes nothing (7 checks) |
| `tests/test_roll.py` | Ratchets and note repeat: knob E on a held step, four even hits from the first bar; every RPT rate's spacing, with swing 80 too, counted from the press, stopping on release; recorded and played back (32 checks) |
| `tests/test_var.py` | VAR: each drum's own velocity on shared steps, VAR's range, beat-aware, softer or louder, FUNC jumps, repeats varied, kept in the kit; velocities read off the DIN wire (12 checks) |
| `tests/test_reboot.py` | A power cycle: Drum Mode, the notes and mutes come back (POWER_OFF_IMAGE=1 writes the image as the OS does at power-off, then cold boots) (10 checks) |
| `tests/test_kits_upgrade.py` | A project saved by an older Drum Mode opens with its kits: `test_kits_upgrade.py OLD.syx NEW.syx` (5 checks) |
| `tests/test_run_light.py` | The running light on keys 1–16: 16, short and longer lengths, on time, red and steady over the pads (12 checks) |
| `tests/test_stock_keys.py` | Pattern/bank select, chains, held grid steps, FUNC + trig in recording, PTN/BANK LEDs, SCALE menu (33 checks) |
| `tests/test_pattern_settings.py` | Settings per pattern: a new pattern starts off, paste, save/load, the 8-kit limit (19 checks) |
| `debug/` | The debug builds used on the unit in November (patches and a build script; see the debugging log). The patches are against 0.10.x and don't apply to today's source: check out 867334d to build them |
| `docs/MANUAL.md` | The user manual |
| `docs/STATUS.md` | Open bugs, unit test results, known limits, what was fixed |
| `docs/CHANGELOG.md` | The changes per version |
| `docs/DEVELOPMENT.md` | Building, testing, the repo's layout (this file) |
| `ROADMAP.md` | Plans, ideas, decisions to make |
| `docs/design.md` | Design, build plan and findings |
| `docs/debugging.md` | The log of debugging on the unit |
| `docs/ui/` | The screen UI explained, with screenshots |
| `modwerk/` | The Modwerk port in preparation (of 0.11.0): what its base offers against what Drum Mode uses, the plan, the base's emulator test |
| `docs/banner/` | The README banner (water.py) and the manual banner (manual.py), with the scripts that draw them |

## Rules for this repo

- **Never commit Elektron's OS files (`.syx`) or firmware built from them.** Each user builds
  with their own stock OS file. The `.gitignore` blocks `*.syx`, `*.bin`, `*.elemod` and `*.zip`.
- Built firmware is for your own unit only; share the repo (and later the elekloader Shop), not
  a ready-made `.syx`.
