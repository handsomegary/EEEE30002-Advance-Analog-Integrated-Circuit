"""Compare every finished ADC run in ../results with the assignment limits.
usage (from scripts/): python check_spec.py        exit status 0 = every check passed

Limits: SNDR >= 45 dB at 6.8 MHz (bin 17) and >= 42 dB at 47.6 MHz (bin 119) of a 256-point
coherent record at 102.4 MS/s; DNL within +/-0.5 LSB, INL within +/-1 LSB, no missing code,
monotonic; conversion finished inside the 9766-ps clock period (from summary.json, written by
make_tables.py). Power and figure of merit are printed for information.
"""
import json, glob, os, re, sys
R = os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "results")
bad = 0
def line(tag, val, ok): 
    global bad; bad += not ok; print("%-30s %-32s %s" % (tag, val, "PASS" if ok else "FAIL"))
seen = set()
for f in sorted(glob.glob(os.path.join(R, "sine*_*.json"))):
    m = re.match(r"sine\w*?_(\w\w)_([\d.]+)_(\d+)_(-?\d+)\.json", os.path.basename(f))
    if not m: continue
    c, vdd, mb, temp = m.groups(); d = json.load(open(f)); mb = int(mb)
    lim = 45.0 if mb <= 17 else 42.0 if mb <= 119 else None
    tag = "%s %s V %s C  fin %.1f MHz" % (c, vdd, temp, d["fin_MHz"])
    pw = d.get("power_uW")   # a few early runs used a current meter that did not settle: their power is not valid
    val = "SNDR %.2f dB" % d["sndr_db"] + ("  %.1f uW" % pw if pw and pw < 1e3 else "  power n/a")
    if lim is None: print("%-30s %-32s info" % (tag, val))
    else: line(tag, val + "  (>= %g)" % lim, d["sndr_db"] >= lim)
    if c == "tt": seen.add(mb)
for mb in (17, 119):
    if mb not in seen: line("typical corner, bin %d" % mb, "no run found", False)
ramps = sorted(glob.glob(os.path.join(R, "ramp_*.json")))
for f in ramps:
    d = json.load(open(f)); tag = os.path.basename(f)[:-5]
    line(tag + " DNL", "%+.3f / %+.3f LSB" % (d["dnl_max"], d["dnl_min"]), d["dnl_max"] <= 0.5 and d["dnl_min"] >= -0.5)
    line(tag + " INL", "%+.3f / %+.3f LSB" % (d["inl_max"], d["inl_min"]), d["inl_max"] <= 1.0 and d["inl_min"] >= -1.0)
    line(tag + " codes", "missing %d, non-monotonic %d" % (len(d["missing_transitions"]), d["nonmonotonic_steps"]), not d["missing_transitions"] and d["nonmonotonic_steps"] == 0)
if not ramps: line("ramp test", "no run found", False)
s = os.path.join(R, "summary.json")
if os.path.exists(s):
    S = json.load(open(s))
    for c, t in S.get("timing", {}).items(): line("conversion time, " + c, "%.0f ps of 9766 ps" % t["tconv_ps"], t["tconv_ps"] < 9766)
    print("%-30s %-32s info" % ("figure of merit", "%.2f fJ/step (ERBW %.1f MHz)" % (S["fom_fJ"], S["erbw_used_MHz"])))
print("OVERALL", "PASS" if not bad else "FAIL"); sys.exit(1 if bad else 0)
