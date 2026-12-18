"""Build the publishable copy of the working folder.

usage: python -I sanitize.py <rules.json> <source root> <output root>

The rules file is private and stays outside the repository: it holds the real names that
must not be published and the neutral alias for each (see rules.example.json for the format).
Text files are rewritten rule by rule, in order; PDF and PNG files are copied unchanged, so
the sources they are built from must already use the aliases (rebuild them from the output
tree, or check them with scan.py).
"""
import sys, os, re, json, shutil
cfg = json.load(open(sys.argv[1], encoding="utf8")); src, dst = sys.argv[2], sys.argv[3]
RULES = [(re.compile(a), b) for a, b in cfg["replace"]]
TEXT = set(cfg.get("text_ext", [".py", ".sh", ".spi", ".scs", ".tex", ".md", ".json", ".txt", ".csv"]))
BIN = set(cfg.get("binary_ext", [".pdf", ".png"]))
TOP_DIRS, TOP_FILES = set(cfg["top_dirs"]), set(cfg["top_files"])
SKIP_DIRS = set(cfg.get("skip_dirs", ["__pycache__", ".git"]))
SKIP_FILE = [re.compile(p) for p in cfg.get("skip_file_patterns", [])]
NOEXT_TEXT = set(cfg.get("text_files_without_ext", []))

def clean(t):
    for a, b in RULES: t = a.sub(b, t)
    return t

n = 0
for root, dirs, files in os.walk(src):
    dirs[:] = [d for d in dirs if d not in SKIP_DIRS]
    rel = os.path.relpath(root, src).replace("\\", "/")
    if rel == ".":
        dirs[:] = [d for d in dirs if d in TOP_DIRS]; files = [f for f in files if f in TOP_FILES]
    for f in files:
        ext = os.path.splitext(f)[1].lower()
        path = (rel + "/" + f) if rel != "." else f
        if any(p.search(path) for p in SKIP_FILE): continue
        text = ext in TEXT or path in NOEXT_TEXT
        if not text and ext not in BIN: continue
        o = os.path.join(dst, rel, f); os.makedirs(os.path.dirname(o), exist_ok=True)
        if text:
            t = open(os.path.join(root, f), encoding="utf8", errors="replace").read()
            open(o, "w", encoding="utf8", newline="\n").write(clean(t))
        else: shutil.copyfile(os.path.join(root, f), o)
        n += 1
print(n, "files")
