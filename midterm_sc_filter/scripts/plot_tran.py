"""Transient plots for the report from results/tr_tt_0.8_<f>_27_{full,zoom}.csv and the summary table."""
import numpy as np, json, matplotlib; matplotlib.use("Agg")
import matplotlib.pyplot as plt
plt.rcParams.update({"font.family":"Arial","font.size":8,"pdf.fonttype":42})
R="../results/"
cases=[("20k","20 kHz"),("100k","100 kHz"),("2580k","2580 kHz")]
fig,ax=plt.subplots(3,2,figsize=(7.0,4.6))
for r,(tag,lab) in enumerate(cases):
    full=np.genfromtxt(R+"tr_tt_0.8_%s_27_full.csv"%tag,delimiter=",",names=True)
    zoom=np.genfromtxt(R+"tr_tt_0.8_%s_27_zoom.csv"%tag,delimiter=",",names=True)
    a=ax[r,0]; a.plot(full["t"]*1e3,full["vo"],lw=0.4,color="C0",label="V$_{out}$ (OTA2)"); a.plot(full["t"]*1e3,full["v1"],lw=0.4,color="C1",label="V$_1$ (OTA1)")
    a.set_xlim(0,0.5); a.set_ylabel("Diff. output (V)"); a.set_title("%s input, ±0.5 V: 0 to 0.5 ms (one point per clock)"%lab,fontsize=8); a.grid(lw=0.3,alpha=0.5)
    if tag=="2580k": a.set_ylim(-0.012,0.012)
    b=ax[r,1]; t0=zoom["t"][0]; sc=1e6
    b.plot((zoom["t"]-t0)*sc,zoom["vin"],lw=0.6,color="0.6",label="V$_{in}$")
    b.plot((zoom["t"]-t0)*sc,zoom["vo"],lw=0.8,color="C0",label="V$_{out}$"); b.plot((zoom["t"]-t0)*sc,zoom["v1"],lw=0.8,color="C1",label="V$_1$")
    b.set_title("steady state (time from %.4f ms)"%(t0*1e3),fontsize=8); b.grid(lw=0.3,alpha=0.5); b.set_xlim(0,(zoom["t"][-1]-t0)*sc)
    if tag=="2580k":
        b2=b.twinx(); b2.plot((zoom["t"]-t0)*sc,zoom["vo"]*1e3,lw=0.8,color="C0"); b2.plot((zoom["t"]-t0)*sc,zoom["v1"]*1e3,lw=0.8,color="C1"); b2.set_ylabel("V$_{out}$, V$_1$ (mV)")
        b.lines[1].set_visible(False); b.lines[2].set_visible(False); b.set_ylabel("V$_{in}$ (V)")
ax[2,0].set_xlabel("Time (ms)"); ax[2,1].set_xlabel("Time (µs)"); ax[0,1].legend(fontsize=6,ncol=3,loc="lower left")
fig.tight_layout(pad=0.4); fig.savefig("../figures/fig_tran.pdf"); fig.savefig("../figures/fig_tran.png",dpi=160)
