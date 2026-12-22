"""Numbers for the Results section (success, turns, configurations, consistency, tasks). Usage: python3 -I analysis/scripts/results_stats.py"""
import sys, glob, json, re, os, collections as C
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import error_families as E
cf, eng, ann = E.load_maps()
from paths import REPO, HARNESS  # noqa: E402
ROOT = REPO
ORDER=["alia","bielik","devstral","eurollm","mistral-large","pllum","claude","gemini-flash"]
STRONG={"mistral-large","devstral","claude","gemini-flash"}
T=[]
for f in sorted(glob.glob(ROOT+"/logs/badanie_[EMH]*/state.json")):
    st=json.load(open(f))
    m=re.match(r"badanie_([EMH]\d)_(low|high)_(.+?)_r(\d+)_",os.path.basename(os.path.dirname(f)))
    turns=st["turns"]
    fam=[]
    for t in turns:
        x,_=E.turn_families(t,cf,eng,ann); fam.append(x)
    last=turns[-1]
    succ = last.get("compiled") is True and not fam[-1]
    noexec=[t.get("evaluation_source")=="validator" or t.get("compiled") is False for t in turns]
    semerr=[t.get("compiled") is True and t.get("result_matches") is False for t in turns]
    T.append(dict(model=m.group(3),task=m.group(1),var=m.group(2),rep=m.group(4),n=len(turns),succ=succ,
        first_ok=succ and len(turns)==1, first_valid=not noexec[0], noexec=sum(noexec), sem=sum(semerr),
        end_syn=(not succ) and noexec[-1], fam=fam, sqls=[(t.get("sql") or "").strip() for t in turns],
        resp=[t.get("response") or "" for t in turns], val=[t.get("validation") for t in turns], turns=turns))
def by(m): return [t for t in T if t["model"]==m]
print("== overall")
for m in ORDER:
    X=by(m); s=[t for t in X if t["succ"]]
    cfg=C.defaultdict(list)
    for t in X: cfg[(t["task"],t["var"])].append(t["succ"])
    f1=sum(t["first_ok"] for t in X)
    print(f"{m:14} succ {len(s)}/72 {len(s)/72:.1%} turns {sum(t['n'] for t in X)/72:.2f} turnsS {(sum(t['n'] for t in s)/len(s)) if s else 0:.2f} syn {sum(t['noexec'] for t in X)/72:.2f} sem {sum(t['sem'] for t in X)/72:.2f} cfg3 {sum(all(v) for v in cfg.values())} cfg1 {sum(any(v) for v in cfg.values())} | valid1 {sum(t['first_valid'] for t in X)} EX1 {f1} MRR {len(s)-f1}/{72-f1} endsyn {sum(t['end_syn'] for t in X)}/{72-len(s)}")
print("== succ@k")
for m in ORDER:
    X=by(m); print(m,[sum(t["succ"] and t["n"]<=k for t in X) for k in range(1,8)])
print("== per task (of 6), low/high")
tasks=sorted({t["task"] for t in T},key=lambda x:("EMH".index(x[0]),x))
for m in ORDER:
    X=by(m); print(m," ".join(f"{k}:{sum(t['succ'] for t in X if t['task']==k)}" for k in tasks), "| low",sum(t['succ'] for t in X if t['var']=='low'),"high",sum(t['succ'] for t in X if t['var']=='high'),
      "| first low",sum(t['first_ok'] for t in X if t['var']=='low'),"high",sum(t['first_ok'] for t in X if t['var']=='high'),
      "| turns low %.2f high %.2f"%(sum(t['n'] for t in X if t['var']=='low')/36,sum(t['n'] for t in X if t['var']=='high')/36))
for g in "EMH":
    print(g,"strong",sum(t['succ'] for t in T if t['task'][0]==g and t['model'] in STRONG),"/96 weak",sum(t['succ'] for t in T if t['task'][0]==g and t['model'] not in STRONG),"/96")
for k in tasks:
    print(k,"succ all",sum(t['succ'] for t in T if t['task']==k),"/48 first",sum(t['first_ok'] for t in T if t['task']==k), "weak succ",sum(t['succ'] for t in T if t['task']==k and t['model'] not in STRONG),"/24")
print("== low/high totals")
for g,name in [(STRONG,"strong"),(set(ORDER)-STRONG,"weak")]:
    for v in ["low","high"]:
        X=[t for t in T if t['model'] in g and t['var']==v]
        print(name,v,"succ",sum(t['succ'] for t in X),len(X),"first",sum(t['first_ok'] for t in X),"succ@2",sum(t['succ'] and t['n']<=2 for t in X),"succ@4",sum(t['succ'] and t['n']<=4 for t in X),"turns %.2f"%(sum(t['n'] for t in X)/len(X)))
print("== consistency")
tot=C.Counter()
for m in ORDER:
    cfg=C.defaultdict(list)
    for t in by(m): cfg[(t["task"],t["var"])].append(t)
    a=sum(len({x['first_ok'] for x in v})==1 for v in cfg.values())
    b=sum(len({x['succ'] for x in v})==1 for v in cfg.values())
    c=sum(len({x['n'] for x in v})==1 for v in cfg.values())
    d=sum(len({frozenset(x['fam'][0]) for x in v})==1 for v in cfg.values() if any(x['fam'][0] for x in v))
    dn=sum(1 for v in cfg.values() if any(x['fam'][0] for x in v))
    tot['a']+=a;tot['b']+=b;tot['c']+=c
    print(m,"first",a,"final",b,"turns",c,"firstfam",d,"/",dn)
print(tot)
print("== weak long convos")
W=[t for t in T if t['model'] not in STRONG]
r4=[t for t in W if t['n']>=4]
print("reach4",len(r4),"turns from 4:",sum(t['n']-3 for t in r4),"succ at >=4:",sum(t['succ'] for t in r4), C.Counter(t['model'] for t in r4 if t['succ']))
print("== no-SQL / repeated sql / info schema")
for m in ORDER:
    X=by(m)
    nosql=sum(1 for t in X for f in t['fam'] if 'GEN' in f)
    rep=sum(1 for t in X for a,b in zip(t['sqls'],t['sqls'][1:]) if a and a==b)
    info=sum(1 for t in X for r in t['resp'] if 'information_schema' in r.lower())
    noexec_t=sum(t['noexec'] for t in X)
    print(m,"GENturns",nosql,"repeatedSQL",rep,"info_schema",info,"noexec turns",noexec_t, "trials w/ noexec", sum(t['noexec']>0 for t in X))
print("== regression: same context re-selected later in trial")
for m in ORDER:
    X=by(m); trials_reg=0; filt_reg=0
    for t in X:
        seen=set(); hit=False; fh=False
        for tt in t['turns']:
            if tt.get('feedback_source')=='operator' and tt.get('feedback'):
                c=set(E.contexts_in(tt['feedback'],ann))
                again=c&seen
                if again: hit=True
                if any(cf[x]=='BIZ_FILTER' for x in again): fh=True
                seen|=c
        trials_reg+=hit; filt_reg+=fh
    print(m,"trials with re-selected ctx",trials_reg,"filter re-selected",filt_reg)
print("== mistral M1 / devstral fails")
for t in T:
    if t['model'] in ('mistral-large','devstral') and not t['succ']:
        cs=[E.contexts_in(tt['feedback'],ann) for tt in t['turns'] if tt.get('feedback_source')=='operator' and tt.get('feedback')]
        print(t['model'],t['task'],t['var'],t['n'],cs)
print("== GEN subtypes")
for m in ORDER:
    c=C.Counter()
    for t in by(m):
        for tt,f in zip(t['turns'],t['fam']):
            if 'GEN' in f:
                v=tt.get('validation') if isinstance(tt.get('validation'),dict) else {}
                c[v.get('code')]+=1
    print(m,dict(c))
print("== top unknown cols weak")
c=C.Counter()
for t in W:
    for tt in t['turns']:
        e=(tt.get('execution') or {})
        if str(e.get('error_code'))=='1146': c[e.get('error')]+=1
print(c.most_common(8))
print("== M1 agg")
for m in ORDER:
    X=[t for t in by(m) if t['task']=='M1']
    sq=[s for t in X for s in t['sqls'] if s]
    print(m,"M1 sqls",len(sq),"noSUM",sum('sum(' not in s.lower() for s in sq),"SUMCASE",sum('sum(case' in re.sub(r'\s+','',s.lower()) for s in sq), "trials any noSUM", sum(any(s and 'sum(' not in s.lower() for s in t['sqls']) for t in X))
print("projects_data", sum('projects_data' in s for t in T for s in t['sqls']))
for m in ORDER:
    X=by(m); print(m,"sumcase all", sum('sum(case' in re.sub(r'\s+','',s.lower()) for t in X for s in t['sqls']), "of", sum(1 for t in X for s in t['sqls'] if s))
print("== AGG ctx by model")
repo={c['id']:c for c in json.load(open(HARNESS+"/feedback_repository.json"))['contexts']}
u=C.defaultdict(C.Counter)
for t in T:
    for tt in t['turns']:
        if tt.get('feedback_source')=='operator' and tt.get('feedback'):
            for c in E.contexts_in(tt['feedback'],ann):
                if cf[c] in('AGG','REL'): u[c][(t['model'],t['task'])]+=1
for c,v in sorted(u.items(),key=lambda x:-sum(x[1].values())):
    print(c,cf[c],repo[c]['error_description'],sum(v.values()),dict(v.most_common(6)))
