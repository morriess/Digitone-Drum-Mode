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
