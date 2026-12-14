"""Choose the z-domain prototype of the 2nd-order SC low-pass filter.

Structure (two half-delay integrators, damping cap on the first one):
    H(z) = a1*b*z^-1 / (1 - (2 - a3 - a2*b) z^-1 + (1 - a3) z^-2)
DC gain = a1/a2, pole radius^2 = 1 - a3.
"""
import numpy as np, json
fs = 20.48e6; T = 1/fs
fp, fst = 100e3, 2580e3

def H(f, a1, a2, a3, b):
    z1 = np.exp(-2j*np.pi*f*T)
    return a1*b*z1/(1 - (2 - a3 - a2*b)*z1 + (1 - a3)*z1**2)

def metrics(a1, a2, a3, b):
    f = np.linspace(1, fp, 2001)
    g = 20*np.log10(abs(H(f, a1, a2, a3, b)))
    fsb = np.linspace(fst, fs/2, 2001)
    gs = 20*np.log10(abs(H(fsb, a1, a2, a3, b)))
    return g.max(), g.min(), -gs.max()

best = None
for f0 in np.arange(120e3, 185e3, 1e3):
    for Q in np.arange(0.60, 1.10, 0.01):
        w = 2*np.pi*f0*T
        # exact pole placement: r, theta from s-domain pole mapped with z = exp(sT)
        sig = w/(2*Q); wd = w*np.sqrt(1 - 1/(4*Q*Q)) if Q > 0.5 else 0
        r = np.exp(-sig); th = wd
        a3 = 1 - r*r; a2b = 2 - a3 - 2*r*np.cos(th)
        a2 = b = np.sqrt(a2b); a1 = a2
        gmax, gmin, att = metrics(a1, a2, a3, b)
        ripple = max(abs(gmax), abs(gmin))
        if att < 49.0:   # keep 3 dB of stopband margin
            continue
        spread = 1/min(a1, a2, a3, b)
        cost = ripple
        if best is None or cost < best[0]:
            best = (cost, f0, Q, a1, a2, a3, b, gmax, gmin, att, spread)
print("best  ripple=%.3f dB f0=%.0f Q=%.2f a1=a2=b=%.5f a3=%.5f  pass[%.3f,%.3f] att=%.2f spread=%.1f" %
      (best[0], best[1], best[2], best[3], best[5], best[7], best[8], best[9], best[10]))
for f0, Q in [(140e3, 0.85), (150e3, 0.80), (150e3, 0.85), (160e3, 0.80)]:
    w = 2*np.pi*f0*T; sig = w/(2*Q); wd = w*np.sqrt(1 - 1/(4*Q*Q))
    r = np.exp(-sig); a3 = 1 - r*r; a2b = 2 - a3 - 2*r*np.cos(wd); a = np.sqrt(a2b)
    print(f0, Q, "a=%.5f a3=%.5f" % (a, a3), "pass max/min %.3f %.3f att %.2f" % metrics(a, a, a3, a), "spread %.1f" % (1/a))
