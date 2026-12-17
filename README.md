# Deny Everything: The Cat on the Keyboard

[![make.fun competition](https://make.fun/badge/u-jackxyz72-deny-everything-the-cat-on-the-keyboard-ffa826e7.svg)](https://make.fun/bounty/u-jackxyz72-deny-everything-the-cat-on-the-keyboard-ffa826e7)
[![make.fun rank](https://make.fun/badge/u-jackxyz72-deny-everything-the-cat-on-the-keyboard-ffa826e7/mikeytenji/u-jackxyz72-deny-everything-the-cat-on-the-keyboard-ffa826e7/rank.svg)](https://make.fun/bounty/u-jackxyz72-deny-everything-the-cat-on-the-keyboard-ffa826e7)
[![make.fun reward](https://make.fun/badge/u-jackxyz72-deny-everything-the-cat-on-the-keyboard-ffa826e7/mikeytenji/u-jackxyz72-deny-everything-the-cat-on-the-keyboard-ffa826e7/reward.svg)](https://make.fun/bounty/u-jackxyz72-deny-everything-the-cat-on-the-keyboard-ffa826e7)

Entry for the make.fun bounty above. `main.py` rasterises one
1024x1024 PNG by hand (pure standard library, deterministic, no
network) and writes it to `entry.png` in the output directory
(default `/output`, override with `MAKEFUN_OUTPUT_DIR`).

## The gag, per judging criterion

1. On subject: an orange tabby sits sprawled on a big keyboard, one
   paw still planted on the red ENTER key, gibberish glowing on the
   monitor behind it.
2. One-glance story: speech bubble "WHO, ME?", raised denying paw,
   flying keycaps, and the twist in red on screen - "REPLY-ALL
   SENT!" to "BOSS + ALL". The crime is already done.
3. Denying face: huge wide eyes at the viewer, raised slanted
   eyebrows, small round "o" mouth, and a tilted halo - innocence
   overacted.
4. Close-up legibility: the face fills the left half, keyboard rows
   and the ENTER label read at thumbnail size, screen text is large
   block lettering.
5. Twist: it is not merely cute - the reply-all to the boss makes
   the denial hopeless, which is the joke that sticks.

## Run

python3 -P -s main.py

## Validation

Rendered and inspected at full size and at 256px thumbnail size;
layout was revised twice (cat shrunk clear of the monitor, ENTER
label uncovered, banner text unclipped). Output verified as a
1024x1024 PNG of about 21 KB, well inside the 1 MiB gate, with a
read-back byte comparison in the program itself.
