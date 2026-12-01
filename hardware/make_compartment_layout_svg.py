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
# --- side view: x along 43, z up, 9 px/mm
S=9; cx=230; bz=560
def P(x,z): return cx+x*S, bz-z*S
t(30,75,"1. Side view (to scale): slide-in carrier, boards standing at the two ends facing each other",16,b=True)
x0,y0=P(-21.5,43); r(x0,y0,43*S,43*S,"none","#999",2,dash="6,4"); t(cx,y0-8,"compartment 43 long x 43 high (28 deep)",12,"middle",f="#666")
def box(x1,x2,z1,z2,fill,st="#333"):
    a,b=P(x1,z2); r(a,b,(x2-x1)*S,(z2-z1)*S,fill,st,1.5)
box(-21,13.5,0,2,"#bbb"); box(19.4,21,0,2,"#bbb"); box(13.5,19.4,0,2,"#eee","#bbb")
box(-21,-19.4,2,24,"#bbb"); box(19.4,21,2,24,"#bbb"); box(-5.5,-4,2,5,"#bbb"); box(4,5.5,2,5,"#bbb")
# DFPlayer at left plate: tape, comps, pcb, header, pins pointing +x
box(-19.4,-18.4,3,23,"#ffe08a"); box(-18.4,-15.9,5,21,"#a7d8a7"); box(-15.9,-14.3,2.5,23.1,"#2e8b57"); box(-14.3,-11.8,3,22.5,"#333")
for z in (4,7,10,13,16,19,22): box(-11.8,-5.8,z-0.3,z+0.3,"#999")
# ESP at right plate, standing on compartment floor through the floor cut
box(18.4,19.4,1,21,"#ffe08a"); box(17.2,18.4,0.3,22.8,"#3a7bd5"); box(13.9,17.2,3,20,"#9ec5f0")
a,b=P(0,6); o.append(f'<circle cx="{a}" cy="{b}" r="{4*S}" fill="#c9b6e4" stroke="#333" stroke-width="1.5"/>')
t(P(0,6)[0],P(0,6)[1]+4,"470 uF",11,"middle")
t(P(16,-1.5)[0],P(16,-1.5)[1]+12,"floor cut: ESP sits on the robot floor",11,"middle",f="#444")
notes=["Grey = printed carrier (STL): floor 42 x 27 + two end",
 "  plates 27 wide x 22 high. Sides and top open.",
 "Yellow = foam tape.",
 "MP3 player taped to the left plate, pins facing the ESP.",
 "ESP taped to the right plate, chip facing the player;",
 "  the floor is cut out under it, so the ESP stays at the",
 "  same height as now (USB-C lines up with your hole).",
 "Capacitor lies between the two ribs in the middle.",
 "About 18 mm free between pin tips and ESP for wires.",
 "Pre-mount and wire everything on the bench, then slide",
 "  the carrier straight down into the compartment.",
 "Prints flat on its floor, no supports (no overhangs)."]
for i,s in enumerate(notes): t(660,110+i*20,s,13)
t(660,370,"Colours:",13,b=True)
for i,(c,s) in enumerate([("#3a7bd5","ESP PCB"),("#9ec5f0","ESP parts / USB-C"),("#2e8b57","DFPlayer PCB"),("#a7d8a7","DFPlayer chip + SD socket"),("#333","header plastic"),("#999","header pins"),("#ffe08a","foam tape"),("#c9b6e4","capacitor")]):
    r(660+(i//4)*200,385+(i%4)*22,14,14,c,"#333",1); t(682+(i//4)*200,397+(i%4)*22,s,13)
# --- wiring table
t(30,640,"2. Wires (all soldered, short, inside the carrier)",16,b=True)
rows=[("ESP GPIO4","1 kOhm","DFPlayer RX","across the gap; resistor in heat-shrink"),
("DFPlayer TX","","ESP GPIO5","across the gap"),
("DFPlayer BUSY","","ESP GPIO3","across the gap"),
("ESP GND","","DFPlayer GND","across the gap; also to buck OUT- and robot GND"),
("buck OUT+ (5.0 V)","470 uF to GND at the player","DFPlayer VCC","buck sits outside the compartment"),
("robot header TX / RX","","ESP GPIO6 / GPIO7","existing robot cable, open end"),
("robot 3V3","only robot A (5V pad burned)","ESP 3V3","robot B: leave robot 3V3 unconnected"),
("buck OUT+ (5.0 V)","only robot B","ESP 5V","robot A: nothing on the ESP 5V spot"),
("DFPlayer SPK_1 / SPK_2","","speaker + / -","open end, to the rear niche; never to GND")]
y=668
for i,(a,b_,c,d) in enumerate(rows):
    if i%2==0: r(30,y-16+i*26,1240,26,"#f5f5f5","none",0)
    t(40,y+i*26,a,13,b=True); t(260,y+i*26,"→ "+(b_+" → " if b_ else ""),13); t(560,y+i*26,c,13,b=True); t(780,y+i*26,d,13,f="#444")
t(30,925,"Electrical diagram with both power variants: power_wiring.png. Not yet checked: exact SuperMini/DFPlayer thickness with parts, where the buck converter goes (outside this compartment).",12,f="#444")
o.append("</svg>")
open(sys.argv[1],"w").write("\n".join(o))
