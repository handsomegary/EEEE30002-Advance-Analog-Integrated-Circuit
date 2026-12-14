"""ADC plots: spectra (three tones), SNDR versus input frequency, INL/DNL for all corners. Writes results/summary.json."""
import numpy as np, json, glob, os, matplotlib; matplotlib.use("Agg")
import matplotlib.pyplot as plt
plt.rcParams.update({"font.family":"Arial","font.size":8,"pdf.fonttype":42})
R="../results/"; fs=102.4
def load(n): return json.load(open(R+n))
# spectra
fig,ax=plt.subplots(1,3,figsize=(7.0,2.2),sharey=True)
for a,mb in zip(ax,(17,29,119)):
    d=load("sine_tt_0.8_%d_27.json"%mb); sp=np.array(d["spectrum_dbfs"]); f=np.arange(len(sp))*fs/256
    a.vlines(f[1:],-110,sp[1:],lw=0.7,color="C0"); a.set_ylim(-100,5); a.set_xlim(0,51.2)
    a.set_title("%.1f MHz: SNDR %.2f dB, SFDR %.1f dB"%(d["fin_MHz"],d["sndr_db"],d["sfdr_db"]),fontsize=7); a.set_xlabel("Frequency (MHz)"); a.grid(lw=0.3,alpha=0.5)
ax[0].set_ylabel("Magnitude (dBFS)")
fig.tight_layout(pad=0.4); fig.savefig("../figures/fig_spectra.pdf"); fig.savefig("../figures/fig_spectra.png",dpi=160)
# SNDR vs fin
pts=sorted((load(os.path.basename(f))["fin_MHz"],load(os.path.basename(f))["sndr_db"]) for f in glob.glob(R+"sine_tt_0.8_*_27.json"))
fig,a=plt.subplots(figsize=(3.4,2.2)); x=[p[0] for p in pts]; y=[p[1] for p in pts]
a.plot(x,y,"o-",ms=3,lw=1); a.axhline(pts[[p[0] for p in pts].index(min(x_ for x_ in [p[0] for p in pts] if abs(x_-6.8)<0.01))][1]-3,color="C3",ls="--",lw=0.8); a.text(1,pts[[p[0] for p in pts].index(min(x_ for x_ in [p[0] for p in pts] if abs(x_-6.8)<0.01))][1]-3.6,"SNDR(6.8 MHz) − 3 dB",color="C3",fontsize=7)
a.axhline(49.92,color="0.5",ls=":",lw=0.8); a.text(1,50.1,"ideal 8 bit",fontsize=7,color="0.4")
a.set_xlabel("Input frequency (MHz)"); a.set_ylabel("SNDR (dB)"); a.set_ylim(40,52); a.set_xlim(0,max(x)+2); a.grid(lw=0.3,alpha=0.5)
fig.tight_layout(pad=0.4); fig.savefig("../figures/fig_sndr.pdf"); fig.savefig("../figures/fig_sndr.png",dpi=160)
# INL/DNL
cs=[c for c in ("tt","ss","ff","sf","fs") if os.path.exists(R+"ramp_%s_0.8_27.json"%c)]
if cs:
    fig,ax=plt.subplots(2,len(cs),figsize=(7.0,3.2),sharex=True,sharey="row")
    for j,c in enumerate(cs):
        d=load("ramp_%s_0.8_27.json"%c)
        ax[0,j].step(range(1,255),d["dnl"],lw=0.6,where="mid"); ax[1,j].step(range(1,256),d["inl"],lw=0.6,where="mid")
        ax[0,j].set_title("%s\nDNL %+.2f/%+.2f\nINL %+.2f/%+.2f"%(c.upper(),d["dnl_max"],d["dnl_min"],d["inl_max"],d["inl_min"]),fontsize=6.5)
        ax[1,j].set_xlabel("Code"); ax[0,j].set_ylim(-0.6,0.6); ax[1,j].set_ylim(-1.1,1.1); ax[0,j].grid(lw=0.3,alpha=0.5); ax[1,j].grid(lw=0.3,alpha=0.5)
    ax[0,0].set_ylabel("DNL (LSB)"); ax[1,0].set_ylabel("INL (LSB)")
    fig.tight_layout(pad=0.4); fig.savefig("../figures/fig_inl_dnl.pdf"); fig.savefig("../figures/fig_inl_dnl.png",dpi=160)
print(pts)
