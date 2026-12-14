"""Generate the 8-bit asynchronous SAR ADC netlist (SPICE syntax, 12 nm FinFET).

Architecture: top-plate sampling through bootstrapped NMOS switches, binary CDAC with split
capacitors (constant common mode) for the weights 64..2 and single-sided switching for weight 1,
strongARM comparator, self-timed loop, conversion starts at the rising edge of CLK and the
input is tracked from the end of conversion to the next rising edge. D[7:0] are registered at
the rising edge of CLK.
"""
import sys
CU = float(sys.argv[1]) if len(sys.argv) > 1 else 0.5e-15   # unit capacitor
N = "nmos_lvt"; P = "pmos_lvt"
o = []
def w(s=""): o.append(s)
def mos(name, d, g, s, b, typ, nfin, l="16n", m=1):
    w(f"m{name} {d} {g} {s} {b} {typ} l={l} nfin={nfin}" + (f" m={m}" if m > 1 else ""))

w("* 535101 final project: 8-bit 102.4-MS/s asynchronous SAR ADC, 12 nm FinFET, 0.8 V")
w(f"* unit capacitor {CU*1e15:g} fF, 128 units per side. No independent sources inside.")
w()
for nm, k in (("inv", 2), ("inv2", 4), ("inv4", 8)):
    w(f".subckt {nm} a y vdd vss")
    mos("p", "y", "a", "vdd", "vdd", P, k); mos("n", "y", "a", "vss", "vss", N, k); w(".ends"); w()
# slow inverter for delay lines
w(".subckt invd a y vdd vss")
mos("p", "y", "a", "vdd", "vdd", "pmos_svt", 2, "120n"); mos("n", "y", "a", "vss", "vss", "nmos_svt", 2, "120n"); w(".ends"); w()
w(".subckt nand2 a b y vdd vss")
mos("p1", "y", "a", "vdd", "vdd", P, 2); mos("p2", "y", "b", "vdd", "vdd", P, 2)
mos("n1", "y", "a", "m", "vss", N, 2); mos("n2", "m", "b", "vss", "vss", N, 2); w(".ends"); w()
w(".subckt nor2 a b y vdd vss")
mos("p1", "m", "a", "vdd", "vdd", P, 4); mos("p2", "y", "b", "m", "vdd", P, 4)
mos("n1", "y", "a", "vss", "vss", N, 2); mos("n2", "y", "b", "vss", "vss", N, 2); w(".ends"); w()
w(".subckt tg a b en enb vdd vss")
mos("n", "a", "en", "b", "vss", N, 2); mos("p", "a", "enb", "b", "vdd", P, 2); w(".ends"); w()
w("* positive-edge D flip-flop with active-low asynchronous reset")
w(".subckt dffr d ck rb q vdd vss")
w("xi1 ck ckb vdd vss inv"); w("xi2 ckb cki vdd vss inv")
w("xt1 d m1 ckb cki vdd vss tg"); w("xn1 m1 rb m2 vdd vss nand2"); w("xi3 m2 m3 vdd vss inv"); w("xt2 m3 m1 cki ckb vdd vss tg")
w("xt3 m2 s1 cki ckb vdd vss tg"); w("xi4 s1 q vdd vss inv2"); w("xn2 q rb s2 vdd vss nand2"); w("xt4 s2 s1 ckb cki vdd vss tg")
w(".ends"); w()
w("* reference switch: y = refp when a = 0, y = refn when a = 1")
for nm, k in (("rsw1", 2), ("rsw2", 4), ("rsw4", 8), ("rsw8", 16)):
    w(f".subckt {nm} a y refp refn vdd vss")
    if k <= 8:
        mos("p", "y", "a", "refp", "vdd", P, k); mos("n", "y", "a", "refn", "vss", N, k)
    else:
        mos("p", "y", "a", "refp", "vdd", P, 8, m=k//8); mos("n", "y", "a", "refn", "vss", N, 8, m=k//8)
    w(".ends"); w()
w("* strongARM comparator. outp = 1 when ip > in; both outputs are 0 while ck = 0")
w(".subckt comp ip in ck outp outn vdd vss")
mos("t", "tail", "ck", "vss", "vss", N, 8)
mos("1", "d1", "ip", "tail", "vss", "nmos_ulvt", 6); mos("2", "d2", "in", "tail", "vss", "nmos_ulvt", 6)
mos("3", "xn", "xp", "d1", "vss", N, 4); mos("4", "xp", "xn", "d2", "vss", N, 4)
mos("5", "xn", "xp", "vdd", "vdd", P, 4); mos("6", "xp", "xn", "vdd", "vdd", P, 4)
mos("r1", "xn", "ck", "vdd", "vdd", P, 2); mos("r2", "xp", "ck", "vdd", "vdd", P, 2)
mos("r3", "d1", "ck", "vdd", "vdd", P, 2); mos("r4", "d2", "ck", "vdd", "vdd", P, 2)
w("xo1 xn outp vdd vss inv2"); w("xo2 xp outn vdd vss inv2"); w(".ends"); w()
w("* bootstrapped sampling switch: on while phi = 1")
w(".subckt bsw vi vo phi phib vdd vss")
mos("1", "cb", "phib", "vss", "vss", N, 4)
mos("2", "ct", "g", "vdd", "ct", P, 4)
mos("3", "g", "e", "ct", "ct", P, 4)
mos("4", "e", "phi", "cb", "vss", N, 2)
mos("5", "e", "g", "cb", "vss", N, 2)
mos("6", "e", "phi", "vdd", "vdd", P, 2)
mos("7", "g", "vdd", "x", "vss", N, 4)
mos("8", "x", "phib", "vss", "vss", N, 4)
mos("9", "cb", "g", "vi", "vss", N, 4)
mos("sw", "vi", "g", "vo", "vss", "nmos_svt", 4, m=2)
w("cb ct cb 20f"); w(".ends"); w()

w(".subckt ADC AVDD AVSS VREFP VREFN VCM VIP VIN D[7] D[6] D[5] D[4] D[3] D[2] D[1] D[0] CLK")
V = "AVDD AVSS"
# ---- clocking and control ----
w("* start pulse at the rising edge of CLK")
w(f"xc1 CLK c1 {V} inv"); w(f"xc2 c1 c2 {V} inv2")           # c2 = CLK delayed
prev = "c2"
for i in range(5):
    w(f"xcd{i} {prev} cd{i} {V} invd"); prev = f"cd{i}"       # cd4 = inverted, delayed
w(f"xc3 c2 cd4 rstb0 {V} nand2"); w(f"xc4 rstb0 rst {V} inv2"); w(f"xc5 rst rbx {V} inv2"); w(f"xc6 rbx rbd {V} inv"); w(f"xc7 rbd rb {V} inv4")
w("* conv = 1 from the rising edge of CLK to the end of conversion (SR latch)")
w(f"xs1 q0 convb conv {V} nor2"); w(f"xs2 rst conv convb {V} nor2")
w(f"xs3 conv trk0 {V} inv2"); w(f"xs4 trk0 trkb {V} inv4"); w(f"xs5 trkb trk {V} inv4")
prev = "conv"
for i in range(4):
    w(f"xvd{i} {prev} cvd{i} {V} invd"); prev = f"cvd{i}"
w(f"xs6 conv cvd3 cvn {V} nand2"); w(f"xs7 cvn convd0 {V} inv2"); w(f"xs8 convd0 cvx {V} inv2"); w(f"xs9 cvx convd {V} inv4")
# ---- sampling ----
w(f"xbp VIP vp trk trkb {V} bsw"); w(f"xbn VIN vn trk trkb {V} bsw")
# ---- comparator and self-timed loop ----
w(f"xcmp vp vn cmpck outp outn {V} comp")
w(f"xv1 outp outn validb {V} nor2"); w(f"xv2 validb valid {V} inv2")
prev = "valid"
for i in range(4):
    w(f"xld{i} {prev} vd{i} {V} invd"); prev = f"vd{i}"       # vd3 = valid delayed
w(f"xl1 vd3 q0 stop {V} nor2")                                   # stop = ~(vd | q0)
w(f"xl2 stop convd0 ckb0 {V} nand2"); w(f"xl3 ckb0 cmpck {V} inv2")
# ---- sequencer and decision registers ----
for i in range(7, -1, -1):
    dsrc = "AVDD" if i == 7 else f"qd{i+1}"
    w(f"xq{i} {dsrc} valid rb q{i} {V} dffr")
    if i > 0:
        w(f"xqa{i} q{i} qx{i} {V} inv"); w(f"xqb{i} qx{i} qd{i} {V} inv")
    w(f"xdp{i} outp q{i} rb dp{i} {V} dffr")
    if i > 0:
        w(f"xdn{i} outn q{i} rb dn{i} {V} dffr")
    w(f"xo{i} dp{i} CLK AVDD D[{i}] {V} dffr")
# ---- capacitor DAC ----
w("* CDAC: weights 64,32,16,8,4,2 split into two halves, weight 1 single, 1 dummy unit")
def cap(name, a, b, units): w(f"c{name} {a} {b} {units*CU*1e15:g}f")
for i in range(7, 0, -1):
    wt = 2**(i-1)
    w(f"xg{i}a dp{i} convd spb{i} {V} nand2"); w(f"xg{i}b dn{i} convd snb{i} {V} nand2")
    if wt >= 2:
        h = wt/2
        rs = "rsw8" if h >= 32 else "rsw4" if h >= 16 else "rsw2" if h >= 8 else "rsw1"
        w(f"xg{i}c spb{i} sp{i} {V} inv" + ("2" if h >= 16 else "")); w(f"xg{i}d snb{i} sn{i} {V} inv" + ("2" if h >= 16 else ""))
        # P side: A half (init refp) goes down when sp; B half (init refn) goes up when sn
        w(f"xr{i}pa sp{i} bpa{i} VREFP VREFN {V} {rs}"); cap(f"{i}pa", "vp", f"bpa{i}", h)
        w(f"xr{i}pb snb{i} bpb{i} VREFP VREFN {V} {rs}"); cap(f"{i}pb", "vp", f"bpb{i}", h)
        w(f"xr{i}na sn{i} bna{i} VREFP VREFN {V} {rs}"); cap(f"{i}na", "vn", f"bna{i}", h)
        w(f"xr{i}nb spb{i} bnb{i} VREFP VREFN {V} {rs}"); cap(f"{i}nb", "vn", f"bnb{i}", h)
    else:
        w(f"xg{i}c spb{i} sp{i} {V} inv"); w(f"xg{i}d snb{i} sn{i} {V} inv")
        w(f"xr{i}p sp{i} bp{i} VREFP VREFN {V} rsw1"); cap(f"{i}p", "vp", f"bp{i}", 1)
        w(f"xr{i}n sn{i} bn{i} VREFP VREFN {V} rsw1"); cap(f"{i}n", "vn", f"bn{i}", 1)
cap("dp", "vp", "VREFN", 1); cap("dn", "vn", "VREFN", 1)
w(".ends")
open("../netlist/adc.spi", "w", newline="\n").write("\n".join(o) + "\n")
print(len([x for x in o if x.startswith("m")]), "MOS lines in cells;", len(o), "lines")
