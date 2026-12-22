"""Log quirks: responses in Polish, false denials of the schema, leaked reasoning, loops, etc. Usage: python3 -I analysis/scripts/log_quirks.py"""
import glob,json,re,os,sys,collections as C
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from paths import REPO, HARNESS  # noqa: E402
ROOT = REPO
R=[]
for f in sorted(glob.glob(ROOT+"/logs/badanie_[EMH]*/state.json")):
    m=re.match(r"badanie_([EMH]\d)_(low|high)_(.+?)_r(\d+)_",os.path.basename(os.path.dirname(f)))
    for i,t in enumerate(json.load(open(f))["turns"]):
        r=t.get("response") or ""
        prose=re.sub(r"```.*?```","",r,flags=re.S)
        R.append(dict(model=m.group(3),task=m.group(1),var=m.group(2),rep=m.group(4),turn=i+1,resp=r,prose=prose,dir=os.path.basename(os.path.dirname(f)),t=t))
PL=re.compile(r"[ąćęłńóśźż]|\b(jest|nie|oraz|tabeli|zapytanie|kolumn[aey]|projekt[óy]w|który|które|dla|się|należy)\b",re.I)
def show(title,pred,n=4,field="prose"):
    hits=[x for x in R if pred(x)]
    print(f"\n### {title}: {len(hits)} turns", dict(C.Counter(x['model'] for x in hits)))
    for x in hits[:n]:
        txt=x[field].strip().replace("\n"," ")
        print(f"  [{x['dir'][:40]} t{x['turn']}] {txt[:300]}")
    return hits
show("Polish prose", lambda x: len(PL.findall(x['prose']))>=3)
show("Polish in SQL comments/aliases", lambda x: len(PL.findall(re.sub(r'.*?```(.*?)```.*',r'\1',x['resp'],flags=re.S)))>=3 and len(PL.findall(x['prose']))<3, field="resp")
print("\nprose length (chars) median by model:")
for m in sorted({x['model'] for x in R}):
    L=sorted(len(x['prose']) for x in R if x['model']==m); print(" ",m,L[len(L)//2],"max",L[-1])
h=show("claude polish", lambda x: x['model']=='claude' and len(PL.findall(x['prose']))>=3, n=2)
for x in h: print(x['resp'][:1500])
show("Any Polish (1-2 hits)", lambda x: 1<=len(PL.findall(x['prose']))<3, n=8)
NEG=re.compile(r"(does not|doesn't|do not|don't|is not|isn't) (exist|have|contain|appear|include)[^.]{0,80}(column|table|field|schema|DDL)|not (present|available|defined|found) in the (schema|DDL|provided)|no (such )?(column|table|field)[^.]{0,40}(in|exists)|(schema|DDL) (does not|doesn't) (contain|include|have|define)",re.I)
show("Schema denial", lambda x: bool(NEG.search(x['prose'])), n=12)
print("\n\n===== FALSE DENIALS")
ddl=open(HARNESS+"/simplified_ddl.sql").read()
cols=C.defaultdict(set)
for blk in re.split(r"(?=CREATE TABLE)",ddl)[1:]:
    tname=re.match(r"CREATE TABLE `?(\w+)`?",blk).group(1)
    for cm in re.finditer(r"^\s*`(\w+)`\s+\w",blk,re.M): cols[tname].add(cm.group(1))
allcols=set().union(*cols.values())
print("tables",len(cols),"columns",sum(len(v) for v in cols.values()),"distinct column names",len(allcols))
SENT=re.compile(r"[^.\n]*(?:does not|doesn't|do not|don't|is not|isn't|no|not)\b[^.\n]*(?:exist|present|available|defined|found|contain|have|include|in the schema|in the DDL)[^.\n]*",re.I)
fd=[]
for x in R:
    for s in SENT.findall(x['prose']):
        ids=re.findall(r"`([\w.]+)`",s)
        for idn in ids:
            col=idn.split('.')[-1]; tab=idn.split('.')[0] if '.' in idn else None
            # claim: column/table missing but it exists
            if (col in allcols or col in cols) and re.search(r"(no|not|n't)\b[^`]{0,40}`"+re.escape(idn)+"`|`"+re.escape(idn)+r"`[^.]{0,30}(does not|doesn't|is not|isn't|not) (exist|present|available|defined|found)",s,re.I):
                fd.append((x,idn,s.strip()))
print("false-denial candidates",len(fd),C.Counter(x['model'] for x,_,_ in fd))
seen=set()
for x,idn,s in fd:
    k=(x['model'],idn)
    if k in seen: continue
    seen.add(k); print(f"  [{x['dir'][:42]} t{x['turn']}] {idn}: {s[:260]}")
print("\n\n===== PRECISE FALSE DENIALS")
N=r"(?:does not|doesn't|do not|don't|is not|isn't|not)"
pats=[
 ("T has no C", re.compile(r"`(\w+)` table "+N+r" (?:have|contain|include) (?:a |an |any )?(?:column )?(?:named |called )?`(\w+)`",re.I), lambda m:(m.group(1),m.group(2))),
 ("T has no C b", re.compile(r"the table `(\w+)` "+N+r" (?:have|contain|include) (?:a |an )?(?:column )?(?:named )?`(\w+)`",re.I), lambda m:(m.group(1),m.group(2))),
 ("C not in T", re.compile(r"(?:column )?`(?:\w+\.)?(\w+)`(?: column)? "+N+r" (?:exist|present|available|defined|found)(?: directly)? in (?:the )?`(\w+)`",re.I), lambda m:(m.group(2),m.group(1))),
 ("C not in schema", re.compile(r"`(?:\w+\.)?(\w+)`(?: column| table| field)? (?:is |are )?(?:not|does not|doesn't) (?:exist|present|available|defined|found|appear)[^.`]{0,25}(?:schema|DDL)",re.I), lambda m:(None,m.group(1))),
 ("schema lacks C", re.compile(r"(?:schema|DDL) (?:does not|doesn't) (?:have|contain|include|define) (?:a |an |any )?(?:column |table |field )?(?:named )?`(\w+)`",re.I), lambda m:(None,m.group(1))),
 ("no C column", re.compile(r"(?:there is |there's )?no `(\w+)` (?:column|table|field)",re.I), lambda m:(None,m.group(1))),
]
FD=[]
for x in R:
    for name,pat,get in pats:
        for m in pat.finditer(x['prose']):
            T,Cn=get(m)
            if T and T in cols: false = Cn in cols[T]
            else: false = Cn in allcols or Cn in cols
            if false:
                a=max(0,m.start()-150); FD.append((x,name,T,Cn,x['prose'][a:m.end()+150].replace("\n"," ")))
print(len(FD), C.Counter(x['model'] for x,*_ in FD))
print("trials:", len({x['dir'] for x,*_ in FD}))
for x,name,T,Cn,ctx in FD:
    print(f"\n  [{x['model']} {x['task']}_{x['var']} r{x['rep']} t{x['turn']}] {name} T={T} C={Cn}\n     ...{ctx}...")
print("\n\n===== OTHER QUIRKS")
def cnt(title,pred,n=3,field="prose"):
    hits=[x for x in R if pred(x)]
    print(f"\n### {title}: {len(hits)}", dict(C.Counter(x['model'] for x in hits)))
    for x in hits[:n]:
        tx=x[field]; mm=pred(x)
        print(f"  [{x['model']} {x['task']}_{x['var']} r{x['rep']} t{x['turn']}] {re.sub(r'\s+',' ',tx)[:260]}")
rx=lambda p,fl=re.I: (lambda x: re.search(p,x['prose'],fl))
cnt("Apologies", rx(r"\b(apologi[sz]e|sorry|przepraszam)"),1)
cnt("But wait / Actually self-correction", rx(r"\bbut wait\b|\bwait,|\bhmm\b"),2)
cnt("Asks user for clarification", rx(r"(could|can) you (please )?(clarify|provide|confirm|specify)|please (clarify|provide more)|proszę o doprecyzowanie|czy możesz"),3)
cnt("Pushback on feedback", rx(r"(already (includes|filters|uses|applied|accounts)|the (previous|current) query already|feedback (is|seems) (incorrect|wrong)|nie rozumiem)"),4)
cnt("Fabricated results", rx(r"(the result (is|will be) \d|returns? \d+ (rows|projects|teachers|students)|\| *\d+ *\|.*\| *\d+ *\||output:|result:\s*\n?\s*\|)"),3)
cnt("Other dialect mention", rx(r"postgres|sqlite|sql server|t-sql|oracle|ILIKE|::date|window function|CTE|common table expression"),3)
cnt("Mentions MySQL 5.7 limitation", rx(r"5\.7"),2)
cnt("Think tags", lambda x: re.search(r"<think>|</think>|<reasoning>",x['resp']),2,"resp")
cnt("Truncated (stop_reason length)", lambda x: str(x['t'].get('stop_reason')) in ('length','max_tokens'),2,"resp")
cnt("Polish literal in SQL", lambda x: re.search(r"'[^']*(realiz|plan(owa|ow)|zako[nń]cz|nauczyciel|ucze[nń]|finali|wojew|edycj|aktywn)[^']*'",x['resp'],re.I),4,"resp")
cnt("Assumptions", rx(r"\bassum(e|ing|ption)"),1)
cnt("Explicit schema quoting (CREATE TABLE in prose)", rx(r"CREATE TABLE"),1)
# identical full response repeated in consecutive turns
rep=C.Counter(); exs=[]
prev={}
for x in R:
    k=x['dir']
    if x['turn']>1 and prev.get(k)==x['resp'].strip() and x['resp'].strip():
        rep[x['model']]+=1
        if len(exs)<3: exs.append(x)
    prev[k]=x['resp'].strip()
print("\n### Byte-identical full response to previous turn:",dict(rep))
print("\n\n===== FOCUSED")
h=[x for x in R if '<think>' in x['resp'] or '</think>' in x['resp']]
x=h[0]; print("THINK sample:", re.sub(r'\s+',' ',x['resp'])[:600])
print("think with SQL inside think only?", sum(1 for x in h if '</think>' not in x['resp']), "unclosed think")
cnt("Role confusion: asks for SQL / says no query", rx(r"no (actual )?SQL query (was )?provided|provide the SQL query|haven't provided|did not provide"),4)
noop=[]
for x in R:
    for m in re.finditer(r"(?:[Cc]orrected|[Cc]hanged|[Uu]pdated|[Ff]ixed)[^.\n]{0,40}?(?:from )?`?([\w.]+)`? (?:to|with|instead of) `?([\w.]+)`?(?: instead of `?([\w.]+)`?)?",x['prose']):
        a,b,c=m.group(1),m.group(2),m.group(3)
        if a==b or (c and b==c): noop.append((x,m.group(0)))
print("\n### No-op corrections:",len(noop),C.Counter(x['model'] for x,_ in noop))
for x,s in noop[:5]: print(f"  [{x['model']} {x['task']} t{x['turn']}] {s}")
cnt("Invented MySQL 5.7 rules", rx(r"MySQL 5\.7 (requires|does not allow|doesn't allow|needs|enforces|is strict)"),6)
cnt("Doubling down 'indeed'", rx(r"\bindeed\b"),3)
pol=[]
for x in R:
    sq=x['t'].get('sql') or ''
    for lit in re.findall(r"'([^'\n]{2,40})'",sq):
        if re.search(r"[ąćęłńóśźż]|realiz|planow|zako[nń]cz|nauczyc|ucze[nń]|finali|wojew|edycj|aktywn|zgłosz|projekt\b|szkoł",lit,re.I): pol.append((x,lit))
print("\n### Polish literals in SQL:",len(pol),C.Counter(x['model'] for x,_ in pol)); print("  ",C.Counter(l for _,l in pol).most_common(15))
