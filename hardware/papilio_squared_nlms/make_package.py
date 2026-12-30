#!/usr/bin/env python3
"""Build papilio_squared_nlms_package.zip (Python zipfile) and verify it."""
import os, zipfile, hashlib
ROOT = os.path.dirname(os.path.abspath(__file__))
OUT = os.path.join(ROOT, "papilio_squared_nlms_package.zip")
INCLUDE_DIRS = ["rtl", "tb", "model", "host", "ise", "vectors", "results", "yosys"]
INCLUDE_FILES = ["README.md", "LICENSE_NOTICE.md", "make_package.py"]
SKIP_EXT = {".vvp", ".pyc"}
def files():
    for f in INCLUDE_FILES:
        if os.path.exists(os.path.join(ROOT, f)): yield f
    for d in INCLUDE_DIRS:
        for dp, dn, fn in os.walk(os.path.join(ROOT, d)):
            dn[:] = [x for x in dn if x != "__pycache__"]
            for f in sorted(fn):
                if os.path.splitext(f)[1] in SKIP_EXT or f.startswith("_"): continue
                yield os.path.relpath(os.path.join(dp, f), ROOT)
lst = sorted(set(files()))
with zipfile.ZipFile(OUT, "w", zipfile.ZIP_DEFLATED) as z:
    for f in lst: z.write(os.path.join(ROOT, f), "papilio_squared_nlms/" + f)
with zipfile.ZipFile(OUT) as z:
    bad = z.testzip(); names = z.namelist()
    for f in lst:
        a = hashlib.sha256(open(os.path.join(ROOT, f), "rb").read()).hexdigest()
        b = hashlib.sha256(z.read("papilio_squared_nlms/" + f)).hexdigest()
        assert a == b, f
print(f"zip {OUT} bytes={os.path.getsize(OUT)} files={len(names)} testzip={'OK' if bad is None else bad} sha256-verified")
