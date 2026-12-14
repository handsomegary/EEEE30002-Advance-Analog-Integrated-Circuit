"""Fig. 1: block diagram of the asynchronous SAR ADC."""
import sys, os
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "..", "common", "report"))
from bd_lib import Diagram
d = Diagram(width=11.5, height=5.6)
y = 3.9
sw = d.box(1.9, y, 'Bootstrapped\nswitches', w=1.6, h=0.9)
dac = d.box(4.3, y, 'Split-capacitor\nCDAC\n2 × 128 C_{U}', w=1.9, h=1.3)
cmp_ = d.amp(6.7, y, 'CMP', w=1.1, h=1.0)
seq = d.box(9.0, y, 'Sequencer Q7–Q0\ndecision registers\nDP7–DP0, DN7–DN1', w=2.5, h=1.3, size=12)
reg = d.box(9.0, 1.5, 'Output register', w=2.5, h=0.7)
ctl = d.box(4.3, 1.5, 'Start pulse, CONV latch,\nself-timed comparator clock', w=3.4, h=0.9, size=12)
d.wire([(0.3, y), sw.left], arrow=True); d.text(0.6, y + 0.4, 'VIP/VIN')
d.wire([sw.right, dac.left], arrow=True)
d.wire([dac.right, cmp_.inp], arrow=True); d.text(5.7, y + 0.28, 'v_{p}, v_{n}', size=12)
d.wire([cmp_.out, seq.left], arrow=True); d.text(7.45, y + 0.5, 'OUTP/N', size=11)
# DAC control feedback
d.wire([seq.top, (9.0, 5.2), (4.3, 5.2), dac.top], arrow=True); d.text(6.6, 5.4, 'DP, DN gated by CONV (14 control lines)', size=12)
# references
d.wire([(4.3, 2.75), dac.bot], arrow=True); d.text(4.3, 2.55, 'VREFP, VREFN', size=12)
# output
d.wire([seq.bot, reg.top], arrow=True); d.text(9.55, 2.55, 'DP7–DP0', size=12)
d.wire([reg.right, (11.3, 1.5)], arrow=True); d.text(10.85, 1.85, 'D[7:0]')
# clock and control (dashed)
d.wire([(0.3, 1.5), ctl.left], arrow=True, dashed=True); d.text(0.6, 1.85, 'CLK')
d.dot(1.2, 1.5); d.wire([(1.2, 1.5), (1.2, 0.5), (9.0, 0.5), reg.bot], arrow=True, dashed=True)
d.wire([(2.9, 1.95), (2.9, 2.6), (1.9, 2.6), sw.bot], arrow=True, dashed=True); d.text(2.0, 2.8, 'TRK', size=12, ha='left')
d.wire([(5.7, 1.95), (5.7, 2.9), (6.7, 2.9), (6.7, y - 0.27)], arrow=True, dashed=True); d.text(6.95, 2.7, 'CMPCK', size=12, ha='left')
d.wire([(8.2, y - 0.65), (8.2, 2.2), (6.0, 2.2), (6.0, 1.95)], arrow=True, dashed=True); d.text(7.3, 2.0, 'VALID, Q0', size=12)
d.legend(0.4, 0.2, [('Signal path (one line per differential pair or bus)', False), ('Clock and control', True)])
d.save('../figures/fig_block_diagram')
