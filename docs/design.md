# Digitone DrumMode: design groundwork

As of 2026-11-15. Living version of this document: https://claude.ai/artifact/GM6crrTZ1ZKSKXTZcRedJm

## Goal and scope

DrumMode turns one Digitone mk1 MIDI track into a drum track with up to 8 lanes,
each lane sending its own note on that track's single MIDI channel. The point is
to make playing and programming several drum notes at once easy, with clear
visual feedback of which lanes trigger.

**In scope for the first version**

- Up to 8 lanes per drum-mode MIDI track (kick, snare, hats and so on), each with its own MIDI note.
- All lanes send only on the MIDI track's own channel.
- Live playing: trig keys play lanes, several at once.
- Step programming: the 16 trig keys show and edit the selected lane's steps.
- Visual feedback: the screen shows all lanes and flashes a lane when it fires.
- Saved with the pattern, like normal trigs.

**Out of scope for now**

- More than 8 lanes, or lanes on different channels.
- Per-lane track length or speed (BeatStep Pro style polyrhythm).
- Changes to the synth tracks 1–4.
- Digitone II and Digitone Keys-specific features. Target is Digitone mk1 on OS 1.44.

## Inspiration: Digitakt and BeatStep Pro

Both machines show one lane (or track) at a time on the 16 step keys, and use a
modifier to pick which one. DrumMode borrows that, and adds a whole-pattern view
on the screen.

| | Digitakt | BeatStep Pro drum sequencer | DrumMode takes |
| --- | --- | --- | --- |
| Lanes | 8 audio + 8 MIDI tracks, one shown on the trig keys at a time | 16 drum instruments on one track, on the pads | 8 lanes on one MIDI track |
| Picking a lane | Hold TRK, press a trig key | Drum + pad selects an instrument without triggering it | Hold a modifier, press trig 1–8 |
| Step keys | Show the selected track's trigs | Show the selected instrument's steps | Show the selected lane's steps |
| Live play | Trig keys play the active track | Pads play each instrument | Trig 1–8 play the 8 lanes at once |
| Muting | Mute mode per track | Drum + Mute + pad mutes one drum track | Modifier + key mutes a lane |
| MIDI | One channel per track | The drum track sends on one channel, with a note per instrument | One channel, a note per lane |

## How it works for the player (the original plan)

The plan as written before building; what was built is in the [manual](MANUAL.md) and the
[UI additions](ui/README.md) (lanes are picked with the pad or TRIG + pad, the DRUM pages sit
behind LFO, mutes are FUNC + pad, and the screen grid is still a nice-to-have).

1. **Turn it on.** Select a MIDI track (A–D) and use a shortcut to toggle DrumMode.
2. **Pick a lane.** Hold the modifier and press trig 1–8 to select lane 1–8, without sounding it.
3. **Program steps.** In GRID mode the 16 trig keys show the selected lane's steps. Press a key to toggle that step for this lane only.
4. **Play live.** In KEYBOARD mode trig 1–8 play the 8 lanes, each its own note. With LIVE REC on, hits are recorded into their lanes.
5. **Set up lanes.** A DRUM page sets each lane's note and default velocity with the encoders.
6. **Mute a lane.** Modifier + another key toggles a lane's mute.

**Visual feedback**

- Screen: an 8 × 16 grid, one row per lane. Selected lane highlighted, moving playhead, a lane's name flashes when it fires.
- Trig keys: lit for the selected lane's steps; the playing step blinks as usual.
- In KEYBOARD mode, keys 1–8 light up as their lane fires.

## Data model and MIDI output (as built, 0.10)

| Item | Per | Where | Notes |
| --- | --- | --- | --- |
| Lane steps | pattern, track, step | the stock pattern data | a normal MIDI trig; the step's notes (a note + 7 intervals, the stock's chord) are the lanes on it |
| Lane notes and velocities | kit | project data "DRMK" | up to 8 kits of 8 notes + 8 velocities (10 until 0.11), plus 8 pins for saved patterns' kits; default GM map: 36 kick, 38 snare, 42 closed hat, 46 open hat, 39 clap, 45 low tom, 50 high tom, 49 crash |
| Kit number, lane mutes, Drum Mode on/off | pattern, track | core lane parameter 191, saved with the pattern | 0x2000 set, 0x1000 on, kit << 8, mutes (bit per lane) |
| Selected lane | track | project data "DRMK" | |

- All lanes send on the MIDI track's channel, nothing else.
- On a step, all active and unmuted lanes fire together, up to 8 notes.
- Note length: the trig's own length (LEN); note-offs are always sent.
- One velocity per step (the sequencer gives a step one): the loudest of its unmuted lanes.

## Technical feasibility

| Need | Building block | Status |
| --- | --- | --- |
| Fire up to 8 notes on a MIDI track step | seq-events-dn1: up to 8 notes per step; generated trigs | Exists |
| Live play: trig keys send lane notes | Keyboard note hooks (0x4003b198 / 0x4003b26e, OS 1.44) | Proven by DigiArp |
| Trig LEDs per lane | core-dn1 `ev_key_leds` (since 3.3) | Exists |
| DRUM page with encoders | core mod pages and knobs | Exists |
| 8 × 16 grid on screen | custom drawing on a mod page | To investigate |
| Lane settings saved with the project | core project data (480 bytes shared by all mods) | Fits (~70 bytes) |
| Lane steps saved per pattern | trig + mod parameter (core 5.1 lane parameters) | Main design question |

**Saving the lane steps.** Keep a normal trig on every step where at least one
lane plays, and store which lanes play as two mod parameters on that trig (a
p-lock value holds about 7 bits). Patterns then save, load, copy and clear like
stock. To verify: copy/paste behaviour of those parameters.

**Combining with DigiArp.** The Mod Shop's DigiArp is built on core 4.1 and names the MIDI
senders `fw_note_on`/`fw_note_off`, which core 5.3 now exports for other routines. Rebuilt with
those two names changed, it goes into one firmware with Drum Mode: see
the fork [morriess/Digitone-MIDI-Arpeggiator, branch core-5.3](https://github.com/morriess/Digitone-MIDI-Arpeggiator/tree/core-5.3) (emulator-tested,
both mods' tests pass; until 2026-11-19 the folder digiarp-core5 in this repo).

## Open questions (answered)

- *Which drum machine, which notes?* Any: the lanes start on the GM drum notes and each lane's
  note can be set (pad + A, the Drum Notes page).
- *One velocity per lane, or an accent lane?* One velocity per lane (pad + B, the Drum Velocity
  page); a step with several lanes plays at the loudest. No accent lane.
- *Which modifier for picking a lane?* TRIG held + pad (0.7), and since 0.9 the pad itself.
- *Note length?* The trig's own length (the track's LEN), as any MIDI trig.
- *DigiArp and Drum Mode in one firmware?* Yes, with DigiArp rebuilt on core 5.3: the fork
  [morriess/Digitone-MIDI-Arpeggiator, branch core-5.3](https://github.com/morriess/Digitone-MIDI-Arpeggiator/tree/core-5.3).
- *License?* GPL-2.0-or-later, as elekloader and DigiArp.

## Build plan

1. **Groundwork.** Build setup on core 5.x, an empty mod that loads and changes nothing. *Done.*
2. **Live lanes.** Trig 1–8 send the 8 lane notes. *Done, tested in digiemu (20 checks).*
   **0.3 adds:** hold a pad + turn A/B to set its note/velocity; the drum map and on/off state
   are saved as project data "DRUM" (pulled forward from milestone 4; 21 more checks).
   **0.4 adds live recording** (milestones 3 and 4 by another route, below; 15 more checks).
   **0.5 adds lane mutes:** FUNC + pad; seq-events' notes stage drops muted lanes' notes from each step
   the sequencer plays (a step left with none plays nothing); saved in project data (10 more checks).
   **0.6:** the lane strip blinks as the sequencer plays each lane (a step's lanes, seen when it is
   fired, blink at the next fire, when it plays), and the corner is drawn only on the parameter pages
   (the view on top has the page class's vtable, 0x401c3f34 in OS 1.44), not over menus (11 more checks).
   **0.7 is milestone 5:** TRIG (page key) + pad selects a lane; in GRID RECORDING the 16 trig keys toggle
   the selected lane on the shown page's steps (added as live recording adds a note, removed by rewriting
   the step's notes, the trig going with the last); the trig key LEDs show the selected lane in GRID
   RECORDING and the pads (held, playing, muted) outside it (26 more checks).
   **0.8 finishes milestone 7:** two DRUM pages (mod pages 27 and 28) behind the MIDI tracks' LFO key,
   knobs A–H = lanes 1–8, Drum Notes and Drum Velocity, drawn by Drum Mode over empty knob boxes and
   edited through ev_enc while shown (15 more checks).
3. **Lane playback.** Steps fire lanes through the sequencer hook (hard-coded test pattern).
4. **Lane storage.** Lane steps in the pattern, drum map in the project.
5. **Grid editing and LEDs.** Lane select, step toggling, per-lane LEDs. *Done in 0.7.*
6. **Screen grid.** *Nice to have, not scheduled.* The LEDs show one lane, the strip shows what plays;
   a grid would add the whole pattern at a glance. A full-screen grid needs its own view and costs the
   page underneath, so the lighter idea is an overview drawn only while TRIG is held (the lane-select
   key), with the selected lane highlighted. Decide after testing 0.7 on a unit.
7. **Polish.** Lane mute, DRUM page, LIVE REC; then decide on v2. *Done: 0.5, 0.8, 0.4.*
   *Nice to have:* revisit the DRUM pages after hardware use (where they sit, layout, what they show);
   0.8's version stands until then.
   *Nice to have:* drum kit presets (a track's 8 notes, velocities and mutes, about 17 bytes). Within a
   project: N kit slots in the "DRUM" project data (it shares 480 bytes with other mods; a variable-size
   block, core-dn1 4.2's CORE_PROJDATA_VARIABLE, would only save the slots in use), with save/load from
   the Mod Menu or a DRUM page. Across projects: core-dn1 has no storage outside the project (the
   Octatrack's core has card files and battery RAM, the Rytm's sound/kit/global slots; the Digitone mk1's
   only the project's 480-byte gap), so that needs either a new core feature or a SysEx dump/receive of
   a kit through the computer.
   *Improvement:* select a lane by pressing its pad alone (1-8), its key lit; GRID RECORDING then
   places and shows that lane's trigs only (today: TRIG + pad selects); the pad still plays its drum,
   and during live recording it doesn't select. See the README.
   *Improvement:* Drum Mode's settings (on/off, notes, velocities, mutes) per pattern and per track instead of
   one set for the project. See the README.
   *Nice to have:* synth tracks (T1–T4) as Drum Mode tracks, for up to 8 drum tracks. Not more tracks:
   the pattern (8 × 976-byte tracks), the project format, the track keys and the screens all assume
   4 synth + 4 MIDI, and a project with more would stop loading on the stock OS. The stock OS never
   sends a synth track's sequence as MIDI (only live trig keys), so Drum Mode would do it: in
   ev_fire_notes on tracks 0–3 with Drum Mode on, keep the step's notes and drop them from the voice
   (notes[0] = -1), then send them as MIDI on a channel of the track's own (a per-track setting in
   the "DRUM" block, as synth tracks have no MIDI Source page). Problems to solve:
   - **Timing.** ev_fire_notes runs one step before the step plays (measured for the strip, 0.6), so
     the notes must be held and sent at the play moment, which needs a timer at sequencer resolution
     (fw_timeline gives the time; the send could ride ev_gen_trig of the next step, as the strip's
     blink does, but that is a 16th's resolution, not the step's microtiming or swing).
   - **Note-offs.** The trig's length (from the step or the track) decides when to send note-off;
     the voice's own gate doesn't run once its notes are dropped.
   - **UI.** The DRUM pages live behind the MIDI LFO page; synth tracks need their own place (and a
     channel setting), and the corner and LEDs must treat tracks 0–3 like 4–7.
   - **Cost.** The synth track's sound is lost while it is a drum track; nothing else changes for
     the Digitone's 4-voice engine. CPU and MIDI bandwidth are no concern.
   **Variant: a synth track as a normal MIDI track.** The same mechanism without the lanes: the synth
   track's steps (note, chord notes, velocity, length) sent as plain MIDI notes on its own channel, so
   T1–T4 can drive any external synth, for up to 8 MIDI tracks. Timing and note-offs are the same
   problems; it needs less UI (a channel, an on/off), but it has no MIDI CC/program pages of its own,
   as the stock MIDI tracks do. A synth track's p-locks of synth parameters wouldn't translate to MIDI.
   Possibly a separate mod sharing the code, since it isn't drum-specific.
   Waits for hardware testing of 0.8: the timing must be checked on a unit with a real drum machine.

## Findings while building

- **Turning it on.** v0.2 toggles Drum Mode from the Mod Menu (DRUM MODE), and then the trig
  keys are pads on that track whatever the GRID/KEYBOARD state. Tying pads to KEYBOARD mode
  needs the firmware's KEYBOARD flag, which core does not export; the KEYBOARD key is code 3,
  so the flag can be found in digiemu by diffing memory around a KEYBOARD press. Decided in
  0.7: the pads play in both modes; grid editing happens in GRID RECORDING instead (below), which is
  where the stock's trig keys place trigs too. (KEYBOARD on: byte +0x167 of the recorder's state.)
- **Sending notes.** The stock KEYBOARD dispatcher (0x4003b198) plays a MIDI track's note
  through 0x400eae5c, which core exports as `fw_note_on(track, note, vel, source, skip, sound)`
  (tracks 4–7 are MIDI A–D). Drum Mode calls it with source 0x40, as the trig keys do.
- **Key LEDs (0.7).** `ev_key_leds` gives the LedManager; the setter is 0x40016e62 in OS 1.44,
  `set(mgr, led, layer, colour)`, found through DigiArp MIDI (which lights the KEYBOARD key with it)
  and matching Modwerk's notes for the Digitakt II's `fw_led_set`. It refuses an LED already set this
  frame, so what a handler sets before the stock views stays. The trig keys are LEDs 1–16 (code − 25).
  Colours are palette indices: 2 dark, 3 red (a stock trig), 5 dim red, 20 white, 21 the stock's
  dim white. A mod asks for an LED frame by setting the view controller's byte +0x21 (ev_tick's ctrl).
  digiemu decodes the panel's LED stream (emu/panelleds.py), which the tests read.
- **GRID RECORDING and pages (0.7).** GRID RECORDING is byte +0x168 of the recorder's state
  (`*(0x419f0dd8)`), valid while +0x161 is set (the stock getter 0x400adcb4); +0x169 is live recording.
  The page the trig keys show is the long at 0x41368ce8 (0 = steps 1–16), found by diffing memory
  around PAGE presses on a 48-step track; the stock's own trig key then sets step 16 × page + key.
- **MIDI track channel.** A MIDI track's CHAN is off in the default project ("Func+Press to
  enable" on its SRC page); with it off nothing is sent, stock or Drum Mode.
- **Live recording (0.4).** Recorded hits are stored as stock MIDI trigs: a trig plus the step's 8 note
  slots (slot 0 the note, 1–7 intervals), the stock's chord format, written with the stock's setters
  TRIG_SET (0x4003673a) and STEP_NOTE (0x40035858) on the track's edit object (fw_project + 0x11f4 +
  0x58 × track). So the lane-parameter storage planned above was not needed: patterns save, copy and
  clear the hits like any trig, and the stock sequencer plays them. Live recording is byte +0x169 of the
  object a global at 0x419f0dd8 points to (the stock's getter 0x400addc8). A hit's step: the sequencer
  fires a step one step before it plays (measured in digiemu), so the playing position is the last fired
  step − 1 plus the time since its fire; the hit goes to the nearest step.
- **Bypassing the stock recorder.** The live note routine (fw_note_on) queues every note for the stock's
  recorder (0x400f050e), which recorded the pads again on steps of its own. From 0.4 the pads send
  MIDI through the port switch's note senders (0x400ee232 / 0x400ee29e) on the MIDI track's channel,
  read from the sequencer's MIDI track state (0x419c5b30 + 158 × track + 38; CHAN on: bit 0 of
  0x419c5b10 + 4 × (186 + track)).
- **The sequencer needs the audio engine.** In digiemu the Digitone's sequencer only runs with audio
  on (it is clocked by the render), so recording and playback tests start the session with audio.
- **DRUM pages (0.8).** The firmware's 26 page records sit at 0x4136c558 + 44 × index in 1.44 (short title,
  title, 8 knob ids, kind); the MIDI tracks' pages are 19 TRIG, 20 MIDI Source (on both SYN1 and SYN2),
  21 CC Value (FLTR), 22 CC Select (AMP), 23 LFO. A mod page after 20 stops FUNC + push A from turning CHAN
  on (measured in digiemu; after 19, 21 and 23 it works), so the DRUM pages follow 23. The pages' knob ids
  are 0, so Drum Mode needs none of the 10 mod parameter ids other mods share; it draws the cells itself
  and takes the knobs in ev_enc. core_page_shown compares against the one view core noted in the
  descriptor, so Drum Mode reads the shown view's page list itself (Brain +0x54/+0x5c, page manager +8,
  view +0xc0, list +124/+128, current +144; core-dn1's pages.s and lists.c).
- **Drum Mode off (tested 2026-11-17, tests/test_drum_off.py, 17 checks).** A beat programmed in
  GRID RECORDING (kick 1, 5, 9, 13; snare 5, 13; closed hat every odd step), kick velocity 90,
  snare 70, hat muted; two bars played after each change, at the project's 86 BPM:

  | | Step 1 | Steps 2–16 |
  | --- | --- | --- |
  | On, 1st bar after setting mute/velocities | kick + hat at 100 (old) | kick ×3, snare ×2, all at 90; no hats |
  | On, 2nd bar | kick at 90 | the same |
  | Off, 1st bar | kick at 90 (old) | kick ×3, snare ×2, hat ×7, all at 100 |
  | Off, 2nd bar | kick + hat at 100 | the same |
  | On again, 1st bar | kick + hat at 100 (old) | as "On" |
  | On again, 2nd bar | as "On, 2nd bar" | as "On" |

  - Turning off changes only the enabled bit: the pattern data (all 64 steps) is byte-for-byte the
    same, and the stock OS plays it: the same notes, mutes not applied, every note at the trig's
    velocity (the track's VEL, 100). Mutes, notes and velocities are kept for turning it back on.
  - With Drum Mode on, a step plays at its loudest unmuted lane's velocity (steps 5 and 13: kick 90
    over snare 70), since a MIDI trig has one velocity.
  - **Step 1 of a run follows the state of the run before.** The sequencer prepares a step one step
    early, and step 1 of a new run when the previous run stops (or earlier), so ev_fire_notes and
    ev_fire_vel see it then, not at PLAY. A change made while stopped (on/off, a mute, a velocity)
    reached step 1 only from the following run. *Fixed in 0.9.4:* after such a change Drum Mode calls
    seq-events' `sq_rearm(1 << track)`, which has the sequencer prepare step 1 again at the end of the
    UI tick while stopped; the first bar after each change now plays the new way.
  - With Drum Mode off, trig key 1 sends nothing while stopped outside KEYBOARD mode (the stock's
    GRID mode), as on any MIDI track.
- **Open: a UI hang in the emulator.** In one exact sequence of test_drum_off.py (the full beat,
  two bars on, Drum Mode off, two bars, trig key 1, then the Mod Menu with YES straight after
  letting go of the track key), digiemu's UI task stopped with the Mod Menu open: no more UI
  ticks, draws or key events, while the sequencer and audio ran on. It happened every time in
  that sequence (fresh emulator folder too), but not with a 300 ms pause before YES, not without
  the trig key press, and not in shorter scripts with the same steps (with or without Drum Mode
  ever on), so the cause isn't known: it may be the emulator, the core's Mod Menu, the stock OS or
  Drum Mode. The test now pauses before YES. Worth watching for on the unit: the Mod Menu stops
  responding (YES, NO and page keys do nothing). tests/emu_session.py's `trace=` counts handler
  entries from boot (hooks added later never fire for code already translated), which is how this
  was found.

- **One set of track edit objects per pattern (the 0.8 bug on the unit).** The project holds a
  set of track edit objects for each of the 128 patterns (`fw_project + 0x11f4 + 0x38c *
  pattern + 0x58 * track`); their data pointer (+16, what method 10 returns) points into their
  own pattern, and the stock edits through the active pattern's set. Every emulator test ran on
  A01, where the first set is right, so the bug only showed on the unit (on H02): recording went
  into A01. 0.8.1 took A01's or A02's set (it fixed an A02 test, not the unit); 0.8.2 takes
  the active pattern's, checked by its data pointer. Lesson: test on a pattern far from A01.

- **An empty view over the page after a pattern pick (0.8.3).** Picking a pattern with BANK or
  PTN leaves one of the firmware's permanent views (first word 0x401c3cf0, built at boot by
  0x400af2ec) on the main view stack above the page; it draws nothing, so the page looks normal,
  but fw_view() returns it. Drum Mode only drew while the page class (0x401c3f34) was on top, so
  on such a pattern it drew nothing: DRUM pages empty, corner strip gone (seen on the unit on H02).
  0.8.3 walks the stack (MainScreen at 0x419f0e50, head +0x54, top +0x58, next +4, view +8) past
  that view. Again a pattern-dependent bug the A01-only tests missed.

- **Leaving the trig keys to the stock (0.9.2).** Measured in digiemu: after a press of PTN or
  BANK the stock pushes a select view (first word 0x401c68dc) on top of the main stack until a
  pick, NO or its four seconds; with PTN held there is no view, the key itself says it. The
  stock's bank select swallows the release of the bank's trig key, so a key Drum Mode left to the
  stock counts as released after 1.5 s without events (a held key repeats every ~0.1 s). *To check on the unit:*
  whether the release really goes missing there, chains held past 1.5 s, and a cleaner way (the
  firmware's own held-key state) instead of the timer. The
  stock's GRID RECORDING: a trig key on an empty step places a trig on press; on an existing trig
  a quick release removes it, a release after a long hold (the key's REPEAT) or an edit keeps it.
  Drum Mode adds the lane on press, lets the stock see the press (an existing trig to it), and
  before a quick release replays the key to the stock with REPEAT set (`fw_brain_key`, a 32-byte
  copy of the event: the stock reads up to +20), so the stock keeps the step and Drum Mode takes
  only its lane out. Track data: velocity locks at +128 + step, micro timing at +256 + step.

- **Settings per pattern (0.10).** Core keeps all mods' project data in the gap of the project's
  storage block between its header and first record (0x20-0x200: 480 bytes, 'ELKP', then per block
  tag, size and bytes; a block that doesn't fit is left out of that save). DigiArp's block is 264
  bytes (+8), so 128 patterns' settings (about 9 KB) can't fit: a first try saved nothing. Instead
  each pattern keeps its tracks' on/off, mutes and kit number in one core lane parameter (id 191,
  CORE_LANE_NOLOCK, 0-0x3fff: 0x2000 set, 0x1000 on, kit << 8, mutes; core saves the 8 tracks'
  values as one lock row of the pattern), and the project keeps up to 8 kits (10 until 0.11) with use counts (pattern tracks and saved-pattern pins) in a
  variable block "DRMK" (20 + 16 per kit, at most 180 bytes; with DigiArp 468 of 480). A mod can
  read only the playing pattern's lane values, so FUNC + RECORD keeps the copied pattern's settings
  in RAM, and a paste is confirmed by comparing the 8 tracks' data. Core's ev_pattern_op marks a
  FUNC + NO reload; the use counts are dropped before it and taken again from the reloaded values.
  A pattern without a value takes dm (the pattern played before) in the UI tick; at interrupt level
  pattern_follow only reads.

- **The power-up copy (0.11.1).** The Digitone boots from the stored form of the project it keeps in
  RAM (0x40555ff4, the settings head before it at 0x40555ee4; 0x2a7514 bytes), written raw to the
  +Drive at power-off (0x400a8182, sectors 0x7a000 / 0x7c000) and imported at boot (0x400a8360 reads it,
  0x40084ef4 imports it through core's hooked import). The stock writes each of its own edits straight
  into that copy (a trig: 0x40008e1c); a full SERIALIZE into it happens only at boot, and SAVE PROJECT
  refreshes just its head (SERIALIZE(.., 0, 0x20): core's project data gap). So the lane rows never got
  there and DRMK only at a save: after a power cycle Drum Mode was off with the default notes. The UI
  tick now writes both in every 16 ticks: the active pattern's rows with ROWS_SAVE (0x400090f2, so core
  adds the lanes) at +0x2084 + 0x4800 p (the stored pattern + 0x1e84), and the gap, stamped as core does
  from its core_projdata table. digiemu doesn't switch off: tests/test_reboot.py (POWER_OFF_IMAGE=1)
  writes the image as 0x400a8182 does and cold boots (`Digitone.reboot`).

- **Each drum's velocity and VAR (0.12).** The sequencer's MIDI out passes core's ev_seq_midi, one
  3-byte message per note, before it goes into the engine's buffers; a velocity changed there reaches
  DIN (the harness's take_midi logs the notes before it: read `din_sent`). dm_fire_notes decides each
  lane's velocity with VAR (amount 0-63 in steps of 2, VAR_BOTH up or down, VAR_BEAT a quarter on steps
  0, 4, 8, 12) and keeps it with the fire's time in a ring of 4 per track; dm_seq_midi gives a note the
  newest step fired more than 1/16 step before it. A step's notes go out as the next step fires, just
  before or just after it, so 0.12.0's play/next pair swapped at the fire now and then gave a note the
  step before's velocity (0.12.1). Rolls vary each hit as they're queued, repeats each repeat. Kits
  are 24 bytes since 0.12 (kits version 3: notes, velocities, VAR); version 1 and 2 blocks are moved up
  at load (tests/test_kits_upgrade.py). Beside DigiArp only 5 fit the gap (a combined build sets
  MAX_KITS 5); packing them is on the plans.

- **Note repeat (0.11.2-0.12.1).** Rates 1/4 to 1/32 with triplets, in the track's steps. The step
  length is fixed at the press: the last two intervals averaged (swing cancels over a pair) and rounded
  to a track speed's step (TIMELINE_16TH at 1X); 0.11.2 re-measured one swung interval at every tick.
  Since 0.12.1 the repeats count from the step the press falls on (the nearest on the steps' grid): the
  beat grid of 0.11.2 put 1/4 on steps 1, 5, 9, 13 in digiemu but on 4, 8, 12, 16 on the unit.

## What the emulator can't show

Everything above was tested in [digiemu](https://github.com/irpina/digiemu). Its own docs
(README "Not yet", docs/STATUS.md "Known limits", docs/FIRMWARE-CHECK.md "What none of it can
see", at commit 6f2d619) list what it doesn't model. The parts that matter for Drum Mode:

- **Tasks never wait.** digiemu satisfies every sem_pend at once (longrun.py), and never called
  dm_render (ev_render_params) in a probe, so Drum Mode's note task busy-loops there and sends on
  time. On the unit the task waits for dm_render, so repeats and roll hits leave at that hook's rate.
- **The power cycle**: see the power-up copy above.

- **The second processor (firmware section 8, an ARM) never runs**, but it turns out not to be
  on the DIN MIDI path. In OS 1.44 the main CPU sends MIDI out itself: the pads' notes (port
  switch 0x400ee1a6) and the sequencer's MIDI tracks (its two buffers, flushed at 0x400f37ce by
  OUTPUT TO's bits at 0x419c5df4) both end in the same two drivers. DIN is 0x40002a3a, the main
  CPU's UART9 (0xEC074000) fed by eDMA channel 37 from a 4 KB ring; USB is 0x40004bcc, which
  sends only when the USB link is configured (0x40529244 = 1) and writes the main CPU's USB
  controller (0xFC0B0000). digiemu models UART9, and the tests can read the bytes on the wire
  (`din_sent`). Replaying the user's session (four kicks on 67, live recorded, then PLAY): the
  DIN wire carries `90 43 55` on steps 3, 6, 9 and 12 and each note-off 174 ms later (a 1/16 at
  86 BPM). So the emulator has checked the path to the DIN jack, not just to the main CPU's
  hand-over. USB MIDI is not modelled (the link is never configured).
- **Waits on MIDI and USB hardware are faked** (`unblock` in emu/longrun.py): where the
  firmware waits for that processor, the emulator lets it go on.
- **The OS starts without its boot flags.** On the unit the bootstrap passes the OS
  0x00140000, stored at 0x401F55C0 and tested in more than twenty places; the emulator's direct
  start passes 0. Code that branches on those flags may take another path on the unit.
- **Interrupts and timing are approximated:** the interrupt controllers' masks aren't modelled,
  and forced reschedules are stood in for. Timing-sensitive behaviour (task order, races) may
  differ on the unit.
- **No caches** are modelled, so a cache/DMA coherency problem can't show.
- **The Digitone runs as a plain Digitone** (no Digitone Keys keyboard), and only the keys a
  test presses are exercised.

So a pass in the emulator means the logic on the main CPU is right, up to the DIN jack. It says
nothing about USB MIDI, the boot flags' paths, or timing on the unit: those need the unit itself,
ideally with a MIDI monitor on the computer (e.g. Snoize's MIDI Monitor on macOS, with the
Digitone's OUTPUT TO including USB).

