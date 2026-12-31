![Drum Mode: 8 voices per MIDI track, fully integrated](docs/banner/drum-mode-banner.jpg)

# Drum Mode

A custom-firmware mod for the **Elektron Digitone mk1 (OS 1.44)** that turns one MIDI track into
a drum track with up to **8 drums**. Each drum sends its own note on the track's MIDI channel, so
you can play and program several drums at once on your external drum machine, and see each one
trigger.

Inspired by the drum sequencers of the Elektron Digitakt and the Arturia BeatStep Pro. Built on
[elekloader](https://github.com/irpina/elekloader)'s Digitone mk1 core and its sequencer-events mod.

> **Beta, working on the unit.** Version 0.12.2 (shown as D122 on the boot screen). No known bugs
> are open; what's still to check is in the [status](docs/STATUS.md).

## What it does

- **8 drum pads** on trig keys 1–8, each drum with its own note and velocity.
- **Live and grid recording per drum:** play the pads in, or place each drum's steps on the 16 trig
  keys, with the stock's locks, micro timing and copy/paste.
- **Ratchets:** 2 to 4 quick hits within a step, per drum.
- **Note repeat:** hold a pad for repeats from 1/4 to 1/32, triplets too.
- **Velocity variation (VAR):** each drum varies its velocity at random, optionally beat-aware, so
  programmed beats sound played rather than mechanical.
- **Mutes per drum,** a DRUM page with all notes and velocities, and a running light on the trig keys.
- **Settings per pattern and per track,** kept over a power cycle. The stock's own trig key
  functions (pattern and bank select, chains) stay.

## Getting it

- **The elekloader Shop:** tick Drum Mode on the [Shop page](https://elekloader.github.io/shop/) and
  flash the firmware it builds.
- **Or build it yourself** from your own stock OS file: see [building and testing](docs/DEVELOPMENT.md).

Then turn it on per track: hold the MIDI track's key → Mod Menu → DRUM MODE. The
[manual](docs/MANUAL.md) has everything from there.

## Documentation

| | |
| --- | --- |
| [User manual](docs/MANUAL.md) | Installing, every feature, troubleshooting |
| [UI additions](docs/ui/README.md) | Every screen, key and LED Drum Mode adds, with screenshots |
| [Status](docs/STATUS.md) | Open bugs, what's still to check, unit test results, known limits |
| [Changelog](docs/CHANGELOG.md) | What changed per version |
| [Roadmap](ROADMAP.md) | Plans, ideas and decisions still to make |
| [Building and testing](docs/DEVELOPMENT.md) | Building, the emulator tests, the repo's layout and rules |
| [Design notes](docs/design.md) | How it works inside, findings about OS 1.44 |
| [Debugging log](docs/debugging.md) | How bugs on the unit were tracked down |

**With an arpeggiator:** a firmware with Drum Mode and DigiArp MIDI together is built from
[morriess/Digitone-MIDI-Arpeggiator, branch core-5.3](https://github.com/morriess/Digitone-MIDI-Arpeggiator/tree/core-5.3).

**Ideas or improvements?** I'm happy to talk about them with others: just
[open an issue](https://github.com/morriess/Digitone-Drum-Mode/issues) and tell me what you'd like
to see, what you're using Drum Mode for, or what could work better.

## Disclaimer

Unofficial, experimental firmware. Not affiliated with or supported by Elektron.
Back up your projects before flashing, and keep the stock OS file to restore.

## Licence

GPL-2.0-or-later, like elekloader, which Drum Mode builds on: see [LICENSE](LICENSE). Not made or supported
by Elektron; no Elektron firmware is in this repository.
