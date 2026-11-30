"""1:1 speaker grille drill template, taped on the OUTSIDE of the shell.
Usage: python3 make_speaker_grille_outside.py out.pdf"""
import sys
from reportlab.lib.pagesizes import letter
from reportlab.lib.units import mm
from reportlab.pdfgen import canvas
SPK_L, SPK_W = 40.3, 28.3          # speaker box (measured)
CONE_A, CONE_B = 17.5, 11.5        # half axes of the drilled area (inside the cone)
HOLE, PITCH = 3.0, 5.0             # hole diameter, hex pitch
c = canvas.Canvas(sys.argv[1], pagesize=letter); W, H = letter
c.setTitle("Speaker grille template (outside)")
c.setFont("Helvetica-Bold", 13)
c.drawString(20*mm, H-20*mm, "Speaker grille - drill template for the OUTSIDE - print at 100% / \"Actual size\" (Letter)")
c.setFont("Helvetica", 10)
c.drawString(20*mm, H-27*mm, "Check: the bar below must measure exactly 50 mm. If not, the print is scaled - reprint.")
y = H-38*mm; c.setLineWidth(1.2); c.line(20*mm, y, 70*mm, y)
for x in (20, 70): c.line(x*mm, y-2*mm, x*mm, y+2*mm)
c.drawCentredString(45*mm, y+3*mm, "50 mm")
cx, cy = 60*mm, H-90*mm
c.setLineWidth(0.8); c.setDash(3, 2)
c.roundRect(cx-SPK_L/2*mm, cy-SPK_W/2*mm, SPK_L*mm, SPK_W*mm, 3*mm); c.setDash()
n = 0; row = 0; yy = -CONE_B
while yy <= CONE_B + 1e-6:
    off = (PITCH/2) if row % 2 else 0
    xx = -CONE_A - PITCH + off
    while xx <= CONE_A + PITCH:
        if (xx/CONE_A)**2 + (yy/CONE_B)**2 <= 1.0 - 1e-9 or (xx == 0 and yy == 0):
            c.circle(cx+xx*mm, cy+yy*mm, HOLE/2*mm); n += 1
        xx += PITCH
    yy += PITCH*0.866; row += 1
c.setLineWidth(0.3); c.line(cx-26*mm, cy, cx+26*mm, cy); c.line(cx, cy-20*mm, cx, cy+20*mm)
c.setFont("Helvetica-Bold", 10); c.drawString(cx+30*mm, cy+12*mm, f"{n} holes, drill {HOLE:g} mm")
c.setFont("Helvetica", 8.5)
t = ["dashed = speaker box 40.3 x 28.3 mm (behind the wall)",
     "1. From the INSIDE: hold the speaker where it will sit and drill",
     "   one 2 mm pilot through the wall at the cone centre.",
     "2. OUTSIDE: push a pin through the template centre into that",
     "   pilot hole, line the crosshair up level, tape it down.",
     "3. Centre punch every circle, drill 2 mm, then 3 mm.",
     "   Back the wall with a wood block; low speed for plastic.",
     "4. Deburr. Optional: glue fabric/mesh behind the holes.",
     "Curved wall: the template bends with it, that is fine."]
for i, s in enumerate(t): c.drawString(cx+30*mm, cy+5*mm-i*4.3*mm, s)
c.showPage(); c.save()
print(n, "holes")
