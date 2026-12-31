# Drum Mode: status

Open bugs, what's still to check on the unit, the unit test results, known limits and what was
fixed. The changes per version are in the [changelog](CHANGELOG.md). Back to the [README](../README.md).

## Open bugs
- **Trig keys while a menu is open** go to Drum Mode on a Drum Mode track. The SCALE menu uses
  them (handed to the stock in 0.10.2). Checked in the emulator (2026-11-22): PTN + trig (pattern
  copy/clear) is the stock's already (PTN held); the Sound Browser is for synth tracks only.
- **MUTE mode (FUNC + BANK)** on a Drum Mode track: the pads still play (stock: the trig keys play
  nothing in MUTE mode, the track keys mute). *To decide:* keep the pads playing, or leave the trig
  keys to the stock there. *Decide later* (the user, 2026-11-22).
- **STEP RECORDING (RECORD + STOP)** on a Drum Mode track works like GRID RECORDING: the 16 keys
  are the selected lane's steps, no sound (stock: a trig key places its note on the active step and
  moves one step on). *Kept as it is* (the user, 2026-11-22); the drum version is on the list of
  possible additions.
- **The UI froze with the Mod Menu open (emulator only, cause unknown),** in one exact sequence
  of `tests/test_drum_off.py`. *Next:* watch for it on the unit. Details in
  [docs/design.md](design.md) ("Open: a UI hang in the emulator").

## To check on the unit
- **"16T" fits in the RPT box** on the TRIG page (0.11.2's rates; not yet seen on the unit).
- **Beat-aware VAR without the odd soft hit on a beat** (0.12.1: each note now takes its own
  step's velocities; in 0.12.0 a note now and then got the step before's, seen in digiemu).
- **Note repeat with swing:** since 0.12.1 the repeats count from the press (1/4 and 1/8 work on
  the unit); still to try with swing on and with the triplets.
- **0.10.x projects open with their kits** (passes in the emulator; not yet on the unit).
- **The 1.5-second rule (0.9.2):** *Unit (2026-11-24): seems to work; final confirmation later.*
  After a bank pick (BANK + trig 16) the emulator never sent that key's release, so a trig key
  Drum Mode left to the stock counts as released after 1.5 s without events. Check that the trig
  keys come back to Drum Mode after a bank pick, that a chain held past 1.5 s still works, and
  whether a cleaner way exists (the firmware's own held-key state).

## Unit test results
- **0.12.0 (2026-12-29):** VAR on knob H, beat-aware, softer or louder, each drum's own velocity
  on shared steps, repeats and rolls varied, VAR kept over reload and power cycle: all work. Asked
  for: VAR higher, FUNC jumps, repeats counted from the press (1/4 came on 4, 8, 12, 16): in 0.12.1.
- **0.12.1 (2026-12-29):** VAR to 126, FUNC + knob H jumps, repeats from the press (1/4 and 1/8):
  work. With FUNC held the boxes were gone (the stock's FUNC view): drawn there too in 0.12.2,
  which shows them (checked on the unit).
- **0.11.1/0.11.2 (2026-12-28):** settings survive a power cycle, saved and unsaved (the bug
  found on 0.11.0); a pattern reload brings back its own kit (FUNC + NO and RELOAD FROM); ratchets
  (RLL); note repeat works with the new rates, but its timing was off (fixed in 0.11.3, to check).
- **0.10.6 (2026-11-24): all pass.**
  - The running light: keys 1–16, one per step, red for the whole step like the stock's
    playhead (0.10.5 was white and lit half a step, which looked flickery). Looks good next to
    muted lanes.
  - The LFO page says "LFO" (the stock said "LFO (1/2)", counting DRUM as page 2).
  - The DRUM page counter: Drum Notes (1/2), Drum Velocity (2/2) (0.10.4 said 2/2 on Drum Notes
    and nothing on Drum Velocity).
  - One DRUM page, LFO switching Drum Notes and Drum Velocity (0.10.4).
  - A new pattern starts with Drum Mode off and the default notes (0.10.3).
  - Pattern length with the trig keys in the SCALE menu (0.10.2).
  - The stock's pattern and bank LEDs while PTN or BANK is held (0.10.1).
  - Pattern chains, the manual's way: hold PTN, press the first pattern's key, release PTN, keep
    that key held and press the next ones (manual 10.10.1).
  - The ROOT box on a held step shows the right note.
- **0.10 (2026-11-22):** passed: boot, pads, live and grid recording, held-step locks, running
  light, lane strip, DRUM pages, mutes, FUNC + trig keys in recording, settings per pattern,
  copy/paste, FUNC + NO reload, save/load, synth tracks. Found: the PTN/BANK LEDs, pattern
  length in the SCALE menu, settings that looked global across patterns (all fixed above).

## Known limits
- A **NOTE lock** on a drum step changes its notes; a **velocity lock** is kept, but Drum Mode
  plays each drum at its own velocity (with its VAR), so it has no effect.
- **At most 8 kits** per project (`KIT MEM FULL`; 10 until 0.11; 5 in the firmware with DigiArp), and 8 saved pattern tracks keep
  their kit pinned (`PINS FULL`: the oldest goes), and the per-pattern settings take one of a
  pattern's 80 lock rows.
- **Saving on the stock OS** drops Drum Mode's settings (the steps stay).
- **Pattern copy/paste with PTN + trig key** (then RECORD / STOP) copies the steps, but not the
  Drum Mode settings; FUNC + RECORD / FUNC + STOP copies both. (The trig keys go to the stock
  there, PTN held.)

## Fixed

Details in the [debugging log](debugging.md) and the [design notes](design.md).
- **After a power cycle Drum Mode was off and the notes the defaults** (found on the unit in
  0.11.0, fixed in 0.11.1, checked on the unit). The Digitone boots from a copy of the project it
  keeps in RAM and writes at power-off; the stock writes its own edits into it, but Drum Mode's
  per-pattern settings (core's lanes) never got there and its kits only at SAVE PROJECT. Now the UI
  tick writes both in, four times a second. Test: `tests/test_reboot.py` (with POWER_OFF_IMAGE=1
  it writes the power-off image as the OS does, then cold boots).
- **A pattern reload brought back the wrong kit** (found on the unit in 0.10.6, fixed in 0.11.0,
  to check). Patterns keep only their kit's number, so a saved pattern's kit could be changed or
  reused afterwards, and a reload gave Drum Mode off or another pattern's newest kit. Now a pattern
  save pins the kits it points to (never edited in place or freed: an edit makes a copy), at the
  cost of two kits (8 instead of 10, for room for 8 pins). Also: core reports a reload before the
  stock's checks, and 0.10 let go of the kits at once, so even a reload the stock refused ("Prj must
  be re-saved!") lost the pattern's kit; 0.11 swaps the kits only once the pattern is read back.
- **"Drum Mode off" on screen and the track unusable** (0.10, 2026-11-22): not a bug. It was the
  DRUM page on a track without Drum Mode (the page stays when you switch tracks), which shows
  `DRUM MODE IS OFF` and takes no knobs. Press another page key or turn Drum Mode on (the user,
  2026-11-24).
- **The DRUM page counter** and the LFO page's "(1/2)" (0.10.5, 0.10.6); the running light white
  and flickery (0.10.6).
- **The ROOT box on a held step** was planned to show the selected lane's note; on the unit
  (2026-11-24) it shows correctly.
- **The DRUM pages clashed with other mods' pages** (0.10.4). The Digitone mk1 has four mod
  pages (27–30): core takes 30, machines-dn1 28 and 29, CTRL-PLUS 29, DigiTables 27 (OS 1.43
  only). Drum Mode used 27 and 28, so it couldn't be combined with machines-dn1. Now Drum Notes
  and Drum Velocity share page 27 (LFO on Drum Notes switches to Drum Velocity), and Drum Mode
  links with machines-dn1 0.6, Filter-FX and CTRL-PLUS.
- Recorded beats didn't play back on the unit: written into another pattern's data (0.8.2,
  confirmed on the unit).
- The DRUM pages came up empty and the corner strip vanished after picking a pattern with BANK
  or PTN: an empty firmware view stayed on top (0.8.3).
- Pattern and bank select, chains and held grid steps didn't reach the stock on a Drum Mode
  track (0.9.2); FUNC + pad muted a lane while recording (0.9.3).
- Step 1 after PLAY followed the setting from before a change made while stopped (0.9.4).
- Per-pattern settings weren't saved: the first design didn't fit core's 480 bytes of project
  data (redone before release, 0.10).
