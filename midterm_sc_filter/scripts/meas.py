"""Fit the strobed transient (20 points per clock period, first at 1 ns) and compare with H(z).
usage: meas.py <tran file> <fin> <nsamp> [vdd]   -> uses the last nsamp clock periods"""
import sys, math, cmath, json; sys.path.insert(0,"../common")
import psf_ascii; psf_ascii.MAX_FILE_BYTES = 1024**3   # the 0.5 ms runs are about 100 MB
def num(x):
    m={'k':1e3,'M':1e6,'u':1e-6}
    return float(x[:-1])*m[x[-1]] if x[-1] in m else float(x)
f=sys.argv[1]; fin=num(sys.argv[2]); ns=int(sys.argv[3])
fs=20.48e6; T=1/fs
a1=a2=b=10/229.6; a3=12.49/229.6
d=psf_ascii.parse_file(f); t=d.values["time"]
def col(n): return d.values[n]
vo=[p-n for p,n in zip(col("vop"),col("von"))]; v1=[p-n for p,n in zip(col("xdut.v1p"),col("xdut.v1n"))]
vcm=[(p+n)/2 for p,n in zip(col("vop"),col("von"))]; v1cm=[(p+n)/2 for p,n in zip(col("xdut.v1p"),col("xdut.v1n"))]
# index of strobe points: t = 1n + j*T/20
def idx(j): return j - j0
j0=round((t[0]-1e-9)/(T/20))
jl=round((t[-1]-1e-9)/(T/20))
kl=(jl-19)//20           # last full period
def fit(sig, off, tstamp_off):
    # samples at 1n + (k + off/20) T, time stamp 1n + (k + tstamp_off) T
    S=C=SS=CC=SC=YS=YC=Y=0; n=0; ys=[]
    w=2*math.pi*fin
    for k in range(kl-ns+1, kl+1):
        y=sig[idx(20*k+off)]; tt=1e-9+(k+tstamp_off)*T
        ys.append((tt,y))
    m=sum(y for _,y in ys)/len(ys)
    for tt,y in ys:
        s=math.sin(w*tt); c=math.cos(w*tt); y-=m
        SS+=s*s; CC+=c*c; SC+=s*c; YS+=y*s; YC+=y*c
    det=SS*CC-SC*SC; A=(YS*CC-YC*SC)/det; B=(YC*SS-YS*SC)/det
    res=math.sqrt(sum((y-m-A*math.sin(w*tt)-B*math.cos(w*tt))**2 for tt,y in ys)/len(ys))
    return complex(A,B), m, res   # y = A sin + B cos = Im((A+jB) e^{jwt})... amplitude |A+jB|, phase atan2(B,A)
z1=cmath.exp(-1j*2*math.pi*fin*T)
D=1-(2-a3-a2*b)*z1+(1-a3)*z1*z1
H2=a1*b*z1/D
H1=a1*cmath.exp(-1j*math.pi*fin*T)*(1-z1)/D
amp_in=0.5
out={}
for name,sig,off,ts,H in [("V2",vo,9,0.5,H2),("V1",v1,19,1.0,H1)]:
    X,m,res=fit(sig,off,ts)
    g=abs(X)/amp_in; ph=math.degrees(math.atan2(X.imag,X.real))
    phi=math.degrees(cmath.phase(H))
    dph=(ph-phi+180)%360-180
    out[name]=dict(gain_db=20*math.log10(g), ideal_db=20*math.log10(abs(H)), err_db=20*math.log10(g/abs(H)), phase=ph, ideal_phase=phi, dphase=dph, amp=abs(X), offset=m, resid_rms=res)
    print("%s: amp=%.5f V gain=%.3f dB ideal=%.3f dB err=%+.3f dB | phase=%.2f ideal=%.2f diff=%+.2f deg | offset=%.2f mV resid=%.3f mV"%(name,abs(X),out[name]["gain_db"],out[name]["ideal_db"],out[name]["err_db"],ph,phi,dph,m*1e3,res*1e3))
i0=idx(20*(kl-ns+1)); i1=idx(20*kl+19)
idd=-sum(col("Vdd:p")[i0:i1+1])/(i1-i0+1)
q=col("qdd"); idd=-(5e-3*(q[i1]-q[i0])+sum((q[i]+q[i+1])/2*(t[i+1]-t[i]) for i in range(i0,i1)))/(1e6*(t[i1]-t[i0])); out["idd_uA"]=idd*1e6; out["vocm"]=sum(vcm[i0:i1+1])/(i1-i0+1); out["v1cm"]=sum(v1cm[i0:i1+1])/(i1-i0+1)
out["vo_max"]=max(vo[i0:i1+1]); out["vo_min"]=min(vo[i0:i1+1]); out["v1_max"]=max(v1[i0:i1+1]); out["v1_min"]=min(v1[i0:i1+1])
print("Idd(avg)=%.2f uA  Vocm=%.3f V1cm=%.3f  Vo range [%.3f,%.3f]  V1 range [%.3f,%.3f]  x1p=%.1f mV x2p=%.1f mV"%(out["idd_uA"],out["vocm"],out["v1cm"],out["vo_min"],out["vo_max"],out["v1_min"],out["v1_max"],col("xdut.x1p")[i1]*1e3,col("xdut.x2p")[i1]*1e3))
if len(sys.argv)>4: json.dump(out,open(sys.argv[4],"w"),indent=1)
# ---- waveform dumps for the report (only when a json name is given) ----
if len(sys.argv)>4:
    stem=sys.argv[4][:-5]
    vi=[p-n for p,n in zip(col("vip"),col("vin"))]
    with open(stem+"_full.csv","w") as fo:          # one point per clock period over the whole run
        fo.write("t,vin,v1,vo\n")
        for k in range(0,kl+1):
            a=idx(20*k+9); b_=idx(20*k+19)
            if a<0 or b_<0: continue
            fo.write("%.6e,%.5f,%.5f,%.5f\n"%(t[a],vi[a],v1[b_],vo[a]))
    npd=max(40,int(round(2*fs/fin)))
    with open(stem+"_zoom.csv","w") as fo:          # 20 points per clock period over the last two input periods
        fo.write("t,vin,v1,vo\n")
        for i in range(idx(20*(kl-npd+1)),idx(20*kl+19)+1):
            fo.write("%.7e,%.5f,%.5f,%.5f\n"%(t[i],vi[i],v1[i],vo[i]))
