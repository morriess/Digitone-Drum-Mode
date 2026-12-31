# Drum Mode: changelog

What changed per version. The OS version on the boot screen shows the release: D122 is 0.12.2.
Details of bugs and fixes are in [STATUS.md](STATUS.md); back to the [README](../README.md).

## 0.12 (December 2026)

- **0.12.2:** the ROLL, RPT and VAR boxes stay in sight while FUNC is held.
- **0.12.1:** VAR goes to 126 in steps of 2; FUNC + knob H jumps by 16. Note repeat counts from the
  step the pad is pressed on. Each note now always gets its own step's velocity (0.12.0 now and then
  gave it the step before's).
- **0.12.0:** **velocity variation (VAR)** per drum on knob H of the TRIG page, beat-aware by pushing
  H, softer only or softer and louder by pushing the drum's knob on the Drum Velocity page. Every drum
  plays at its own velocity on a shared step (before, a step played at the loudest). Kits hold VAR;
  older projects open with their kits.

## 0.11 (December 2026)

- **0.11.3:** steadier note repeat (the step length is fixed at the press, not re-measured).
- **0.11.2:** note repeat rates 1/4, 1/4T, 1/8, 1/8T, 1/16, 1/16T and 1/32 (was 1/16, 1/32, 1/64).
- **0.11.1:** settings and kits survive a power cycle, saved or not.
- **0.11.0:** **ratchets** (ROLL, knob E) and **note repeat** (RPT, knob G). A pattern reload brings
  back the kit it was saved with. Up to 8 kits per project (was 10).

## 0.10 (November 2026)

- **0.10.6:** the running light is red and lit for the whole step, like the stock's playhead. First
  release in the elekloader Shop.
- **0.10.5:** the running light on keys 1–16, one per step.
- **0.10.4:** Drum Notes and Drum Velocity share one mod page, so Drum Mode combines with other mods.
- **0.10.3:** a new pattern starts with Drum Mode off and the default notes.
- **0.10.2:** pattern length with the trig keys in the SCALE menu.
- **0.10.1:** the stock's pattern and bank LEDs while PTN or BANK is held.
- **0.10.0:** settings per pattern and per track, kits shared in the project. First version tested
  on the unit.

## Before 0.10

Pads, live and grid recording per lane, mutes, the DRUM pages, the lane strip and the running light
were built and tested in the emulator (0.8, 0.9), with fixes from the first runs on the unit.
