# The design: every thing in words, before anything is built

`S` = this skill's `scripts`.

Places and sizes are half a design. A town that stood within .6 % of the drawing's places was still refused: a river seen in only one of the pictures had been left out, and a sign had the right place but a childish shape. Nobody had written down what the pictures show, so nobody missed it.
1. Cut the sheet into its single pictures and **enlarge each to about 1200 px** before you describe it; small things (signs, lamps, rims) x6. At the sheet's own size an ornament is 40 px and looks simpler than it is.
2. `parts.json` (form: head of `S/detail.py`): one entry a thing, 15-30 a picture. `is` holds the shape from top to bottom, counts, proportion, profile, colours in hex, what it hangs on or stands in; so exact that somebody who never saw the picture would draw the same thing. A bare name ("sign", "gate", "tree") is no entry.
3. `python S/detail.py list parts.json`: nothing without words and numbers, no field of the picture undescribed. Sky, open sea, the far wall of a room are things too (id begins with "backdrop"); a box over 30 % of the picture counts only for them: divide a cliff or a meadow into its parts.
4. **Shown in one picture, absent in another: it is built.** Find where it fits so that the other picture still holds. Only whoever ordered the work may leave a thing out; until then it is an open point at the TOP of your answer, not a line at the end of a state file.
5. Whoever builds gets the entries word for word plus the enlarged crop. Afterwards fill in `ours` and `state`, `python S/detail.py sheet parts.json`: every thing side by side. "Present" is not "same". `detail.py gate` PASS = nothing undescribed, missing or different. After the allowed rounds it may still say NOT YET: hand in with its list as it is, never write "same" to make it pass.
