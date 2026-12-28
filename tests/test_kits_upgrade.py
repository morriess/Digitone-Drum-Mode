# SPDX-License-Identifier: GPL-2.0-or-later
"""A project saved by an older Drum Mode opens in this one with its kits (0.12: kits version 3, with VAR).

    uv run --project $DIGIEMU python tests/test_kits_upgrade.py OLD.syx NEW.syx [workdir]

With OLD: Drum Mode on for MIDI A, the kick to 40, the snare's velocity to 70, SAVE PROJECT to slot 2. Its +Drive
goes to NEW's storage, NEW cold boots from it and loads slot 2: Drum Mode on, the kick 40, the snare at 70, VAR 0.
"""
import os
import shutil
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from emu_session import Digitone          # noqa: E402

results = []


def check(name, ok, detail=''):
    results.append((name, ok))
    print('%s  %s%s' % ('PASS' if ok else 'FAIL', name, ('  (%s)' % detail) if detail else ''))


def card(home):
    (slug,) = os.listdir(os.path.join(home, 'firmware'))
    return os.path.join(home, 'firmware', slug, 'plusdrive.img')


def state(d):
    b = d.mem(d.symbols['dm'], 2 + 4 + 2 + 3 * 32)
    return {'on': b[1] & 1, 'notes': list(b[8:16]), 'vels': list(b[40:48]), 'var': list(b[72:80])}


def main():
    old, new = os.path.abspath(sys.argv[1]), os.path.abspath(sys.argv[2])
    work = os.path.abspath(sys.argv[3] if len(sys.argv) > 3 else 'emu-work')
    os.makedirs(work, exist_ok=True)

    d = Digitone(old, os.path.join(work, 'old'))
    d.setup_midi_track_a()
    d.mod_menu_first()
    d.wait(1500)
    d.press('1', after_ms=150)
    d.turn('A', 4, after_ms=30)                 # the kick 36 -> 40
    d.wait(150)
    d.release('1', after_ms=300)
    d.tap('LFO', after_ms=400)                  # LFO, Drum Notes, Drum Velocity
    d.tap('LFO', after_ms=400)
    d.tap('LFO', after_ms=400)
    d.turn('B', -30, after_ms=30)               # the snare 100 -> 70
    d.wait(2600)
    b = d.mem(d.symbols['dm'], 48)
    print('old:', list(b[8:16]), list(b[40:48]))
    check('old: Drum Mode on, kick 40, snare 70', (b[1] & 1, b[8], b[41]) == (1, 40, 70), '%s %s' % (b[8], b[41]))
    d.save_project(2)
    d.wait(3000)
    d.close(keep_card=True)

    home = os.path.join(work, 'new')
    d = Digitone(new, home)                     # makes NEW's storage
    d.close()
    shutil.copyfile(card(os.path.join(work, 'old')), card(home))
    Digitone.reboot(home)
    d = Digitone(new, home)
    d.load_project(2)
    d.wait(6000)
    s = state(d)
    print('new, slot 2 loaded:', s)
    check('new: Drum Mode on for MIDI A', s['on'] == 1, str(s))
    check('new: the kick 40, the other notes the defaults', s['notes'] == [40, 38, 42, 46, 39, 45, 50, 49], str(s['notes']))
    check('new: the snare at 70, the others 100', s['vels'] == [100, 70] + [100] * 6, str(s['vels']))
    check('new: VAR 0 everywhere', s['var'] == [0] * 8, str(s['var']))
    check('the firmware is still running', not d.halted, str(d.halted))

    failed = [n for n, ok in results if not ok]
    print('\n%d passed, %d failed' % (len(results) - len(failed), len(failed)))
    sys.exit(1 if failed else 0)


if __name__ == '__main__':
    main()
