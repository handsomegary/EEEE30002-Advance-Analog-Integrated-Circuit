"""Scan a tree for names that must not be published. Run it on the output of sanitize.py and
again on the clone just before pushing; push only when it prints TOTAL 0.

usage: python -I scan.py <rules.json> <root>

Checked: file names, text files, the text and the document properties of every PDF (needs
`pdftotext`), and, when <root> is a git work tree, every commit message, author and committer.
A PDF that cannot be read counts as a finding.
"""
import sys, os, re, json, subprocess
sys.stdout.reconfigure(encoding="utf8", errors="replace")
cfg = json.load(open(sys.argv[1], encoding="utf8")); root = sys.argv[2]
PAT = re.compile("|".join("(?:%s)" % p for p in cfg["forbidden"]), re.I)
AUTHOR = cfg["commit_identity"]
hits = 0
def chk(name, text):
    global hits
    for i, l in enumerate(text.splitlines(), 1):
        m = PAT.search(l)
        if m: hits += 1; print("F %s:%d [%s] %s" % (name, i, m.group(0), l.strip()[:120]))
for r, d, fs in os.walk(root):
    if ".git" in d: d.remove(".git")
    for f in fs:
        p = os.path.join(r, f); rel = os.path.relpath(p, root)
        if PAT.search(rel): hits += 1; print("F name", rel)
        if f.lower().endswith(".pdf"):
            try: t = subprocess.run(["pdftotext", p, "-"], capture_output=True, check=True).stdout.decode("utf8", "replace")
            except Exception: t = ""; hits += 1; print("P cannot read", rel)
            chk(rel, t)
            raw = open(p, "rb").read().decode("latin1")
            chk(rel + " (properties)", "\n".join(re.findall(r"/(?:Author|Creator|Producer|Title|Subject|Keywords)\s*\(([^)]*)\)", raw)))
        elif f.lower().endswith((".png", ".jpg")): pass
        else: chk(rel, open(p, encoding="utf8", errors="replace").read())
if os.path.isdir(os.path.join(root, ".git")):
    g = lambda fmt: subprocess.run(["git", "-C", root, "log", "--all", "--format=" + fmt], capture_output=True).stdout.decode("utf8", "replace")
    chk("commit messages", g("%s%n%b"))
    for l in set(g("%an <%ae>%n%cn <%ce>").splitlines()):
        if l and l != AUTHOR: hits += 1; print("F commit identity", l)
print("TOTAL", hits)
sys.exit(1 if hits else 0)
