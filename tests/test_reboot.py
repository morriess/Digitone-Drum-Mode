# SPDX-License-Identifier: GPL-2.0-or-later
"""Drum Mode after a reboot, in digiemu: the settings must come back with the project the unit restores at power-up.

    uv run --project $DIGIEMU python tests/test_reboot.py out/Digitone_OS1.44_DrumMode.syx [workdir]

Session 1: Drum Mode on for MIDI A in A01, the kick to 40, the hat muted, SAVE PROJECT; then the emulator closes.
Session 2 boots from the same storage (the +Drive and the OS's power-up copy of the project), as a power cycle
does, and reads Drum Mode's settings, its kits, and which restore steps ran (core's lane load, Drum Mode's project
data callback). Found on the unit (2026-12-28): after a reboot Drum Mode was off and the notes the defaults.
"""
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from emu_session import Digitone          # noqa: E402

results = []
SWING = 0x4055a930                  # the playing pattern's swing - 50 (found for Multitrack 0.2)


def check(name, ok, detail=''):
    results.append((name, ok))
    print('%s  %s%s' % ('PASS' if ok else 'FAIL', name, ('  (%s)' % detail) if detail else ''))


def read(d):
    S = d.symbols
    b = d.mem(S['dm'], 72)
    st = d.mem(S['dm_store'], 40 + 16 * 2)
    pat = (d.peek32(S['fw_pattern']) - S['fw_patterns']) // 0x1611d
    return {
        'pattern': pat,
        'on': b[1] & 1, 'mutes': b[2], 'kick': b[8],
        'store_bytes': int.from_bytes(st[0:4], 'big'), 'nkits': st[5], 'refs': list(st[8:16]),
        'kit0_notes': list(st[40:48]),
        'cur_pat': int.from_bytes(d.mem(S['dm_cur_pat'], 4), 'big', signed=True),
        'unset': d.mem(S['dm_unset'], 1)[0], 'kit_of': list(d.mem(S['dm_kit_of'], 4)),
    }


def main():
    syx = os.path.abspath(sys.argv[1])
    work = os.path.abspath(sys.argv[2] if len(sys.argv) > 2 else 'emu-work')
    os.makedirs(work, exist_ok=True)
    home = os.path.join(work, 'home')

    d = Digitone(syx, home)
    d.setup_midi_track_a()
    d.mod_menu_first()
    d.wait(1500)
    d.press('1', after_ms=150)
    d.turn('A', 4, after_ms=30)                 # kick 36 -> 40
    d.wait(150)
    d.release('1', after_ms=300)
    d.press('FUNC', after_ms=60)
    d.tap('3', after_ms=200)                    # the hat muted
    d.release('FUNC', after_ms=300)
    d.wait(2600)
    d.tap('TEMPO', after_ms=500)                # a stock change to compare with: swing up
    d.turn('E', 40, after_ms=300)
    d.tap('NO', after_ms=400)
    swing_before = d.mem(SWING, 1)[0]
    before = read(d)
    print('before:', before)
    check('session 1: Drum Mode on, kick 40, hat muted', (before['on'], before['kick'], before['mutes']) == (1, 40, 0b100),
          str(before))
    d.save_project(2)
    d.wait(8000)                                # the OS writes its power-up copy in the background
    after_save = read(d)
    check('still so after SAVE PROJECT', (after_save['on'], after_save['kick']) == (1, 40), str(after_save))
    if os.environ.get('POWER_OFF_IMAGE'):
        # What OS 1.44's power-off write puts on the card (0x400a8182): the settings and the working copy,
        # 0x40555ee4..+0x2a7514, raw at sector 0x7a000 (or 0x7c000); boot reads it back (0x400a8360) and imports it.
        img = d.mem(0x40555ee4, 0x2a7514)
        print('power-off image head', img[:8].hex(), 'project head', img[0x110:0x118].hex(), 'gap', img[0x130:0x13c].hex())
        card = d.s.ev['esdhc'].card
        card.write_data(25, 0x7a000, img + bytes(-len(img) % 512))
    d.close(keep_card=True)
    Digitone.reboot(home)

    d = Digitone(syx, home)
    d.wait(6000)
    boot = read(d)
    print('after reboot:', boot)
    d.screen_png(os.path.join(work, 'after-reboot.png'))
    swing_after = d.mem(SWING, 1)[0]
    check('control: the stock\'s own change (swing) came back after the reboot', swing_after == swing_before and swing_before,
          'before %d, after %d' % (swing_before, swing_after))
    check('rebooted into the same pattern (A01)', boot['pattern'] == 0, str(boot['pattern']))
    check('Drum Mode\'s project data came back (its kits)', boot['nkits'] > 0 and 40 in boot['kit0_notes'] + [boot['kick']],
          'nkits %d refs %s kit0 %s' % (boot['nkits'], boot['refs'], boot['kit0_notes']))
    check('Drum Mode is on for MIDI A after the reboot', boot['on'] == 1, str(boot))
    check('the kick is 40 after the reboot', boot['kick'] == 40, str(boot['kick']))
    check('the hat is still muted after the reboot', boot['mutes'] == 0b100, str(boot['mutes']))
    d.load_project(2)                          # the saved project, loaded by hand (passed on the unit in Nov.)
    d.wait(2000)
    loaded = read(d)
    print('after LOAD PROJECT 2:', loaded, 'swing', d.mem(SWING, 1)[0])
    d.screen_png(os.path.join(work, 'after-load.png'))
    check('LOAD PROJECT of the saved slot brings Drum Mode back (on, kick 40)',
          (loaded['on'], loaded['kick'], loaded['mutes']) == (1, 40, 0b100), str(loaded))
    check('the firmware is still running', not d.halted, str(d.halted))

    failed = [n for n, ok in results if not ok]
    print('\n%d passed, %d failed' % (len(results) - len(failed), len(failed)))
    sys.exit(1 if failed else 0)


if __name__ == '__main__':
    main()
