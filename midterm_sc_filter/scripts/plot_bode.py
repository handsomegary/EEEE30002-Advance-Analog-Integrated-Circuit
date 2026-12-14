"""Bode plot (magnitude and phase) of the z-domain prototype, with the specification mask."""
import numpy as np, matplotlib; matplotlib.use("Agg")
import matplotlib.pyplot as plt, json
plt.rcParams.update({"font.family":"Arial","font.size":8,"pdf.fonttype":42})
fs=20.48e6; T=1/fs
a1=a2=b=10/229.6; a3=12.49/229.6
def H(f):
    z1=np.exp(-2j*np.pi*f*T); return a1*b*z1/(1-(2-a3-a2*b)*z1+(1-a3)*z1**2)
f=np.logspace(3,np.log10(fs/2),4000); h=H(f)
r=np.sqrt(1-a3); th=np.arccos((2-a3-a2*b)/(2*r))
s=np.log(r)+1j*th; w0=abs(s)/T; Q=abs(s)/(-2*s.real)
info=dict(a1=a1,a2=a2,b=b,a3=a3,pole_radius=r,pole_angle_rad=th,f0_Hz=w0/2/np.pi,Q=Q,
          dc_gain_db=float(20*np.log10(abs(H(1.0)))),
          pass_max_db=float(20*np.log10(abs(H(np.linspace(1,100e3,5001)))).max()),
          pass_min_db=float(20*np.log10(abs(H(np.linspace(1,100e3,5001)))).min()),
          g20k_db=float(20*np.log10(abs(H(20e3)))),g100k_db=float(20*np.log10(abs(H(100e3)))),g2580k_db=float(20*np.log10(abs(H(2580e3)))),
          stop_att_min_db=float(-20*np.log10(abs(H(np.linspace(2580e3,fs/2,5001)))).max()),
          ph20k=float(np.degrees(np.angle(H(20e3)))),ph100k=float(np.degrees(np.angle(H(100e3)))),ph2580k=float(np.degrees(np.unwrap(np.angle(H(np.linspace(1,2580e3,20001))))[-1])))
json.dump(info,open("../results/prototype.json","w"),indent=1); print(info)
fig,ax=plt.subplots(2,1,figsize=(3.4,3.6),sharex=True)
ax[0].semilogx(f,20*np.log10(abs(h)),"k",lw=1)
ax[0].fill_between([1e3,100e3],[1,1],[6,6],color="0.8",lw=0); ax[0].fill_between([1e3,100e3],[-1,-1],[-80,-80],color="0.8",lw=0)
ax[0].fill_between([2580e3,fs/2],[-46,-46],[6,6],color="0.8",lw=0)
for fx in (20e3,100e3,2580e3): ax[0].plot(fx,20*np.log10(abs(H(fx))),"o",ms=3,color="C3")
ax[0].set_ylim(-80,6); ax[0].set_ylabel("|H| (dB)"); ax[0].grid(True,which="both",lw=0.3,alpha=0.5)
ax[0].text(1.2e3,-40,"shaded: outside\nspecification",fontsize=7)
ax[1].semilogx(f,np.degrees(np.unwrap(np.angle(h))),"k",lw=1)
ax[1].set_ylabel("Phase (deg)"); ax[1].set_xlabel("Frequency (Hz)"); ax[1].grid(True,which="both",lw=0.3,alpha=0.5)
ax[1].set_xlim(1e3,fs/2)
fig.tight_layout(pad=0.3); fig.savefig("../figures/fig_bode.pdf"); fig.savefig("../figures/fig_bode.png",dpi=200)
