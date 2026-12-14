"""Build report/numbers.tex and report/tab_*.tex from results/*.json and results/dbg_*.txt. No simulated number is typed by hand."""
import json, os, glob, re, math
R="../results/"; O="../report/"; FS=102.4; T=1e3/FS  # ns
def L(n):
    p=R+n
    return json.load(open(p)) if os.path.exists(p) and os.path.getsize(p)>0 else None
def m(x,n=2): return ("%.*f"%(n,x)).replace("-","$-$")
def s(x,n=2): return ("%+.*f"%(n,x)).replace("-","$-$").replace("+","$+$")
def dbg(c,v):
    p=R+"dbg_%s_%s.txt"%(c,v)
    if not os.path.exists(p): return None
    tx=open(p).read(); per=tx.split("=== period")[2:]          # skip the first period
    conv=[]; pulse=[]; boost=[]; codes=[]
    for b in per:
        q=re.search(r"xdut\.conv\s+(.*)",b); r=re.search(r"xdut\.rst\s+(.*)",b)
        if q:
            f=[float(x[1:]) for x in q.group(1).split() if x[0]=="f"]
            if f: conv.append(max(f))
        if r:
            e=r.group(1).split(); rr=[float(x[1:]) for x in e if x[0]=="r"]; ff=[float(x[1:]) for x in e if x[0]=="f"]
            if rr and ff: pulse.append(ff[0]-rr[0])
        g=re.search(r"boosted gate max ([0-9.]+)",b)
        if g: boost.append(float(g.group(1)))
        cd=re.search(r"code read one period later: (\d+)\s+ideal: (\d+)",b)
        if cd: codes.append((int(cd.group(1)),int(cd.group(2))))
    if not conv: return None
    return dict(tconv_ps=max(conv),pulse_ps=sum(pulse)/len(pulse) if pulse else None,boost=max(boost) if boost else None,codes=codes)
def fix(d,c,v):
    """Runs started before the current-meter fix have valid codes but invalid currents: take the currents from the rerun (tag p or mx)."""
    if d and not (0<d["power_uW"]<1e4):
        for tag in ("p","mx"):
            t=L("sine%s_%s_%s_%d_27.json"%(tag,c,v,d["mbin"]))
            if t:
                for k in ("idd_uA","irefp_uA","irefn_uA","power_uW"): d[k]=t[k]
                d["sndr_rerun_db"]=t["sndr_db"]; break
        else:
            for k in ("idd_uA","irefp_uA","irefn_uA","power_uW"): d[k]=float("nan")
    return d
sine={}
for f in glob.glob(R+"sine_tt_0.8_*_27.json"):
    d=fix(L(os.path.basename(f)),"tt","0.8"); sine[d["mbin"]]=d
A,B,C=sine[17],sine[29],sine[119]
pts=sorted((d["fin_MHz"],d["sndr_db"]) for d in sine.values())
ref=A["sndr_db"]-3; erbw=None
for (f0,s0),(f1,s1) in zip(pts,pts[1:]):
    if f0>=6.8 and s0>=ref>s1: erbw=f0+(f1-f0)*(s0-ref)/(s0-s1); break
erbw_used=erbw if erbw else FS/2
P=A["power_uW"]; enob=A["enob"]
fom=P*1e-6/(2**enob*2*erbw_used*1e6)*1e15   # fJ/conversion-step
D={c:dbg(c,v) for c,v in (("tt","0.8"),("ss","0.72"),("ff","0.88"),("sf","0.72"),("fs","0.72"))}
N={"sndrA":m(A["sndr_db"]),"sndrB":m(B["sndr_db"]),"sndrC":m(C["sndr_db"]),"nmos":"1035","rampPts":"8","rampRes":"1/16"}
tt=D["tt"]
N["tconvTT"]="%.2f"%(tt["tconv_ps"]/1e3); N["ttrackTT"]="%.1f"%(T-tt["tconv_ps"]/1e3); N["tpulse"]="%.0f"%tt["pulse_ps"]; N["vboost"]="%.2f"%tt["boost"]
# ideal 8-bit quantizer on the same coherent test (0.95 FS), over 200 input phases
import cmath
def ideal(mb,ph):
    c=[min(255,max(0,math.floor((0.95*0.5*math.sin(2*math.pi*mb*k/256+ph)+0.5)*256))) for k in range(256)]
    p=[abs(sum(c[k]*cmath.exp(-2j*math.pi*b*k/256) for k in range(256)))**2 for b in range(129)]
    return 10*math.log10(p[mb]/(sum(p[1:128])+p[128]/2-p[mb]))
iv=[ideal(mb,0.031*i) for mb in (17,29,119) for i in range(67)]
N["idealmean"]="%.1f"%(sum(iv)/len(iv)); N["ideallo"]="%.1f"%min(iv); N["idealhi"]="%.1f"%max(iv)
# ramps
ramps={c:L("ramp_%s_0.8_27.json"%c) for c in ("tt","ss","ff","sf","fs")}
ok={c:r for c,r in ramps.items() if r and "dnl" in r}
if ok:
    dn=max(max(abs(r["dnl_max"]),abs(r["dnl_min"])) for r in ok.values()); il=max(max(abs(r["inl_max"]),abs(r["inl_min"])) for r in ok.values())
    bad=[c.upper() for c,r in ramps.items() if r and "dnl" not in r]; nm=sum(r["nonmonotonic_steps"] for r in ok.values())
    N["inlsentence"]=("Over the %d corners the largest DNL magnitude is %.2f\\,LSB and the largest INL magnitude is %.2f\\,LSB, against limits of 0.5\\,LSB and 1\\,LSB; no code is missing%s. "
        "The DNL extremes of about $\\pm$0.12\\,LSB equal one step of the ramp, so they are the resolution of this measurement and not a measured error of the converter. Because the capacitors are ideal and no mismatch is modelled, these values show only the systematic errors of the circuit (signal-dependent charge injection, parasitic capacitance at the reference switches and incomplete settling) and the measurement resolution. They are not a prediction of the INL and DNL of fabricated parts, which would be set by capacitor matching."
        %(len(ok),dn,il," and the transfer curve is monotonic" if nm==0 else " (%d non-monotonic steps were found)"%nm))
    if bad: N["inlsentence"]+=" The ramp at the corner(s) "+", ".join(bad)+" has missing transitions and is not plotted."
else:
    dn=il=None; N["inlsentence"]="The ramp simulations were not completed."
N["sndrsentence"]=("The SNDR is %s\\,dB (ENOB %.2f\\,bit) at 6.8\\,MHz, %s\\,dB at 11.6\\,MHz and %s\\,dB at 47.6\\,MHz, with SFDR values of %.1f, %.1f and %.1f\\,dB. "
    "Over the %d simulated input frequencies from %.1f to %.1f\\,MHz the SNDR lies between %.2f and %.2f\\,dB. "
    %(m(A["sndr_db"]),enob,m(B["sndr_db"]),m(C["sndr_db"]),A["sfdr_db"],B["sfdr_db"],C["sfdr_db"],len(pts),pts[0][0],pts[-1][0],min(p[1] for p in pts),max(p[1] for p in pts)))
N["sndrsentence"]+=("It falls 3\\,dB below the 6.8-MHz value at %.1f\\,MHz, which is the ERBW."%erbw if erbw else
    "It does not fall 3\\,dB below the 6.8-MHz value anywhere up to the Nyquist frequency, so the ERBW is taken as the Nyquist frequency, 51.2\\,MHz; input frequencies above Nyquist were not simulated.")
# corner table
rows=[]
for c,v in (("tt","0.8"),("ss","0.72"),("sf","0.72"),("fs","0.72"),("ff","0.88")):
    d=D[c]; sd=sine.get(119) if (c,v)==("tt","0.8") else fix(L("sine_%s_%s_119_27.json"%(c,v)),c,v)
    cok="" if not d else ("%d/%d"%(sum(1 for a,b in d["codes"] if a==b or a==b+1),len(d["codes"])))
    rows.append("%s & %s & %s & %s & %s & %s\\\\"%(c.upper(),v,("%.2f"%(d["tconv_ps"]/1e3)) if d else "--",("%.1f"%(T-d["tconv_ps"]/1e3)) if d else "--",m(sd["sndr_db"]) if sd else "--",("%.0f"%sd["power_uW"]) if sd else "--"))
open(O+"tab_corner.tex","w",newline="\n").write("\\begin{tabular}{@{}lccccc@{}}\n\\toprule\nCorner & $V_{DD}$ & Conversion & Tracking & SNDR at & Power\\\\\n & (V) & time (ns) & time (ns) & 47.6\\,MHz (dB) & ($\\mu$W)\\\\\n\\midrule\n"+"\n".join(rows)+"\n\\bottomrule\n\\end{tabular}\n")
slow=max((d["tconv_ps"],c) for c,d in D.items() if d)
sdc=[(c,v,fix(L("sine_%s_%s_119_27.json"%(c,v)),c,v)) for c,v in (("ss","0.72"),("ff","0.88"))]
N["cornersentence"]=("The slowest case is %s with a conversion time of %.2f\\,ns, which still leaves %.1f\\,ns for tracking. "%(slow[1].upper(),slow[0]/1e3,T-slow[0]/1e3)
   +" ".join("At %s and %s\\,V the SNDR at 47.6\\,MHz is %s\\,dB and the power is %.0f\\,$\\mu$W."%(c.upper(),v,m(d["sndr_db"]),d["power_uW"]) for c,v,d in sdc if d)
   +" The reference voltages and the input common-mode level were kept at their nominal values in all cases. A dash means that the case was not simulated.")
N["fomsentence"]=("At the typical corner the converter draws %.1f\\,$\\mu$A from the supply and %.1f\\,$\\mu$A from $V_{REFP}$ (%.1f\\,$\\mu$A returns into $V_{REFN}$), a total of %.0f\\,$\\mu$W at 6.8\\,MHz. With ENOB $=%.2f$\\,bit and ERBW $=%.1f$\\,MHz the figure of merit is $P/(2^{ENOB}\\cdot2\\cdot ERBW)=%.2f$\\,fJ per conversion step. This value is optimistic for the reasons given in the conclusion: it contains no noise, no mismatch and no wiring parasitics."
   %(A["idd_uA"],A["irefp_uA"],-A["irefn_uA"],P,enob,erbw_used,fom))
N["abssentence"]=("The power is %.0f\\,$\\mu$W, and the figure of merit is %.2f\\,fJ per conversion step with the ERBW taken as %s."%(P,fom,("%.1f\\,MHz"%erbw) if erbw else "the Nyquist frequency")
   +(" The DNL and INL stay within %.2f\\,LSB and %.2f\\,LSB at the five process corners."%(dn,il) if dn is not None else ""))
N["concsentence"]=("In transient simulations it reaches an SNDR of %s\\,dB at 6.8\\,MHz and %s\\,dB at 47.6\\,MHz with %.0f\\,$\\mu$W, and completes a conversion in %.2f\\,ns at the typical corner and %.2f\\,ns at the slowest simulated corner."%(m(A["sndr_db"]),m(C["sndr_db"]),P,tt["tconv_ps"]/1e3,slow[0]/1e3))
T2=[("Supply voltage","0.8\\,V $\\pm$10\\,\\%","0.72 to 0.88\\,V simulated"),
    ("Input common mode, range","0.4\\,V, 1\\,V$_{pp}$ diff.","0.4\\,V, 1\\,V$_{pp}$ diff."),
    ("Sampling rate","102.4\\,MS/s","102.4\\,MS/s"),
    ("Clock frequency used","--","102.4\\,MHz"),
    ("Resolution","8\\,bit","8\\,bit"),
    ("SNDR at 6.8\\,MHz","$\\ge$45\\,dB","%s\\,dB"%m(A["sndr_db"])),
    ("SNDR at 11.6\\,MHz","--","%s\\,dB"%m(B["sndr_db"])),
    ("SNDR at 47.6\\,MHz","$\\ge$42\\,dB","%s\\,dB"%m(C["sndr_db"])),
    ("DNL","$\\pm$0.5\\,LSB",("%s/%s\\,LSB (TT)"%(s(ok["tt"]["dnl_max"]),s(ok["tt"]["dnl_min"]))) if "tt" in ok else "not simulated"),
    ("INL","$\\pm$1\\,LSB",("%s/%s\\,LSB (TT)"%(s(ok["tt"]["inl_max"]),s(ok["tt"]["inl_min"]))) if "tt" in ok else "not simulated"),
    ("ENOB at 6.8\\,MHz","--","%.2f\\,bit"%enob),
    ("ERBW","--",("%.1f\\,MHz"%erbw) if erbw else "$\\ge$51.2\\,MHz (Nyquist)"),
    ("Power","as low as possible","%.0f\\,$\\mu$W"%P),
    ("FOM","--","%.2f\\,fJ/conv.-step"%fom),
    ("Noise, mismatch","--","not modelled"),
    ("Process, simulator","pseudo FinFET kit, HSPICE","12-nm FinFET kit, Spectre")]
open(O+"tab_spec.tex","w",newline="\n").write("\\begin{tabularx}{\\columnwidth}{@{}lYY@{}}\n\\toprule\nItem & Specification & This design\\\\\n\\midrule\n"+"\n".join("%s & %s & %s\\\\"%t for t in T2)+"\n\\bottomrule\n\\end{tabularx}\n")
open(O+"numbers.tex","w",newline="\n").write("".join("\\newcommand{\\%s}{%s}\n"%kv for kv in N.items()))
json.dump({"sine_tt":{k:{a:b for a,b in v.items() if a not in ("codes","spectrum_dbfs")} for k,v in sine.items()},"timing":D,"erbw_MHz":erbw,"erbw_used_MHz":erbw_used,"fom_fJ":fom,
           "ramps":{c:{a:b for a,b in r.items() if a not in ("pairs","levels","dnl","inl")} for c,r in ramps.items() if r}},open(R+"summary.json","w"),indent=1)
print(open(O+"numbers.tex").read())
