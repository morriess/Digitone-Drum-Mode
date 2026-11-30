| SPDX-License-Identifier: GPL-2.0-or-later
| Drum Mode on Modwerk's Digitone base: the one helper Drum Mode takes from elekloader's core-dn1 that is a routine,
| not an address (core-dn1 events.s): fw_view(), the view on top of the main stack, or 0, in d0 and a0.
        .section .run, "ax"
        .globl  fw_view
fw_view:
        movea.l DM_MAIN_SCREEN, %a0
        lea     0x54(%a0), %a1
        movea.l 0x58(%a0), %a0
        moveq   #0, %d0
        cmpa.l  %a0, %a1
        beq.s   1f
        move.l  8(%a0), %d0
1:      movea.l %d0, %a0
        rts
