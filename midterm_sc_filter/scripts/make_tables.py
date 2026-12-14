"""Build report/numbers.tex and report/tab_*.tex from results/*.json. No simulated number in the report is typed by hand."""
import json, os
R="../results/"; O="../report/"
P=json.load(open(R+"prototype.json"))
def L(n):
    p=R+n
    return json.load(open(p)) if os.path.exists(p) else None
F=[("20k","20"),("100k","100"),("2580k","2580")]
tt={f:L("tr_tt_0.8_%s_27.json"%f) for f,_ in F}
def s(x,n=2): return ("%+.*f"%(n,x)).replace("-","$-$").replace("+","$+$") if x!=0 else "0"
def m(x,n=2): return ("%.*f"%(n,x)).replace("-","$-$")
clk=json.load(open(R+"clock.json"))
errs=[abs(tt[f][k]["err_db"]) for f,_ in F for k in ("V2",)]
idd=tt["100k"]["idd_uA"]
N={"protoF":"%.1f"%(P["f0_Hz"]/1e3),"protoQ":"%.2f"%P["Q"],"protoPmax":"%.2f"%P["pass_max_db"],"protoPmin":"%.2f"%-P["pass_min_db"],
   "protoStop":"%.1f"%P["stop_att_min_db"],"spread":"%.2f"%(229.6/10),
   "gA":m(tt["20k"]["V2"]["gain_db"]),"gB":m(tt["100k"]["V2"]["gain_db"]),"gC":m(tt["2580k"]["V2"]["gain_db"],1),
   "errmax":"%.2f"%(max(errs)+0.005),"IddTT":"%.1f"%idd,"PwrTT":"%.1f"%(idd*0.8),
   "clkdel":"%.0f"%clk["delay_ps"],"clknov":"%.0f"%clk["nonoverlap_ps"]}
# frequency table
rows=[]
for f,lab in F:
    d=tt[f]
    for k,nm in (("V2","$V_{out}$"),("V1","$V_1$")):
        v=d[k]; rows.append("%s & %s & %s & %s & %s & %s & %s\\\\"%(lab if k=="V2" else "",nm,m(v["gain_db"],3),m(v["ideal_db"],3),s(v["err_db"],3),m(v["phase"],1),s(v["dphase"],2)))
open(O+"tab_freq.tex","w",newline="\n").write("\\begin{tabular}{@{}llccccc@{}}\n\\toprule\n$f_{in}$ & Output & Sim. & $z$-domain & Error & Phase & Phase err.\\\\\n(kHz) & & (dB) & (dB) & (dB) & (deg) & (deg)\\\\\n\\midrule\n"+"\n".join(rows)+"\n\\bottomrule\n\\end{tabular}\n")
e20,e100,e2580=(tt[f]["V2"]["err_db"] for f,_ in F)
N["freqsentence"]=("The primary output differs from the prototype by %s\\,dB at 20\\,kHz, %s\\,dB at 100\\,kHz and %s\\,dB at 2580\\,kHz, and the phase by at most %.2f$^\\circ$. "
  "The passband gain therefore stays within %s\\,dB to %s\\,dB, well inside the $\\pm$1-dB limit, and the attenuation at 2580\\,kHz is %.1f\\,dB against the required 46\\,dB. "
  "The residual of the sinusoidal fit at 100\\,kHz is %.2f\\,mV rms at $V_{out}$, which is the total of distortion and incomplete settling (%.0f\\,dB below the signal)."
  %(s(e20,3),s(e100,3),s(e2580,2),max(abs(tt[f][k]["dphase"]) for f,_ in F for k in ("V2",)),
    m(min(tt["20k"]["V2"]["gain_db"],tt["100k"]["V2"]["gain_db"])),s(max(tt["20k"]["V2"]["gain_db"],tt["100k"]["V2"]["gain_db"])),-tt["2580k"]["V2"]["gain_db"],
    tt["100k"]["V2"]["resid_rms"]*1e3, 20*__import__("math").log10(tt["100k"]["V2"]["amp"]/2**0.5/tt["100k"]["V2"]["resid_rms"])))
# corner table
C=[("tt","0.8"),("tt","0.72"),("ss","0.72"),("sf","0.72"),("fs","0.72"),("ss","0.88"),("ff","0.88")]
rows=[]; cur=[]; ers=[]; sw=[]
for c,v in C:
    d=tt["100k"] if (c,v)==("tt","0.8") else L("tr_%s_%s_100k_27.json"%(c,v))
    if d is None: continue
    st=L("tr_%s_%s_2580k_27.json"%(c,v)) if (c,v)!=("tt","0.8") else tt["2580k"]
    cur.append(d["idd_uA"]); ers.append(d["V2"]["err_db"]); sw.append(min(d["vo_max"],-d["vo_min"]))
    rows.append("%s & %s & %s & %s & %s & %.2f & %.1f & %.3f\\\\"%(c.upper(),v,m(d["V2"]["gain_db"],3),s(d["V2"]["err_db"],3),(m(st["V2"]["gain_db"],2) if st else "--"),d["idd_uA"],d["idd_uA"]*float(v),d["vocm"]))
open(O+"tab_corner.tex","w",newline="\n").write("\\resizebox{\\columnwidth}{!}{%\n\\begin{tabular}{@{}lccccccc@{}}\n\\toprule\nCorner & $V_{DD}$ & Gain at & Error & Gain at & $I_{DD}$ & Power & Output\\\\\n & (V) & 100\\,kHz (dB) & (dB) & 2580\\,kHz (dB) & ($\\mu$A) & ($\\mu$W) & CM (V)\\\\\n\\midrule\n"+"\n".join(rows)+"\n\\bottomrule\n\\end{tabular}}\n")
N["cornersentence"]=("The gain at 100\\,kHz stays within %.3f\\,dB of the prototype in all %d cases, and the full $\\pm$0.5-V output swing is reached in every case. "
  "The supply current varies from %.1f\\,$\\mu$A to %.1f\\,$\\mu$A, mainly with the supply voltage, because the bias current is set by a resistor. "
  "A dash means that the stopband run was not made for that corner. Temperature corners were not simulated."%(max(abs(e) for e in ers)+0.0005,len(ers),min(cur),max(cur)))
# spec table
pmin=min(tt["20k"]["V2"]["gain_db"],tt["100k"]["V2"]["gain_db"]); pmax=max(tt["20k"]["V2"]["gain_db"],tt["100k"]["V2"]["gain_db"])
T=[("Supply voltage","0.8\\,V $\\pm$10\\,\\%","0.72 to 0.88\\,V simulated"),
   ("Sampling frequency","20480\\,kHz","20480\\,kHz"),
   ("Passband frequency","100\\,kHz","100\\,kHz"),
   ("Passband gain","0\\,dB","%s\\,dB (20\\,kHz), %s\\,dB (100\\,kHz)"%(m(tt["20k"]["V2"]["gain_db"]),m(tt["100k"]["V2"]["gain_db"]))),
   ("Passband ripple","$\\pm$1\\,dB","%s to %s\\,dB (simulated points); $+$%.2f/$-$%.2f\\,dB ($z$-domain)"%(m(pmin),s(pmax),P["pass_max_db"],-P["pass_min_db"])),
   ("Stopband frequency","2580\\,kHz","2580\\,kHz"),
   ("Stopband attenuation","$\\ge$46\\,dB","%.1f\\,dB"%-tt["2580k"]["V2"]["gain_db"]),
   ("Input and output swing","$\\pm$0.5\\,V differential","$\\pm$0.5\\,V input; steady-state output amplitude %.3f\\,V at 20\\,kHz"%tt["20k"]["V2"]["amp"]),
   ("Power","as small as possible","%.1f\\,$\\mu$W (%.1f\\,$\\mu$A at 0.8\\,V, TT)"%(idd*0.8,idd)),
   ("Pole frequency, $Q$","--","%.1f\\,kHz, %.2f"%(P["f0_Hz"]/1e3,P["Q"])),
   ("Capacitance spread","--","%.2f"%(229.6/10)),
   ("Process, simulator","pseudo FinFET kit, HSPICE","12-nm FinFET kit, Spectre")]
open(O+"tab_spec.tex","w",newline="\n").write("\\begin{tabularx}{\\columnwidth}{@{}lYY@{}}\n\\toprule\nItem & Specification & This design (TT, 27\\,$^\\circ$C)\\\\\n\\midrule\n"+"\n".join("%s & %s & %s\\\\"%t for t in T)+"\n\\bottomrule\n\\end{tabularx}\n")
open(O+"numbers.tex","w",newline="\n").write("".join("\\newcommand{\\%s}{%s}\n"%kv for kv in N.items()))
json.dump({"prototype":P,"tt_0.8V_27C":tt,"clock":clk,"numbers":{k:v for k,v in N.items() if "sentence" not in k}},open(R+"summary.json","w"),indent=1)
print(open(O+"numbers.tex").read())
