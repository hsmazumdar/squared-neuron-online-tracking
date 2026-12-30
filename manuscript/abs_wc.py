import re,sys
t=open(sys.argv[1] if len(sys.argv)>1 else 'main.tex').read()
a=t[t.index('\\begin{abstract}')+16:t.index('\\end{abstract}')]
b=re.sub(r'\$([^$]*)\$', lambda m: ' '+re.sub(r'\\[a-zA-Z]+|[{}\\,]',' ',m.group(1)).replace(' ','')+' ', a)
b=re.sub(r'\\[a-zA-Z]+\*?',' ',b); b=re.sub(r'[{}~]',' ',b)
w=[x for x in b.split() if re.search(r'[A-Za-z0-9]',x)]
print(len(w))
