# SPDX-License-Identifier: GPL-2.0-or-later
"""Drum Mode 0.12 in digiemu: VAR, a random range on each drum's velocity.

    uv run --project $DIGIEMU python tests/test_var.py out/Digitone_OS1.44_DrumMode.syx [workdir]

The kick and the closed hat go on all 16 steps of MIDI A (a chord on each step). Knob H of the TRIG page sets the
hat's VAR to 40: the hat's notes then come out between 60 and 100 and differ, while the kick's stay at 100 (each note
its own drum's velocity). Pushing knob H makes it beat-aware: the hat on steps 1, 5, 9, 13 stays within 10 of 100,
between them it still varies. Pushing the hat's knob on the Drum Velocity page switches it to up and down: above 100
too. Held at RPT 16 its repeats vary as well. The kit keeps VAR.
"""
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from emu_session import Digitone          # noqa: E402

L16 = 5400000
BD, CH = 36, 42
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

    def din():
        """Note ons that left on DIN since the last call, (note, velocity): the bytes on the wire, after ev_seq_midi
        (the harness's take_midi logs the sequencer's notes before it), running status expanded."""
        data = b''.join(bytes(x) if not isinstance(x, int) else bytes((x,)) for x in d.din_sent)
        d.din_sent.clear()
        d.take_midi()
        out, run, args = [], None, []
        for b in data:
            if b >= 0xF8:
                continue
            if b >= 0x80:
                run, args = b, []
                continue
            if run is None:
                continue
            args.append(b)
            if len(args) == (1 if 0xC0 <= run < 0xE0 else 2):
                if 0x90 <= run < 0xA0 and args[1]:
                    out.append((args[0], args[1]))
                args = []
        return out

    def play(ms):
        """-> {note: [(step, velocity)]} of the note ons on DIN while playing ms, step from PLAY."""
        din()
        d.tap('PLAY', hold_ms=30, after_ms=0)
        tl0, out, t0 = tl(), {}, d.s.now_ms()
        while d.s.now_ms() - t0 < ms:
            d.wait(2)
            playing = (peek('dm_fire') - 1) % 16    # the step fired last is one ahead of the one playing
            for n, v in din():
                out.setdefault(n, []).append((playing, v))
        d.tap('STOP', after_ms=300)
        d.tap('STOP', after_ms=300)
        return out

    d.setup_midi_track_a()
    d.mod_menu_first()
    d.wait(1500)
    for pad in ('1', '3'):                      # the kick, then the closed hat, on every step
        d.tap(pad, hold_ms=80, after_ms=400)
        d.tap('RECORD', after_ms=400)
        for k in range(1, 17):
            d.tap(str(k), hold_ms=40, after_ms=120)
        d.tap('RECORD', after_ms=400)
    d.tap('TRIG', after_ms=400)                 # the hat is the selected drum
    hat_var = S['dm'] + 72 + 2                  # the hat's VAR byte (amount in steps of 2, since 0.12.1)

    def set_var(value):
        """Knob H a detent at a time until the hat's VAR is value (fast bursts lose detents in digiemu)."""
        for _ in range(80):
            now = 2 * (d.mem(hat_var, 1)[0] & 63)
            if now == value:
                return
            d.turn('H', 1 if value > now else -1, after_ms=150)
    got = play(2200)
    bd0, ch0 = [v for _, v in got.get(BD, [])], [v for _, v in got.get(CH, [])]
    check('VAR 0: kick and hat at 100', bd0 and ch0 and set(bd0) == {100} and set(ch0) == {100},
          'kick %s hat %s' % (bd0[:8], ch0[:8]))

    set_var(40)
    d.wait(300)
    d.screen_png(os.path.join(work, 'trig-var.png'))
    got = play(4300)
    bd, ch = [v for _, v in got.get(BD, [])], [v for _, v in got.get(CH, [])]
    print('VAR 40, kick:', bd[:16], 'hat:', ch[:16])
    check('hat VAR 40: 60-100 and varied', len(ch) >= 16 and all(60 <= v <= 100 for v in ch) and len(set(ch)) > 4,
          str(ch[:16]))
    check('the kick on the same steps stays 100', bd and set(bd) == {100}, str(bd[:16]))
    check('each note given its drum velocity', peek('dm_var_sent') > 0, str(peek('dm_var_sent')))

    d.tap('#53', hold_ms=60, after_ms=400)      # push knob H: beat-aware
    d.screen_png(os.path.join(work, 'trig-var-beat.png'))
    got = play(4300)
    beats = [v for s, v in got.get(CH, []) if s % 4 == 0]
    off = [v for s, v in got.get(CH, []) if s % 4]
    print('beat-aware, hat on the beats:', beats, 'between:', off[:16])
    print('  all (step, velocity):', got.get(CH, [])[:20], 'kick:', got.get(BD, [])[:6])
    check('beat-aware: on the beats within 10 of 100', beats and all(90 <= v <= 100 for v in beats), str(beats))
    check('beat-aware: between them still varied, down to 60', off and min(off) < 90 and min(off) >= 60, str(off))
    d.tap('#53', hold_ms=60, after_ms=400)      # back to all steps

    d.tap('LFO', after_ms=400)                  # LFO, Drum Notes, Drum Velocity
    d.tap('LFO', after_ms=400)
    d.tap('LFO', after_ms=400)
    d.tap('#48', hold_ms=60, after_ms=400)      # push knob C: the hat up and down
    d.screen_png(os.path.join(work, 'drum-velocity-var.png'))
    got = play(4300)
    ch = [v for _, v in got.get(CH, [])]
    print('up and down, hat:', ch[:16])
    check('up and down: 60-127, some above 100', ch and all(60 <= v <= 127 for v in ch) and max(ch) > 100,
          str(ch[:16]))
    k0 = d.mem(S['dm_store'] + 40, 24)
    check('the kit keeps VAR (hat: 40, up and down)', k0[16 + 2] == (20 | 0x40), k0.hex())

    d.tap('TRIG', after_ms=400)
    dm = hat_var
    d.press('FUNC', after_ms=100)
    d.turn('H', 1, after_ms=100)
    d.wait(200)
    up = d.mem(dm, 1)[0] & 63
    d.turn('H', -2, after_ms=100)
    d.wait(200)
    down = d.mem(dm, 1)[0] & 63
    d.release('FUNC', after_ms=200)
    check('FUNC + knob H jumps by 16: 40 -> 48 -> 32 -> 16', (2 * up, 2 * down) == (48, 16), '%d %d' % (2 * up, 2 * down))
    set_var(126)
    d.turn('H', 3, after_ms=150)                # past the top stays there
    d.wait(300)
    top = 2 * (d.mem(dm, 1)[0] & 63)
    check('VAR goes up to 126', top == 126, str(top))
    set_var(40)
    # RPT 16, the hat held: its repeats vary
    d.turn('G', -10, after_ms=30)
    d.turn('G', 5, after_ms=30)
    d.tap('PLAY', hold_ms=30, after_ms=500)
    din()
    d.press('3', after_ms=0)
    reps, t0 = [], d.s.now_ms()
    while d.s.now_ms() - t0 < 1500:
        d.wait(2)
        reps += [v for n, v in din() if n == CH]
    d.release('3', after_ms=200)
    d.tap('STOP', after_ms=300)
    d.tap('STOP', after_ms=300)
    print('repeats, hat:', reps)
    check('repeats vary too', len(reps) >= 6 and len(set(reps)) > 2, str(reps))
    check('the firmware is still running', not d.halted, str(d.halted))

    failed = [n for n, ok in results if not ok]
    print('\n%d passed, %d failed' % (len(results) - len(failed), len(failed)))
    sys.exit(1 if failed else 0)


if __name__ == '__main__':
    main()
