/* SPDX-License-Identifier: GPL-2.0-or-later */
/* A test of the sequencer fire events in Modwerk's Digitone base: every note MIDI track 1 (track 4) fires is
 * transposed an octave up, and the steps fired are counted. */
#include <stdint.h>
volatile int32_t st_fires, st_notes;
void st_fire_notes(int32_t track, int32_t step, int8_t *notes)
{
    (void)step;
    if (track != 4)
        return;
    st_fires++;
    if (notes[0] >= 0 && notes[0] <= 115) {
        notes[0] += 12;
        st_notes++;
    }
}

/* 02 and 03: the pattern op, the UI start and the render clock, counted. */
volatile int32_t st_boot_ui, st_blocks, st_ops, st_last_op = -1, st_last_index = -1, st_last_what = -1;
void st_boot(void) { st_boot_ui++; }
void st_render(int16_t *words) { (void)words; st_blocks++; }
void st_pattern_op(int32_t op, int32_t index, int32_t what)
{
    st_ops++;
    st_last_op = op;
    st_last_index = index;
    st_last_what = what;
}
