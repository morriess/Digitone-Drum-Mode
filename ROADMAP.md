# Drum Mode: roadmap

What's planned, what might come, and what's still to decide. Back to the [README](README.md).

## To do
- **Pack the kits tighter.** A kit is 24 bytes since 0.12 (8 notes, velocities and VAR, a byte
  each). Notes and velocities need 7 bits, VAR's amount and its two switches 6 (VAR in steps of
  4): about 20 bytes a kit. Beside DigiArp (264 bytes of project data) that gives about 7 kits
  instead of the 5 the combined firmware is built with now; shrinking the 40-byte head (mostly
  the reload pins) too could bring back all 8. No core change. Old kit blocks (versions 1-3) must
  still load.
- **Later, the real fix: kits in the pattern.** Core keeps per-pattern data only as lanes (one
  16-bit value per track, 10 lanes shared by all mods), too small for a kit. A core extension
  (e.g. a mod may keep up to 128 bytes per track per pattern, saved in one more lock row through
  the rows hook core already owns) would let every pattern carry its own kit: no shared pool, no
  `KIT MEM FULL`, no pins. Propose it to elekloader, or carry it in our own build.

## Nice to have
- **Screen overview of all lanes:** an 8 × 16 grid, e.g. shown while TRIG is held, the
  selected lane highlighted.
- **A revised DRUM settings page** (its place behind LFO, layout, what it shows), after use on
  the unit.
- **Drum kit presets with a browser** (asked 2026-11-22): double-tap the MIDI track key while
  Drum Mode is on to open a kit browser, browsed and loaded like a synth Sound (LEVEL/DATA or
  UP/DOWN to scroll, pads to preview, YES loads onto the track for this pattern, NO closes). The
  stock does nothing with a double tap on a MIDI track (the Sound Browser is synth only; to check
  in the emulator); holding the key still opens the Mod Menu. Storage, in steps:
  1. built-in kits in the firmware (e.g. GM, TR-808, TR-909 note layouts) plus the project's own
     kits: no storage needed, safe;
  2. a few named presets of your own in the project: little room (the ~480 bytes all mods share,
     already used by the 8 kits and their pins);
  3. a library across projects on the +Drive: core can read and write raw +Drive sectors, but
     Elektron's file system is there too, so first research whether a safe free area exists (a
     SysEx dump to the computer and back would be the workaround).
- **Synth tracks as extra drum tracks, or as normal MIDI tracks:** a synth track you don't need
  sends its steps as MIDI (its voice silent), for up to 8 drum or MIDI tracks. Not more tracks:
  the format has exactly 4 synth + 4 MIDI. The hard part is timing each note and its note-off.

## Possible additions

Ideas from 2026-11-19. Probability and humanize per voice are now partly there: VAR (0.12) varies the velocity per drum.
- **Step recording for drums:** in STEP RECORDING, pad 1–8 places that lane's note on the active
  step and moves one step on, like the stock's keyboard (now it works like GRID RECORDING). To
  add or investigate later.
- **Euclidean / fill generator per voice:** pick a voice, set e.g. 5 hits over 16 steps and an
  offset, and Drum Mode writes the steps.
- **Different lengths per voice:** e.g. kick over 16 steps, hats over 12, percussion over 7, for
  polyrhythms. Ambitious: a Digitone track has a single length.
- **Probability and humanize per voice:** e.g. hats play 70% of the time, or small random
  velocity and timing shifts. The stock trig conditions work per step, not per voice.

## To decide after testing
- **What a new pattern starts with.** Until 0.10.2 it copied the pattern you came from (the
  user's choice, 2026-11-19). On the unit (2026-11-22) that made Drum Mode look global: all older
  patterns took on/off and the notes from the pattern you came from (also notes changed with pad
  + knob). *Since 0.10.3, to try for now:* a new pattern copies **nothing**: Drum Mode **off**,
  the default (GM) notes, no mutes; you turn it on per pattern. It keeps no settings (and uses no
  kit) until you change one there. Copying on purpose stays with FUNC + RECORD / FUNC + STOP.
  To look at again later.

## Done

Asked by the user: a pad selects its lane, lit (0.9); keys 9–16 as a running light
(0.9.1), moved to keys 1–16, one LED per step (0.10.5, asked 2026-11-24), red and lit for the whole
step like the stock's playhead (0.10.6); settings per pattern and per track (0.10).

## Where Drum Mode is listed

- **The elekloader Shop:** listed since 0.10.6 ([elekloader/shop#84](https://github.com/elekloader/shop/issues/84)).
  The Shop's daily automatic updates aren't switched on yet, so a new release goes in through the
  [Submit a mod form](https://github.com/elekloader/shop/issues/new?template=submit-mod.yml), with the
  `Shop summary:` and `Tested on a unit:` lines in the release's notes for the card.
- **Modwerk:** not listed yet. Modwerk's Digitone mk1 base was merged on 2026-12-08 (beta), without the
  sequencer events, lanes and pattern-op Drum Mode needs ([repeat98/modwerk#2170](https://github.com/repeat98/modwerk/issues/2170)).
  The port is prepared in [`modwerk/`](modwerk/README.md).

## Future ideas (separate mods)

- **A generative melody mod (separate from Drum Mode).** Turing-machine-style melodies that
  slowly change, for MIDI and synth tracks. The trigs give the rhythm and the mod gives the
  pitch: as the sequencer plays a trig, its note is replaced by the next value of a looping
  sequence (the same hook Drum Mode uses for its notes, so no extra timing work). Controls on a
  page of its own: LENGTH (how many notes before it repeats, 2–16), CHANGE (the chance a note
  mutates on each pass: 0 locked, 100% random), RANGE and SCALE (the keyboard's ROOT/SCALE
  could be used), and a key combo to lock a melody you like. On or off per track, so it can sit
  next to Drum Mode and DigiArp on other tracks. To work out: keeping each loop per pattern
  within core's 480 bytes of project data (a 16-note loop is small) or in the pattern itself.
