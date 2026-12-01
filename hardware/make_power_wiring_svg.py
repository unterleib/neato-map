import sys
W,H=1300,1290
o=[]
def t(x,y,s,size=14,anchor="start",bold=False,fill="#111"):
    s=s.replace("&","&amp;").replace("<","&lt;")
    o.append(f'<text x="{x}" y="{y}" font-size="{size}" text-anchor="{anchor}" font-weight="{"bold" if bold else "normal"}" fill="{fill}">{s}</text>')
def box(x1,y1,x2,y2,fill,title,sub=None):
    o.append(f'<rect x="{x1}" y="{y1}" width="{x2-x1}" height="{y2-y1}" rx="10" fill="{fill}" stroke="#333" stroke-width="2"/>')
    t((x1+x2)/2,y1+24,title,16,"middle",True)
    if sub: t((x1+x2)/2,y1+42,sub,12,"middle",False,"#444")
def pin(x,y,label,side,note=None):
    o.append(f'<circle cx="{x}" cy="{y}" r="5" fill="#fff" stroke="#333" stroke-width="2"/>')
    if side=="R": t(x-12,y+5,label,13,"end",True)
    else: t(x+12,y+5,label,13,"start",True)
def wire(pts,color,w=3,dash=None):
    d=" ".join(f"{x},{y}" for x,y in pts)
    da=f' stroke-dasharray="{dash}"' if dash else ""
    o.append(f'<polyline points="{d}" fill="none" stroke="{color}" stroke-width="{w}"{da} stroke-linejoin="round"/>')
def dot(x,y,c): o.append(f'<circle cx="{x}" cy="{y}" r="5" fill="{c}"/>')
def cross(x,y):
    o.append(f'<path d="M{x-9},{y-9} L{x+9},{y+9} M{x-9},{y+9} L{x+9},{y-9}" stroke="#c00" stroke-width="3"/>')
R5,R3,GN,DT="#d62728","#ff7f0e","#111","#1f77b4"
def panel(oy,title,variant):
    t(30,oy+30,title,19,"start",True)
    box(40,oy+50,220,oy+290,"#f2f2f2","Robot Wi-Fi header","(where the old module sat)")
    pin(220,oy+110,"3V3","R"); pin(220,oy+160,"TX","R"); pin(220,oy+210,"RX","R"); pin(220,oy+260,"GND","R")
    box(40,oy+300,220,oy+430,"#fff4e0","Buck converter","set to 5.0 V first!")
    pin(220,oy+370,"OUT +","R"); pin(220,oy+410,"OUT -","R")
    t(40,oy+452,"IN +/- from the robot's other supply",12,fill="#444")
    box(480,oy+70,680,oy+430,"#e8f1fb","ESP32-C3","SuperMini (fang)")
    pin(480,oy+110,"3V3","L"); pin(480,oy+160,"GPIO6 (RX)","L"); pin(480,oy+210,"GPIO7 (TX)","L"); pin(480,oy+260,"GND","L"); pin(480,oy+370,"5V","L")
    pin(680,oy+160,"GPIO4","R"); pin(680,oy+210,"GPIO5","R"); pin(680,oy+260,"GPIO3","R")
    box(920,oy+70,1090,oy+430,"#eaf7ea","DFPlayer Mini")
    pin(920,oy+160,"RX","L"); pin(920,oy+210,"TX","L"); pin(920,oy+260,"BUSY","L"); pin(920,oy+370,"VCC","L"); pin(920,oy+410,"GND","L")
    pin(1090,oy+160,"SPK_1","R"); pin(1090,oy+210,"SPK_2","R")
    o.append(f'<rect x="1140" y="{oy+150}" width="110" height="70" rx="20" fill="#ddd" stroke="#333" stroke-width="2"/>'); t(1195,oy+190,"Speaker",14,"middle",True)
    wire([(1090,oy+160),(1140,oy+170)],GN,2); wire([(1090,oy+210),(1140,oy+200)],GN,2)
    t(1195,oy+245,"never to GND",12,"middle",fill="#c00")
    # robot data
    wire([(220,oy+160),(480,oy+160)],DT); wire([(220,oy+210),(480,oy+210)],"#2ca02c")
    t(350,oy+153,"robot TX -> ESP RX",11,"middle",fill="#444"); t(350,oy+203,"ESP TX -> robot RX",11,"middle",fill="#444")
    # ground bus
    wire([(220,oy+260),(480,oy+260)],GN)
    wire([(220,oy+410),(270,oy+410),(270,oy+260)],GN); dot(270,oy+260,GN)
    wire([(920,oy+410),(890,oy+410),(890,oy+490),(270,oy+490),(270,oy+410)],GN); dot(270,oy+410,GN)
    # 5V
    wire([(220,oy+370),(310,oy+370),(310,oy+465),(850,oy+465),(850,oy+370),(920,oy+370)],R5)
    if variant=="A":
        wire([(220,oy+110),(480,oy+110)],R3); t(350,oy+103,"3.3 V powers the ESP",11,"middle",fill="#444")
        cross(480,oy+370); t(470,oy+395,"pad burned off: leave empty",12,"end",fill="#c00")
    else:
        wire([(310,oy+370),(480,oy+370)],R5); dot(310,oy+370,R5)
        cross(220,oy+110); t(235,oy+95,"3V3: NOT connected",12,fill="#c00")
    # capacitor between 850 and 890 at y=440
    y=oy+440
    wire([(850,y),(866,y)],R5,2); wire([(874,y),(890,y)],GN,2)
    o.append(f'<path d="M866,{y-10} L866,{y+10} M874,{y-10} L874,{y+10}" stroke="#111" stroke-width="3"/>')
    dot(850,y,R5); dot(890,y,GN)
    t(870,oy+520,"470 uF / 16 V at the module (+ to 5V, stripe to GND)",12,"middle",fill="#444")
    # resistor GPIO4 -> RX
    wire([(680,oy+160),(770,oy+160)],DT); wire([(830,oy+160),(920,oy+160)],DT)
    o.append(f'<rect x="770" y="{oy+150}" width="60" height="20" fill="#fff" stroke="#111" stroke-width="2"/>'); t(800,oy+145,"1 kOhm",12,"middle",True)
    wire([(920,oy+210),(680,oy+210)],"#2ca02c"); wire([(920,oy+260),(680,oy+260)],"#9467bd")
    t(800,oy+253,"BUSY",11,"middle",fill="#444")
o.append(f'<svg xmlns="http://www.w3.org/2000/svg" width="{W}" height="{H}" viewBox="0 0 {W} {H}" font-family="Helvetica, Arial, sans-serif">')
o.append(f'<rect width="{W}" height="{H}" fill="#fff"/>')
t(30,40,"Power + MP3 wiring with a 5 V buck converter (two variants)",22,bold=True)
panel(60,"A) ESP 5V pad damaged: ESP runs on the robot's 3.3 V, DFPlayer on the buck's 5 V","A")
o.append(f'<line x1="20" y1="610" x2="{W-20}" y2="610" stroke="#bbb" stroke-width="2"/>')
panel(630,"B) ESP 5V pad OK: ESP and DFPlayer both on the buck's 5 V; robot header gives only data + GND","B")
y=1180
for i,s in enumerate([
 "All GNDs are one net: robot header GND, buck OUT-, ESP GND, DFPlayer GND.",
 "Never feed 5 V into the ESP's 3V3 pin. Measure the buck output (5.0-5.1 V) before connecting anything.",
 "A: with USB plugged in, the ESP's own regulator also drives 3V3. Short USB sessions for flashing are fine; prefer OTA updates.",
 "Colours: red 5 V, orange 3.3 V, black GND, blue/green UART, purple BUSY."]):
    t(30,y+i*22,s,14)
o.append("</svg>")
open(sys.argv[1],"w").write("\n".join(o))
