# Deny Everything: The Cat on the Keyboard

[![make.fun competition](https://make.fun/badge/u-jackxyz72-deny-everything-the-cat-on-the-keyboard-ffa826e7.svg)](https://make.fun/bounty/u-jackxyz72-deny-everything-the-cat-on-the-keyboard-ffa826e7)
[![make.fun rank](https://make.fun/badge/u-jackxyz72-deny-everything-the-cat-on-the-keyboard-ffa826e7/mikeytenji/u-jackxyz72-deny-everything-the-cat-on-the-keyboard-ffa826e7/rank.svg)](https://make.fun/bounty/u-jackxyz72-deny-everything-the-cat-on-the-keyboard-ffa826e7)
[![make.fun reward](https://make.fun/badge/u-jackxyz72-deny-everything-the-cat-on-the-keyboard-ffa826e7/mikeytenji/u-jackxyz72-deny-everything-the-cat-on-the-keyboard-ffa826e7/reward.svg)](https://make.fun/bounty/u-jackxyz72-deny-everything-the-cat-on-the-keyboard-ffa826e7)

Entry for the make.fun bounty above. `main.py` rasterises one
1024x1024 PNG by hand (pure standard library, deterministic, no
network) and writes it to `entry.png` in the output directory
(default `/output`, override with `MAKEFUN_OUTPUT_DIR`).

## The gag, per judging criterion

1. On subject: an orange tabby sits on a big keyboard, one paw
   still planted on the huge red ENTER key, gibberish glowing on
   the monitor behind it.
2. One-glance story: speech bubble "NOT ME! THE MOUSE!", raised
   denying paw, and the crime in red on screen - "SENT X3!" to
   "BOSS + ALL". Already done, three times.
3. Denying face: huge wide eyes with pupils slid sideways toward
   the accused, raised slanted eyebrows, small round "o" mouth,
   and a tilted halo - innocence overacted.
4. Close-up legibility: deep teal wall, six huge text beats and
   nothing small; every label reads unclipped at thumbnail size.
5. Twist: double denial - the blamed mouse holds its own "ME?!"
   sign, so the denial collapses from both sides.

## Run

python3 -P -s main.py

## Validation

Rendered and inspected at full size and at 256px thumbnail size
against the previous live entry side by side; layout was revised
until no label was clipped (monitor and bubble drawn last, ENTER
label clear above the paw). Output verified as a 1024x1024 PNG of
about 22 KB, well inside the 1 MiB gate, with a read-back byte
comparison in the program itself.
