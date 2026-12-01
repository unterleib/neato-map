import sys
from reportlab.lib.pagesizes import letter
from reportlab.lib.units import mm
from reportlab.pdfgen import canvas
out=sys.argv[1]
c=canvas.Canvas(out,pagesize=letter); W,H=letter
c.setTitle("SD card slot drill template")
c.setFont("Helvetica-Bold",13); c.drawString(20*mm,H-20*mm,"DFPlayer SD card slot - drill template - print at 100% / \"Actual size\" (Letter)")
c.setFont("Helvetica",10); c.drawString(20*mm,H-27*mm,"Check: the bar below must measure exactly 50 mm. If not, the print is scaled - reprint.")
y=H-38*mm; c.setLineWidth(1.2); c.line(20*mm,y,70*mm,y)
for x in (20,70): c.line(x*mm,y-2*mm,x*mm,y+2*mm)
c.drawCentredString(45*mm,y+3*mm,"50 mm")
# main figure: view from OUTSIDE onto the side wall
cx,cy=50*mm,H-85*mm
c.setFont("Helvetica-Bold",11); c.drawString(20*mm,H-55*mm,"A. Side wall, seen from OUTSIDE (tape to the outside of the wall)")
# board outline dashed (behind wall) 20.6 wide, PCB edge; shelf line
c.setDash(3,2); c.setLineWidth(0.6)
c.rect(cx-10.3*mm,cy-2.5*mm-1.6*mm,20.6*mm,1.6*mm)   # PCB edge seen end-on
c.rect(cx-12.5*mm,cy-2.5*mm-1.6*mm-2*mm,25*mm,2*mm)  # bracket shelf
c.setDash()
c.setFont("Helvetica",7.5)
c.drawString(cx-25*mm,cy-20*mm,"dashed: DFPlayer board edge (20.6 mm) on the bracket shelf, behind the wall")
# slot 14 x 3 rounded
c.setLineWidth(1.2); c.roundRect(cx-7*mm,cy-1.5*mm,14*mm,3*mm,1.5*mm)
# pilot holes 3 mm at +-5.5
c.setLineWidth(0.6)
for dx in (-5.5,5.5): c.circle(cx+dx*mm,cy,1.5*mm)
# crosshair
c.setLineWidth(0.3); c.line(cx-25*mm,cy,cx+25*mm,cy); c.line(cx,cy-15*mm,cx,cy+15*mm)
c.circle(cx,cy,0.4*mm,fill=1)
c.setFont("Helvetica-Bold",9); c.drawString(cx+30*mm,cy+8*mm,"SLOT 14 x 3 mm (solid outline)")
c.setFont("Helvetica",8.5)
t=["1. Centre punch the two small circles, drill 3 mm (pilot holes 11 mm apart).",
   "2. Join them with a 3 mm bit (wiggle) or a needle file to the solid outline.",
   "3. Deburr inside and out. Test-fit an SD card: it must pass without touching.",
   "Height: slot centre = card centre. Put the DFPlayer on its pedestal, hold",
   "the bracket against the wall and mark the card centre from inside first."]
for i,s in enumerate(t): c.drawString(cx+30*mm,cy+3*mm-i*4.2*mm,s)
# B: microSD check
bx,by=30*mm,H-127*mm
c.setFont("Helvetica-Bold",11); c.drawString(20*mm,H-112*mm,"B. Card check (1:1)")
c.setFont("Helvetica",8.5); c.drawString(20*mm,H-118*mm,"Lay a microSD card on this outline (11 x 15 mm). It must match. Its 11 mm end goes through the slot.")
c.setLineWidth(0.8); c.rect(bx,by-15*mm,11*mm,15*mm)
c.setDash(2,2); c.roundRect(bx-1.5*mm,by+0.5*mm,14*mm,3*mm,1.5*mm); c.setDash()
c.drawString(bx+18*mm,by-2*mm,"dashed above the card = slot width (14 mm), 1.5 mm free each side")
# C: side section
sx,sy=40*mm,H-190*mm
c.setFont("Helvetica-Bold",11); c.drawString(20*mm,H-160*mm,"C. Section through wall and bracket (not to scale)")
c.setLineWidth(1)
c.rect(sx,sy-20*mm,3*mm,40*mm)                # wall
c.rect(sx+3*mm,sy-6*mm,30*mm,2*mm)            # shelf
c.rect(sx+4*mm,sy-4*mm,21*mm,1.6*mm)          # pcb
c.setFillGray(0.6); c.rect(sx-0.5*mm,sy-2.1*mm,14*mm,0.8*mm,fill=1); c.setFillGray(0)  # card
c.setFont("Helvetica",8)
c.drawString(sx+36*mm,sy+6*mm,"wall ~2.5-3 mm (measure)")
c.drawString(sx+36*mm,sy+1*mm,"card latched: outer end ~flush with the outside of the wall")
c.drawString(sx+36*mm,sy-4*mm,"push with a fingernail/toothpick to release (push-push socket)")
c.drawString(sx+36*mm,sy-9*mm,"board SD edge 1 mm from the inside of the wall (bracket stop)")
c.drawString(sx+36*mm,sy-14*mm,"board sits on an 11 mm pedestal; header pins hang down beside it")
c.setFont("Helvetica-Oblique",8)
c.drawString(20*mm,22*mm,"Uncertain until checked on the robot: wall thickness and how far the latched card sticks out of the socket. If the card sits too deep, file the")
c.drawString(20*mm,18*mm,"bracket stop 1 mm shorter. Alternative: a microSD extension cable (flex, TF male to TF female) lets the slot sit anywhere.")
c.showPage()
# page 2: carrier version (board standing, card vertical)
c.setFont("Helvetica-Bold",13); c.drawString(20*mm,H-20*mm,"Page 2 - SD slot for the slide-in carrier (card stands upright) - print at 100%")
c.setFont("Helvetica",10); c.drawString(20*mm,H-27*mm,"Check: the bar below must measure exactly 50 mm.")
y=H-38*mm; c.setLineWidth(1.2); c.line(20*mm,y,70*mm,y)
for x in (20,70): c.line(x*mm,y-2*mm,x*mm,y+2*mm)
c.drawCentredString(45*mm,y+3*mm,"50 mm")
cx,cy=60*mm,H-100*mm
c.setLineWidth(1.2); c.roundRect(cx-1.5*mm,cy-7*mm,3*mm,14*mm,1.5*mm)
c.setLineWidth(0.6)
for dy in (-5.5,5.5): c.circle(cx,cy+dy*mm,1.5*mm)
c.setLineWidth(0.3); c.line(cx-15*mm,cy,cx+15*mm,cy); c.line(cx,cy-20*mm,cx,cy+20*mm)
c.setFont("Helvetica-Bold",9); c.drawString(cx+22*mm,cy+12*mm,"VERTICAL SLOT 3 x 14 mm, on the outer (front) wall,")
c.drawString(cx+22*mm,cy+8*mm,"same wall as the USB-C hole, at the MP3 player end")
c.setFont("Helvetica",8.5)
for i,s2 in enumerate(["Expected position (check from inside first!):",
 "- slot centre about 4-5 mm from the compartment's end wall",
 "  on the MP3 player side,",
 "- about 12 mm above the compartment floor (card centre).",
 "Best: put the wired carrier in, push a needle through the",
 "  wall at the SD socket from inside, then centre this on it.",
 "Drill the two 3 mm circles, file between them, deburr.",
 "The board's far edge rests on the stop rib, so the SD edge",
 "  sits about 1 mm from the inside of the wall."]):
    c.drawString(cx+22*mm,cy+1*mm-i*4.3*mm,s2)
c.showPage(); c.save()
