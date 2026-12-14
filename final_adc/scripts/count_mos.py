"""Flattened transistor count of a SPICE netlist: count_mos.py <file> <top>"""
import sys, re
sub={}; cur=None
for l in open(sys.argv[1]):
    t=l.split()
    if not t: continue
    if t[0].lower()==".subckt": cur=t[1]; sub[cur]=[]
    elif t[0].lower()==".ends": cur=None
    elif cur and t[0][0] in "mx": sub[cur].append(t)
def n(s):
    c=0
    for t in sub[s]:
        if t[0][0]=="m":
            m=[int(x[2:]) for x in t if x.startswith("m=")]; c+=m[0] if m else 1
        else: c+=n(t[-1])
    return c
print(n(sys.argv[2]))
