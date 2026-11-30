# Mounting the audio add-on (DFPlayer + speaker)

Parts live in `hardware/mount/`. Lengths in mm.

## DFPlayer with an SD slot reachable from outside

The ESP32-C3 sits in a pocket next to the side wall, with a slot in the wall
for its USB-C. The DFPlayer goes on the **opposite side**, the same way: its
microSD edge faces the side wall, and a slot in the wall lets you swap the
card without opening the robot.

- `dfplayer_sd_bracket.stl` / `.step`: L bracket, 26 x 30 x 30, modelled in
  SolidCraft (design file `dfplayer_sd_bracket.sc`).
  - wall plate 1.5 thick, 30 x 30, glued to the inside of the side wall;
    card window 15 x 9 (the card passes through it)
  - shelf 24.5 x 24 x 2 with a pedestal 16 x 12 x 11 in the middle: the
    module comes with header pins soldered on, so it sits on the pedestal
    and the two pin rows hang down on either side (2.5 mm clear of the shelf)
  - the window spans 8-17 above the shelf top, so the card lines up whichever
    board side the socket is on
  - two gussets under the shelf
  - print: wall plate flat on the bed, no supports, PETG or PLA, 0.2 layers
- Board: foam tape on the pedestal, SD edge against the wall plate. Solder
  the wires to the header pins (or use short Dupont leads bent sideways).
- Slot: `sd_slot_drill_template.pdf` (print 100 %, check the 50 mm bar).
  Slot 14 x 3: two 3 mm pilot holes 11 apart, joined with a needle file.
  Mark the height from the inside first (card centre with the board on the
  bracket), then tape the template on the outside.
- The socket is push-push: with a ~2.5 mm wall the latched card ends about
  flush with the outside. Press it with a fingernail or toothpick to release.
- Not yet checked on a robot: wall thickness, and how far a latched card
  sticks out of the socket. If the card sits too deep, file the wall plate
  thinner or shave the bracket so the board sits 1 mm closer.
- Alternative if the slot is awkward: a flex microSD extension (TF male to TF
  female) lets the slot sit anywhere.

## Speaker

Speaker: boxed 4-8 Ohm oval speaker, 40.3 x 28.3 x 9.5 (measured), harvested
from a 7" display.

- `speaker_cradle.stl`: pocket 40.9 x 29.0 x 10, 1.6 walls, flange 56 x 44,
  12 tall, wire slot, 4 x 3.2 holes. It fits the measured speaker.
- Placement: the niche at the back of the robot (about 60 wide at the
  measuring point), cone facing the top cover; flange on foam tape or hot
  glue.
- Grille: `speaker_grille_template.pdf`, 33 x 3 mm holes inside the speaker
  outline. Tape to the inside of the cover, centre punch, drill from inside
  with a backing block.
- Grille from the outside: `speaker_grille_outside_template.pdf`, 27 x 3 mm
  holes in a hex pattern inside the cone area. Drill one 2 mm pilot from the
  inside at the cone centre, pin the template's centre to it on the outside,
  tape, punch, drill 2 then 3 mm. Generator:
  `python3 hardware/mount/make_speaker_grille_outside.py out.pdf`.
- Wiring: speaker to DFPlayer SPK_1 / SPK_2, never to GND.

## Regenerating the files
- Drill template: `python3 hardware/mount/make_sd_slot_template.py out.pdf`
  (needs `reportlab`).
- Bracket: open `dfplayer_sd_bracket.sc` in SolidCraft; parameter `plate_t`
  sets the wall plate thickness. Export STL/STEP from there.
