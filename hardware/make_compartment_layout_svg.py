import sys
o=[];W,H=1300,960
def t(x,y,s,size=13,a="start",b=False,f="#111"):
    s=s.replace("&","&amp;").replace("<","&lt;").replace(">","&gt;")
    o.append(f'<text x="{x}" y="{y}" font-size="{size}" text-anchor="{a}" font-weight="{"bold" if b else "normal"}" fill="{f}">{s}</text>')
def r(x,y,w,h,fill,st="#333",sw=2,rx=0,dash=None):
    d=f' stroke-dasharray="{dash}"' if dash else ""
    o.append(f'<rect x="{x}" y="{y}" width="{w}" height="{h}" rx="{rx}" fill="{fill}" stroke="{st}" stroke-width="{sw}"{d}/>')
def ln(pts,c,w=3,dash=None):
    d=f' stroke-dasharray="{dash}"' if dash else ""
    o.append(f'<polyline points="{" ".join(f"{a},{b}" for a,b in pts)}" fill="none" stroke="{c}" stroke-width="{w}"{d} stroke-linejoin="round"/>')
o.append(f'<svg xmlns="http://www.w3.org/2000/svg" width="{W}" height="{H}" viewBox="0 0 {W} {H}" font-family="Helvetica, Arial, sans-serif"><rect width="{W}" height="{H}" fill="#fff"/>')
t(30,38,"Audio compartment (43 x 28 x 43 mm): carrier block layout and wiring",22,b=True)
# --- section view, 10 px/mm, origin: y=0 at cx, z=0 at bottom
S=10; cx=200; bz=560
def P(y,z): return cx+y*S, bz-z*S
t(30,75,"1. Section, looking along the 43 mm width (to scale)",16,b=True)
x0,y0=P(-14,43); r(x0,y0,28*S,43*S,"none","#999",2,dash="6,4"); t(cx,y0-8,"compartment 28 deep x 43 high",12,"middle",f="#666")
def box(y1,y2,z1,z2,fill,st="#333"):
    a,b=P(y1,z2); r(a,b,(y2-y1)*S,(z2-z1)*S,fill,st,1.5)
box(-13.5,13.5,0,2,"#bbb"); box(-13.5,-11.9,2,30,"#bbb"); box(11.9,13.5,2,30,"#bbb"); box(-11.9,-2,28,30,"#bbb"); box(2,11.9,28,30,"#bbb")
# ESP: tape 1, pcb 1.2, comps 3.5 ; height 18 standing on floor z 3..21
box(-11.9,-10.9,4,20,"#ffe08a"); box(-10.9,-9.7,3,21,"#3a7bd5"); box(-9.7,-6.2,5,19,"#9ec5f0")
# DFPlayer: plate at 11.9: tape 1, comps 2.5, pcb 1.6, header plastic 2.5, pins 6
box(10.9,11.9,4,22,"#ffe08a"); box(8.4,10.9,6,20,"#a7d8a7"); box(6.8,8.4,3,23.6,"#2e8b57"); box(4.3,6.8,4,22.6,"#333"); box(-1.7,4.3,5,6,"#999"); box(-1.7,4.3,20.5,21.5,"#999")
# buck + cap on shelf
box(-11,6,30,34,"#f4b183"); a,b=P(7,34); o.append(f'<circle cx="{a}" cy="{b}" r="40" fill="#c9b6e4" stroke="#333" stroke-width="1.5"/>')
t(P(0,0)[0],bz+22,"floor 2 mm",12,"middle")
lab=[(-10.3,24,"ESP32-C3 (chip side faces the player)"),(9.6,26,"DFPlayer (pins point to the ESP)"),(-2.5,36,"buck converter on the shelf"),(10,41.5,"470 uF")]
t(430,P(0,25)[1],"",12)
notes=["Grey = printed carrier (STL). Yellow = foam tape.",
 "ESP taped to the left plate, components facing in.",
 "DFPlayer taped to the right plate, header pins facing in.",
 "Gap pin tips to ESP parts: about 4.5 mm, so SOLDER",
 "  the wires to the pins (no Dupont plugs: too long).",
 "Shelf 2 mm at 28-30 mm; 13 mm free above for the",
 "  buck converter + capacitor (lying down).",
 "Slot 30 x 4 in the shelf for the wires; both 27 mm",
 "  ends are open (USB-C, speaker, robot cable).",
 "Fit check: carrier 42 x 27 x 30, 0.5 mm play each side."]
for i,s in enumerate(notes): t(500,110+i*20,s,13)
t(500,330,"Colours in the section:",13,b=True)
for i,(c,s) in enumerate([("#3a7bd5","ESP PCB"),("#9ec5f0","ESP parts (USB-C, chip)"),("#2e8b57","DFPlayer PCB"),("#a7d8a7","DFPlayer chip + SD socket"),("#333","header plastic"),("#999","header pins"),("#f4b183","buck converter"),("#c9b6e4","capacitor")]):
    r(500,345+i*22,14,14,c,"#333",1); t(522,357+i*22,s,13)
# --- wiring table
t(30,640,"2. Wires (all soldered, short, inside the carrier)",16,b=True)
rows=[("ESP GPIO4","1 kOhm","DFPlayer RX","across the gap; resistor in heat-shrink"),
("DFPlayer TX","","ESP GPIO5","across the gap"),
("DFPlayer BUSY","","ESP GPIO3","across the gap"),
("ESP GND","","DFPlayer GND","across the gap; also to buck OUT- and robot GND"),
("buck OUT+ (5.0 V)","470 uF to GND at the player","DFPlayer VCC","down through the shelf slot"),
("robot header TX / RX","","ESP GPIO6 / GPIO7","existing robot cable, open end"),
("robot 3V3","only robot A (5V pad burned)","ESP 3V3","robot B: leave robot 3V3 unconnected"),
("buck OUT+ (5.0 V)","only robot B","ESP 5V","robot A: nothing on the ESP 5V spot"),
("DFPlayer SPK_1 / SPK_2","","speaker + / -","open end, to the rear niche; never to GND")]
y=668
for i,(a,b_,c,d) in enumerate(rows):
    if i%2==0: r(30,y-16+i*26,1240,26,"#f5f5f5","none",0)
    t(40,y+i*26,a,13,b=True); t(260,y+i*26,"→ "+(b_+" → " if b_ else ""),13); t(560,y+i*26,c,13,b=True); t(780,y+i*26,d,13,f="#444")
t(30,925,"Electrical diagram with both power variants: power_wiring.png. Not yet checked: exact SuperMini/DFPlayer thickness with parts, buck module size (shelf fits up to 40 x 23 mm).",12,f="#444")
o.append("</svg>")
open(sys.argv[1],"w").write("\n".join(o))
