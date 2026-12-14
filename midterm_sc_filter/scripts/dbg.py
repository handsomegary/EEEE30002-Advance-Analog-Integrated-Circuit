import sys, bisect; sys.path.insert(0,"../common")
import psf_ascii
f=sys.argv[1]; tend=float(sys.argv[2])
d=psf_ascii.parse_file(f); t=d.values["time"]
print(len(t))
def at(name,tt):
    i=bisect.bisect_left(t,tt); return d.values[name][min(i,len(t)-1)]
for k in range(1,7):
    tt=tend*k/6-1e-9
    print("%.2fu"%(tt*1e6), " ".join("%s=%.3f"%(k.split(".")[-1],at(k,tt)) for k in ["vop","von","xdut.v1p","xdut.v1n","xdut.x1p","xdut.x2p","xdut.xa1.vcmfb","xdut.xa2.vcmfb","xdut.vbp","xdut.vbcm","xdut.xa1.a","xdut.xa1.t"]), "Idd=%.2fuA"%(-at("Vdd:p",tt)*1e6))
T=1/20.48e6
def cross(name,t0,t1,rising,th=0.4):
    v=d.values[name]; out=[]
    for i in range(1,len(t)):
        if t0<=t[i]<=t1:
            if rising and v[i-1]<th<=v[i]: out.append(t[i])
            if (not rising) and v[i-1]>th>=v[i]: out.append(t[i])
    return out
t0=tend*0.8; t1=t0+T*1.01
for n in ["xdut.p1","xdut.p1d","xdut.p2","xdut.p2d"]:
    print(n,"rise",["%.1fps"%((x-t0)*1e12) for x in cross(n,t0,t1,True)],"fall",["%.1fps"%((x-t0)*1e12) for x in cross(n,t0,t1,False)])
# average supply current over last 20 periods
import math
i0=bisect.bisect_left(t,tend-20*T); q=0
for i in range(i0+1,len(t)): q+=-(d.values["Vdd:p"][i]+d.values["Vdd:p"][i-1])/2*(t[i]-t[i-1])
print("avg Idd last 20 periods = %.3f uA"%(q/(t[-1]-t[i0])*1e6))
