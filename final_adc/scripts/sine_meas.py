"""SNDR/ENOB from the strobed output codes of tb_sine (256-point coherent FFT) and average currents.
usage: sine_meas.py <tran file> <mbin> <vdd> [json]"""
import sys, math, cmath, json; sys.path.insert(0,"../common")
import psf_ascii
d=psf_ascii.parse_file(sys.argv[1]); mbin=int(sys.argv[2]); vdd=float(sys.argv[3])
t=d.values["time"]; n=len(t)
codes=[sum((1 if d.values["d%d"%i][k]>vdd/2 else 0)<<i for i in range(8)) for k in range(n)]
N=256; c=codes[-N:]
X=[sum(c[k]*cmath.exp(-2j*math.pi*b*k/N) for k in range(N)) for b in range(N//2+1)]
p=[abs(x)**2 for x in X]
sig=p[mbin]; nd=sum(p[1:N//2])+p[N//2]/2-sig     # one-sided, exclude DC
sndr=10*math.log10(sig/nd); enob=(sndr-1.76)/6.02
# largest spur
spur=max((p[b],b) for b in range(1,N//2+1) if b!=mbin)
sfdr=10*math.log10(sig/spur[0])
amp=2*abs(X[mbin])/N
i0=n-N-1; dt=t[-1]-t[i0]
def avg(q):
    v=d.values[q]
    return -(30e-6*(v[-1]-v[i0])+sum((v[i]+v[i+1])/2*(t[i+1]-t[i]) for i in range(i0,n-1)))/(1e3*dt)
cur={k:avg(q) for k,q in (("idd","qdd"),("irefp","qrp"),("irefn","qrn"))}
vcmv=0.4; vpp=1.0
pw=cur["idd"]*vdd+cur["irefp"]*(vcmv+vpp/4)+cur["irefn"]*(vcmv-vpp/4)
out=dict(mbin=mbin,fin_MHz=mbin*102.4/256,sndr_db=sndr,enob=enob,sfdr_db=sfdr,spur_bin=spur[1],amp_lsb=amp,code_min=min(c),code_max=max(c),
         idd_uA=cur["idd"]*1e6,irefp_uA=cur["irefp"]*1e6,irefn_uA=cur["irefn"]*1e6,power_uW=pw*1e6,codes=c,
         spectrum_dbfs=[10*math.log10(max(x,1e-30)/( (N*127.5/2)**2)) for x in p])
print("bin %d fin=%.2f MHz SNDR=%.2f dB ENOB=%.2f SFDR=%.1f dB (bin %d) amp=%.1f LSB codes %d..%d | Idd=%.1f uA Irefp=%.2f uA Irefn=%.2f uA P=%.1f uW"%(mbin,out["fin_MHz"],sndr,enob,sfdr,spur[1],amp,min(c),max(c),out["idd_uA"],out["irefp_uA"],out["irefn_uA"],out["power_uW"]))
if len(sys.argv)>4: json.dump(out,open(sys.argv[4],"w"))
