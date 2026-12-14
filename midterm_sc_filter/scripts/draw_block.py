"""Fig. 1 (filter block diagram) and the switched-capacitor branch detail."""
import sys, os
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "..", "common", "report"))
from bd_lib import Diagram

d = Diagram(width=11.0, height=5.5)
y = 3.6
b1 = d.box(1.9, y, 'SC branch\nC_{1} = 10 fF', w=1.6, h=0.8)
s1 = d.summer(3.5, y, signs={'left': '+', 'bot': '−'})
a1 = d.amp(4.9, y, 'OTA1')
b4 = d.box(7.1, y, 'SC branch\nC_{4} = 10 fF', w=1.6, h=0.8)
a2 = d.amp(9.0, y, 'OTA2')
d.wire([(0.3, y), b1.left], arrow=True); d.text(0.55, y + 0.4, 'V_{in}\nVIP/VIN')
d.wire([b1.right, s1.left], arrow=True)
d.wire([s1.right, a1.inp], arrow=True)
d.wire([a1.out, b4.left], arrow=True)
d.wire([b4.right, a2.inp], arrow=True)
d.wire([a2.out, (10.8, y)], arrow=True); d.text(10.45, y + 0.4, 'V_{out}\nVOP/VON')
# integrating capacitors
for a, x0, x1, nm in ((a1, 4.15, 5.75, 'C_{I1} = 229.6 fF'), (a2, 8.25, 9.85, 'C_{I2} = 229.6 fF')):
    c = d.cap((x0 + x1) / 2, y + 0.95, nm, horizontal=True)
    d.dot(x0, y); d.dot(x1, y)
    d.wire([(x0, y), (x0, y + 0.95), c.a]); d.wire([c.b, (x1, y + 0.95), (x1, y)])
d.text(6.0, y + 0.3, 'V_{1}')
# damping branch (from V1) and loop branch (from Vout)
b3 = d.box(4.9, 2.25, 'SC branch\nC_{3} = 12.49 fF', w=1.9, h=0.8)
b2 = d.box(6.9, 1.0, 'SC branch\nC_{2} = 10 fF', w=1.6, h=0.8)
d.dot(6.0, y); d.wire([(6.0, y), (6.0, 2.25), b3.right], arrow=True)
d.wire([b3.left, (3.6, 2.25), (3.6, y - 0.18)], arrow=True)
d.dot(10.2, y); d.wire([(10.2, y), (10.2, 1.0), b2.right], arrow=True)
d.wire([b2.left, (3.4, 1.0), (3.4, y - 0.18)], arrow=True)
d.text(1.9, y - 0.65, 'sample φ1, transfer φ2', size=11)
d.text(7.1, y - 0.65, 'sample φ2, transfer φ1', size=11)
d.text(4.9, 1.6, 'sample φ1, transfer φ2', size=11)
d.text(6.9, 0.35, 'sample φ1, transfer φ2', size=11)
d.text(1.6, 1.6, 'OTA1 integrates in φ2\nOTA2 integrates in φ1\nvirtual grounds at AVSS', size=11)
d.save('../figures/fig_block_diagram')

# ---- switched-capacitor branch detail ----
e = Diagram(width=7.0, height=2.9)
y = 2.0
sa = e.switch(1.6, y, 'φ_{A}d'); c = e.cap(3.3, y, 'C', horizontal=True); sb = e.switch(5.0, y, 'φ_{B}')
e.wire([(0.5, y), sa.a]); e.text(0.45, y + 0.3, 'S'); e.port(0.5, y)
e.wire([sa.b, c.a]); e.wire([c.b, sb.a]); e.wire([sb.b, (6.2, y)], arrow=True); e.text(6.3, y + 0.3, 'X (virtual\nground)', size=11)
e.dot(2.4, y); e.dot(4.2, y)
e.text(2.4, y + 0.28, 'L', size=11); e.text(4.2, y + 0.28, 'R', size=11)
# shunt switches drawn as vertical leads with a horizontal switch symbol below
for x, lab, ref in ((2.4, 'φ_{B}d', 'V_{CM}'), (4.2, 'φ_{A}', 'AVSS')):
    sw = e.switch(x + 0.45, y - 0.8, lab, label_side='above')
    e.wire([(x, y), (x, y - 0.8), sw.a]); e.wire([sw.b, (x + 0.95, y - 0.8), (x + 0.95, y - 1.25)]); e.ground(x + 0.95, y - 1.25, label=ref)
e.text(3.5, 0.25, 'L switches: transmission gates (delayed clocks).  R switches: NMOS (early clocks).', size=10)
e.save('../figures/fig_sc_branch')
