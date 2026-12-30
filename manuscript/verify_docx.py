import docx, re, sys, zipfile
p = sys.argv[1] if len(sys.argv) > 1 else "/workspace/snn_manuscript/main.docx"
d = docx.Document(p)
texts = [para.text for para in d.paragraphs]
for t in d.tables:
    for row in t.rows:
        for c in row.cells: texts.append(c.text)
full = "\n".join(texts)
xml = zipfile.ZipFile(p).read("word/document.xml").decode()
print("native tables:", len(d.tables), [ (len(t.rows), len(t.columns)) for t in d.tables])
print("OMML equations (m:oMath):", xml.count("<m:oMath>") + xml.count("<m:oMath "), " display (m:oMathPara):", xml.count("<m:oMathPara"))
print("images:", xml.count("<pic:pic"))
for pat in ["[tab:", "[eq:", "[fig:", "[sec:", "[app:", "\\", "TODO", "??", "[?]"]:
    n = full.count(pat); print(repr(pat), n)
    if n:
        for m in re.finditer(re.escape(pat), full):
            print("   ...", full[max(0,m.start()-60):m.start()+60].replace("\n"," ")); break
print("captions:", re.findall(r"(Table S?\d+\.|Figure S?\d+\.)", full))
print("eq numbers in OMML:", sorted(set(re.findall(r"<m:t>\((\d+)\)</m:t>", xml)))[:30])
print("placeholders:", [x[:90] for x in texts if x.strip().startswith("[") and ("pending" in x or "Exp08" in x)])
print("cites like [n]:", len(re.findall(r"\[\d+(?:[,–-]\s?\d+)*\]", full)))
print("heads:", [x for x in texts if re.match(r"^([0-9]+(\.[0-9]+)?|S[0-9]+(\.[0-9]+)?)\.?\s", x)][:40])
