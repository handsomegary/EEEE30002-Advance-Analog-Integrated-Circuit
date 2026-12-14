import sys, bisect; sys.path.insert(0,"../common")
import psf_ascii
d=psf_ascii.parse_file(sys.argv[1]); t=d.values["time"]; vdd=float(sys.argv[2]) if len(sys.argv)>2 else 0.8
T=1/102.4e6
def edges(name,t0,t1,th=None):
    th=th or vdd/2; v=d.values[name]; out=[]
    i0=bisect.bisect_left(t,t0)
    for i in range(max(i0,1),len(t)):
        if t[i]>t1: break
        if v[i-1]<th<=v[i]: out.append(("r",t[i]))
        if v[i-1]>th>=v[i]: out.append(("f",t[i]))
    return out
def at(name,tt):
    i=bisect.bisect_left(t,tt); return d.values[name][min(i,len(t)-1)]
for k in range(1,int((t[-1]-1e-9)/T)+1):
    t0=1e-9+k*T
    print("=== period %d (CLK rises at %.3f ns)"%(k,t0*1e9))
    for n in ["xdut.rst","xdut.conv","xdut.convd","xdut.trk","xdut.q7","xdut.q0"]:
        print("  %-12s"%n, " ".join("%s%.0f"%(e,(x-t0)*1e12) for e,x in edges(n,t0-0.05e-9,t0+T-0.05e-9)))
    ce=[x for e,x in edges("xdut.cmpck",t0,t0+T) if e=="r"]
    ve=[x for e,x in edges("xdut.valid",t0,t0+T) if e=="r"]
    print("  cmpck rise ps:", " ".join("%.0f"%((x-t0)*1e12) for x in ce))
    print("  valid rise ps:", " ".join("%.0f"%((x-t0)*1e12) for x in ve))
    print("  vp-vn at cmpck rise (mV):", " ".join("%.1f"%((at("xdut.vp",x)-at("xdut.vn",x))*1e3) for x in ce), " cm(mV):"," ".join("%.0f"%((at("xdut.vp",x)+at("xdut.vn",x))*500) for x in ce))
    print("  input diff at sampling (mV) %.1f ; boosted gate max %.3f V; vp,vn end of track %.4f %.4f vs vip,vin %.4f %.4f"%((at("vip",t0)-at("vin",t0))*1e3, max(d.values["xdut.xbp.g"]), at("xdut.vp",t0-5e-12),at("xdut.vn",t0-5e-12),at("vip",t0-5e-12),at("vin",t0-5e-12)))
    ts=t0+0.75*T
    if ts+T<t[-1]:
        code=sum((1 if at("d%d"%i,ts+T)>vdd/2 else 0)<<i for i in range(8))
        print("  code read one period later:",code, " ideal:", int((at("vip",t0)-at("vin",t0)+0.5)*256))
