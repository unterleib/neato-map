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
# --- section view, 10 px/mm: x horizontal (43 wide), z vertical
S=9; cx=230; bz=560
def P(x,z): return cx+x*S, bz-z*S
t(30,75,"1. Front view into the compartment (to scale): ESP on the floor, MP3 player above it, pins down",16,b=True)
x0,y0=P(-21.5,43); r(x0,y0,43*S,43*S,"none","#999",2,dash="6,4"); t(cx,y0-8,"compartment 43 wide x 43 high (28 deep)",12,"middle",f="#666")
def box(x1,x2,z1,z2,fill,st="#333"):
    a,b=P(x1,z2); r(a,b,(x2-x1)*S,(z2-z1)*S,fill,st,1.5)
box(-21,21,0,2,"#bbb"); box(-20,21,28,30,"#ddd","#999")
box(-20,6,28,30,"#bbb"); box(18,20,28,30,"#bbb")
o.append(f'<rect x="{P(-20,30)[0]}" y="{P(-20,30)[1]}" width="{40*S}" height="{28*S}" fill="none" stroke="#999" stroke-width="1" stroke-dasharray="3,3"/>')
# ESP on floor: tape 1, pcb 1, parts 3.5; 22.5 long, USB-C at +x end
box(-1,21,2,3,"#ffe08a"); box(-1.5,21,3,4,"#3a7bd5"); box(2,19,4,7.5,"#9ec5f0"); box(18,21.5,4,7.2,"#9ec5f0")
# DFPlayer under shelf: tape 27..28, parts 24.5..27, pcb 22.9..24.5, plastic 20.4..22.9, pins 14.4..20.4
box(-19,1.6,27,28,"#ffe08a"); box(-17,0,24.5,27,"#a7d8a7"); box(-19,1.6,22.9,24.5,"#2e8b57")
box(-19,-16.5,20.4,22.9,"#333"); box(-0.9,1.6,20.4,22.9,"#333")
box(-18,-17.4,14.4,20.4,"#999"); box(0.2,0.8,14.4,20.4,"#999")
# buck + cap on shelf
box(-19,3,30,34,"#f4b183"); a,b=P(11,34); o.append(f'<circle cx="{a}" cy="{b}" r="{4*S}" fill="#c9b6e4" stroke="#333" stroke-width="1.5"/>')
t(P(12,30)[0],P(12,31.5)[1],"slot",11,"middle",f="#444")
t(P(20,5)[0]+28,P(20,5)[1],"USB-C",11,f="#444")
t(P(-19,25)[0]-14,P(-19,25)[1],"SD",11,"end",f="#444")
notes=["Grey = printed carrier (STL), seen from the front;",
 "  the two 42 x 28 side walls are behind/in front.",
 "Yellow = foam tape.",
 "ESP flat on the floor, chip side UP, USB-C to one end.",
 "MP3 player taped UNDER the shelf, header pins DOWN",
 "  toward the ESP; its SD edge points to the other end.",
 "About 7 mm between the pin tips and the ESP parts:",
 "  solder the wires to the pins (no Dupont plugs).",
 "Buck converter + 470 uF on top of the shelf (13 mm",
 "  free); wires go down through the 12 x 6 slot.",
 "Both ends open: USB-C, SD card, speaker, robot cable.",
 "Carrier 42 x 27 x 30, 0.5 mm play each side."]
for i,s in enumerate(notes): t(660,110+i*20,s,13)
t(660,370,"Colours:",13,b=True)
for i,(c,s) in enumerate([("#3a7bd5","ESP PCB"),("#9ec5f0","ESP parts / USB-C"),("#2e8b57","DFPlayer PCB"),("#a7d8a7","DFPlayer chip + SD socket"),("#333","header plastic"),("#999","header pins"),("#f4b183","buck converter"),("#c9b6e4","capacitor")]):
    r(660+(i//4)*200,385+(i%4)*22,14,14,c,"#333",1); t(682+(i//4)*200,397+(i%4)*22,s,13)
# --- wiring table
t(30,640,"2. Wires (all soldered, short, inside the carrier)",16,b=True)
rows=[("ESP GPIO4","1 kOhm","DFPlayer RX","down across the gap; resistor in heat-shrink"),
("DFPlayer TX","","ESP GPIO5","across the gap"),
("DFPlayer BUSY","","ESP GPIO3","across the gap"),
("ESP GND","","DFPlayer GND","across the gap; also to buck OUT- and robot GND"),
("buck OUT+ (5.0 V)","470 uF to GND at the player","DFPlayer VCC","through the shelf slot"),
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
