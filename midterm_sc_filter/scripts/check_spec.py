"""Compare every finished filter run in ../results with the assignment limits.
usage (from scripts/): python check_spec.py        exit status 0 = every check passed

Limits: gain at or below 100 kHz within 0 dB +/- 1 dB; gain at 2580 kHz at most -46 dB;
at 20 kHz the differential output must reach +/-0.5 V with a fit residue below 1 % of the amplitude.
Supply current is printed for information (the assignment only asks for it to be small).
"""
import json, glob, os, re, sys
R = os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "results")
KHZ = lambda s: float(s[:-1]) * (1e3 if s.endswith("M") else 1.0)
rows, bad = [], 0
for f in sorted(glob.glob(os.path.join(R, "tr_*.json"))):
    m = re.match(r"tr_(\w\w)_([\d.]+)_(\w+)_(-?\d+)\.json", os.path.basename(f))
    if not m: continue
    c, vdd, fin, temp = m.groups(); d = json.load(open(f)); g = d["V2"]["gain_db"]; fk = KHZ(fin)
    checks = []
    if fk <= 100: checks.append(("passband |gain| <= 1 dB", abs(g) <= 1.0))
    if fk >= 2580: checks.append(("stopband gain <= -46 dB", g <= -46.0))
    if fk <= 20:
        checks.append(("swing >= +/-0.5 V", d["vo_max"] >= 0.5 and d["vo_min"] <= -0.5))
        checks.append(("residue < 1 %", d["V2"]["resid_rms"] < 0.01 * d["V2"]["amp"]))
    ok = all(p for _, p in checks); bad += not ok
    rows.append((c, vdd, temp, fin, g, d["V2"]["err_db"], d["idd_uA"], "PASS" if ok else "FAIL: " + ", ".join(n for n, p in checks if not p)))
print("%-3s %-5s %-4s %-6s %9s %9s %8s  %s" % ("cor", "vdd", "T", "fin", "gain dB", "vs ideal", "Idd uA", "result"))
for r in rows: print("%-3s %-5s %-4s %-6s %9.3f %9.3f %8.2f  %s" % r)
need = {"20k", "100k", "2580k"} - {r[3] for r in rows if r[0] == "tt"}
if need: bad += 1; print("FAIL: no typical-corner run at", sorted(need))
print("OVERALL", "PASS" if not bad else "FAIL", "(%d runs)" % len(rows)); sys.exit(1 if bad else 0)
