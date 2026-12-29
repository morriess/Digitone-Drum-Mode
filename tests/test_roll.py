# SPDX-License-Identifier: GPL-2.0-or-later
"""Drum Mode 0.11 in digiemu: ratchets (ROLL, knob E of the TRIG page) and note repeat (RPT, knob G).

    uv run --project $DIGIEMU python tests/test_roll.py out/Digitone_OS1.44_DrumMode.syx [workdir]

In GRID RECORDING the closed hat goes on steps 1 and 9; step 1 held, knob E turned up gives it roll 4 (its LED white,
the box x4). Playing, step 1 sends the hat four times, a quarter of a step apart, from the first bar on; step 9 once.
Then knob G sets the repeat rate (0.11.2: 4, 4T, 8, 8T, 16, 16T, 32): a pad held while playing repeats on the grid and stops when let go; held in LIVE
RECORDING, its steps are recorded with their roll and play back the same.
"""
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from emu_session import Digitone          # noqa: E402

L16 = 5400000
results = []


def check(name, ok, detail=''):
    results.append((name, ok))
    print('%s  %s%s' % ('PASS' if ok else 'FAIL', name, ('  (%s)' % detail) if detail else ''))


def main():
    syx = os.path.abspath(sys.argv[1])
    work = os.path.abspath(sys.argv[2] if len(sys.argv) > 2 else 'emu-work')
    os.makedirs(work, exist_ok=True)
    d = Digitone(syx, os.path.join(work, 'home'), audio=True)
    S = d.symbols

    def peek(n):
        v = d.peek32(S[n])
        return v - (1 << 32) if v >= 1 << 31 else v

    def tl():
        return d.peek32(S['fw_timeline'])

    def hits(ms, note, tl0):
        log, t0 = [], d.s.now_ms()
        while d.s.now_ms() - t0 < ms:
            d.wait(2)
            for m in d.take_midi():
                if (m[0] & 0xF0) == 0x90 and m[2] > 0 and m[1] == note:
                    log.append(round((tl() - tl0) / L16, 2))
        return log

    d.setup_midi_track_a()
    d.mod_menu_first()
    d.wait(1500)
    d.tap('3', hold_ms=80, after_ms=400)        # the closed hat (42) selected
    d.tap('RECORD', after_ms=400)
    d.tap('1', hold_ms=60, after_ms=300)
    d.tap('9', hold_ms=60, after_ms=300)
    d.press('1', after_ms=400)
    d.turn('E', 12, after_ms=30)
    d.wait(300)
    d.screen_png(os.path.join(work, 'trig-roll.png'))
    leds = d.leds()
    check('knob E on held step 1: roll edits made', peek('dm_roll_edits') > 0, str(peek('dm_roll_edits')))
    check('step 1 white (a roll), step 9 red (plain)', leds.get(0) == 20 and leds.get(8) == 3,
          str([leds.get(k) for k in range(16)]))
    d.release('1', after_ms=400)
    d.tap('RECORD', after_ms=400)

    d.take_midi()
    d.tap('PLAY', hold_ms=30, after_ms=0)
    tl0 = tl()
    got = hits(4300, 42, tl0)
    d.tap('STOP', after_ms=300)
    d.tap('STOP', after_ms=300)
    print('hat hits (16ths):', got)
    bar1 = [x for x in got if x < 1.0]
    bar2 = [x for x in got if 15.5 < x < 17.0]
    step9 = [x for x in got if 7.5 < x < 8.5]

    def even(xs):
        gaps = [b - a for a, b in zip(xs[1:], xs[2:])]
        return len(xs) == 4 and all(0.2 <= g <= 0.3 for g in gaps)

    check('bar 1, step 1: four hits, evenly a quarter step apart', even(bar1), str(bar1))
    check('bar 2, step 1: four again', even(bar2), str(bar2))
    check('step 9: one hit', len(step9) == 1, str(step9))

    grid = bar1[0] if bar1 else 0.0             # where step 1's note lands (the stock's offset from PLAY)

    # 0.11.2: knob G's rates, one detent each: -, 4, 4T, 8, 8T, 16, 16T, 32.
    RATES = ['-', '4', '4T', '8', '8T', '16', '16T', '32']
    STEPS = {'4': 4, '4T': 8 / 3, '8': 2, '8T': 4 / 3, '16': 1, '16T': 2 / 3, '32': 0.5}
    PERIOD = {'4': 4, '4T': 8, '8': 2, '8T': 4, '16': 1, '16T': 2, '32': 1}

    def rate(name):
        d.turn('G', -10, after_ms=30)
        d.turn('G', RATES.index(name), after_ms=30)
        d.wait(300)
        return peek('dm_rpt_hits')

    for name, hold in (('16', 1000), ('4', 2600), ('8', 1400), ('8T', 1400), ('16T', 1000), ('32', 1000)):
        rate(name)
        d.take_midi()
        d.tap('PLAY', hold_ms=30, after_ms=500)
        tl0 = tl()
        d.press('1', after_ms=0)
        held = hits(hold, 36, tl0)
        d.release('1', after_ms=0)
        after = hits(500, 36, tl0)
        d.tap('STOP', after_ms=300)
        d.tap('STOP', after_ms=300)
        reps = held[1:]                         # the press's own note first, then the repeats
        gaps = [round(b - a, 2) for a, b in zip(reps, reps[1:])]
        want = STEPS[name]
        # on the grid: from step 1's note, a whole number of the rate's steps, within the period's cycle
        off = [round(((x - grid) % PERIOD[name]) / want, 2) for x in reps]
        print('RPT %s: held' % name, held, 'gaps', gaps, 'grid phase', off)
        check('RPT %s: repeats every %.2f steps' % (name, want),
              len(reps) >= 2 and all(abs(g - want) < 0.15 for g in gaps), str(gaps))
        check('RPT %s: on its grid' % name,
              reps and all(abs(o - round(o)) * want < 0.12 for o in off), str(off))
        check('RPT %s: stops when let go' % name, not after, str(after))
    d.screen_png(os.path.join(work, 'trig-rpt.png'))

    # 0.12.1: the repeats count from the step the press falls on: 1/4 pressed on step 3 repeats on 7, 11, 15.
    rate('4')
    d.take_midi()
    d.tap('PLAY', hold_ms=30, after_ms=500)
    tl0 = tl()
    hits(250, 36, tl0)                          # two steps in (125 ms a step at 120)
    d.press('1', after_ms=0)
    held = hits(2000, 36, tl0)
    d.release('1', after_ms=0)
    d.tap('STOP', after_ms=300)
    d.tap('STOP', after_ms=300)
    reps = held[1:]
    print('RPT 4 pressed on step 3: held', held)
    check('RPT 4 pressed later: repeats 4 steps apart from the press step',
          len(reps) >= 2 and held and all(abs(((x - held[0]) / 4) - round((x - held[0]) / 4)) * 4 < 0.6 for x in reps)
          and abs(reps[0] - held[0] - 4) < 0.6, str(held))

    # 0.11.3: with swing the repeats stay straight and on the beat (0.11.2 measured the step from two swung fires).
    d.tap('TEMPO', after_ms=500)
    d.turn('E', 120, after_ms=10)               # swing up (80, the most)
    d.tap('NO', after_ms=400)
    sw = d.mem(0x4055a930, 1)[0] + 50
    for name, hold in (('16', 1400), ('8T', 1400), ('4', 2600)):
        rate(name)
        d.take_midi()
        d.tap('PLAY', hold_ms=30, after_ms=500)
        tl0 = tl()
        d.press('1', after_ms=0)
        held = hits(hold, 36, tl0)
        d.release('1', after_ms=0)
        d.tap('STOP', after_ms=300)
        d.tap('STOP', after_ms=300)
        reps = held[1:]
        gaps = [round(b - a, 2) for a, b in zip(reps, reps[1:])]
        want = STEPS[name]
        off = [round(((x - grid) % PERIOD[name]) / want, 2) for x in reps]
        print('swing %d, RPT %s: held' % (sw, name), held, 'gaps', gaps, 'grid phase', off)
        check('swing %d, RPT %s: even, every %.2f steps' % (sw, name, want),
              len(reps) >= 2 and all(abs(g - want) < 0.15 for g in gaps), str(gaps))
        check('swing %d, RPT %s: on the beat\'s grid' % (sw, name),
              reps and all(abs(o - round(o)) * want < 0.15 for o in off), str(off))
    d.tap('TEMPO', after_ms=500)
    d.turn('E', -120, after_ms=10)
    d.tap('NO', after_ms=400)
    rate('32')                                  # recorded with roll 2

    rec0 = peek('dm_rec_count')
    d.press('RECORD')
    d.tap('PLAY', hold_ms=30, after_ms=30)
    d.release('RECORD', after_ms=600)
    d.press('2', after_ms=700)                  # the snare (38), held through a few steps
    d.release('2', after_ms=300)
    d.wait(2500)
    d.tap('STOP', after_ms=300)
    d.tap('STOP', after_ms=300)
    check('held in LIVE RECORDING: its steps are recorded', peek('dm_rec_count') - rec0 >= 3,
          str(peek('dm_rec_count') - rec0))
    d.take_midi()
    d.tap('PLAY', hold_ms=30, after_ms=0)
    tl0 = tl()
    pb = hits(3200, 38, tl0)
    d.tap('STOP', after_ms=300)
    print('snare played back:', pb)
    check('and play back as heard (more than one hit a step)', len(pb) > peek('dm_rec_count') - rec0, str(pb))

    failed = [n for n, ok in results if not ok]
    print('\n%d passed, %d failed' % (len(results) - len(failed), len(failed)))
    sys.exit(1 if failed else 0)


if __name__ == '__main__':
    main()
