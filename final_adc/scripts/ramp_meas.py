"""INL/DNL from ramp segments. usage: ramp_meas.py <vdd> <out json> <tran file> [<tran file> ...]
code strobed at 1n+(j+0.75)T belongs to the input sampled at 1n+(j-1)T."""
import sys, json; sys.path.insert(0,"../common")
import psf_ascii
vdd=float(sys.argv[1]); T=1/102.4e6; lsb=1/256
pairs=[]
for f in sys.argv[3:]:
    d=psf_ascii.parse_file(f); n=len(d.values["time"])
    codes=[sum((1 if d.values["d%d"%i][k]>vdd/2 else 0)<<i for i in range(8)) for k in range(n)]
    vd=d.values["vd"]; t=d.values["time"]
    # vd strobed at (j+0.75)T; the ramp slope gives the value at (j-1)T
    for j in range(4,n):
        slope=(vd[j]-vd[j-1])
        pairs.append((vd[j]-1.75*slope, codes[j]))
pairs.sort()
tr={}
nonmono=0
for (v0,c0),(v1,c1) in zip(pairs,pairs[1:]):
    if c1<c0: nonmono+=1
    if c1>c0:
        for c in range(c0+1,c1+1): tr.setdefault(c,(v0+v1)/2)
lev=[tr.get(c) for c in range(1,256)]
miss=[c for c in range(1,256) if tr.get(c) is None]
out=dict(missing_transitions=miss,nonmonotonic_steps=nonmono,step_lsb=(pairs[-1][0]-pairs[0][0])/len(pairs)/lsb)
if not miss:
    lsb_fit=(lev[-1]-lev[0])/254
    dnl=[(lev[i+1]-lev[i])/lsb_fit-1 for i in range(254)]          # codes 1..254
    inl=[(lev[i]-lev[0])/lsb_fit-i for i in range(255)]            # transitions 1..255
    out.update(lsb_fit_mV=lsb_fit*1e3,gain_error_pct=(lsb_fit/lsb-1)*100,offset_lsb=(lev[0]+ (lev[-1]-lev[0])/2)/lsb,
               dnl=dnl,inl=inl,dnl_max=max(dnl),dnl_min=min(dnl),inl_max=max(inl),inl_min=min(inl),levels=lev)
    print("DNL %+.3f/%+.3f LSB  INL %+.3f/%+.3f LSB  LSB(fit)=%.4f mV gain err %.2f%% offset %.2f LSB  ramp step %.3f LSB nonmono %d"%(out["dnl_max"],out["dnl_min"],out["inl_max"],out["inl_min"],lsb_fit*1e3,out["gain_error_pct"],out["offset_lsb"],out["step_lsb"],nonmono))
else: print("missing transitions:",miss[:20],len(miss))
out["pairs"]=pairs   # raw (input, code) data so everything can be recomputed without the waveforms
json.dump(out,open(sys.argv[2],"w"))
