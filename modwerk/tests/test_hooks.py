import os, sys
sys.path.insert(0, '/home/claude/digitone-mods/tests')
from emu_session import Digitone
w = sys.argv[2]
d = Digitone(sys.argv[1], os.path.join(w, 'home'), audio=True)
syms = dict(d.symbols); d.symbols = {}
def v(n):
    x = int.from_bytes(d.mem(syms[n], 4), 'big'); return x - (1 << 32) if x >= 1 << 31 else x
d.wait(3000)
print('after boot: boot_ui', v('st_boot_ui'), 'blocks', v('st_blocks'))
b0 = v('st_blocks'); d.wait(1000); print('render blocks in 1 s (emulator):', v('st_blocks') - b0)
d.setup_midi_track_a(); d.wait(500)
d.tap('RECORD', after_ms=300); d.tap('1', hold_ms=60, after_ms=200); d.tap('RECORD', after_ms=300)
d.take_midi(); d.tap('PLAY', hold_ms=30, after_ms=1500); d.tap('STOP', after_ms=300)
print('MIDI track 1 notes:', sorted({m[1] for m in d.take_midi() if (m[0] & 0xF0) == 0x90 and m[2] > 0}))
d.press('FUNC', after_ms=60); d.tap('YES', after_ms=300); d.release('FUNC', after_ms=800)
print('FUNC+YES: ops', v('st_ops'), 'op', v('st_last_op'), 'index', v('st_last_index'), 'what', v('st_last_what'))
d.press('FUNC', after_ms=60); d.tap('NO', after_ms=300); d.release('FUNC', after_ms=800)
print('FUNC+NO:  ops', v('st_ops'), 'op', v('st_last_op'), 'index', v('st_last_index'), 'what', v('st_last_what'))
d.press('PTN', after_ms=200); d.tap('3', after_ms=1200); d.release('PTN', after_ms=300)
d.press('FUNC', after_ms=60); d.tap('YES', after_ms=300); d.release('FUNC', after_ms=800)
print('A03, FUNC+YES: index', v('st_last_index'))
print('halted', d.halted)
