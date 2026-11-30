import os, sys
sys.path.insert(0, '/home/claude/digitone-mods/tests')
from emu_session import Digitone
w = sys.argv[2]
d = Digitone(sys.argv[1], os.path.join(w, 'home'), audio=True)
S = d.symbols; syms = dict(S); d.symbols = {}
d.wait(3000); d.setup_midi_track_a(); d.wait(500)
d.tap('RECORD', after_ms=300); d.tap('1', hold_ms=60, after_ms=200); d.tap('5', hold_ms=60, after_ms=200); d.tap('RECORD', after_ms=300)
d.take_midi(); d.tap('PLAY', hold_ms=30, after_ms=2500); d.tap('STOP', after_ms=300)
ons = [m for m in d.take_midi() if (m[0] & 0xF0) == 0x90 and m[2] > 0]
print('note-ons:', ons[:6])
for n in ('st_fires', 'st_notes', 'sq_clock'):
    if n in syms: print(n, int.from_bytes(d.mem(syms[n], 4), 'big'))
print('halted', d.halted)
