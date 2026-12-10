#!/usr/bin/env python3
"""Combine the pilot export (first 7 participants) with the later sessions (5 more)
and print the descriptive numbers used in the paper.

Usage: python3 tools/combine_all12.py <QubitLesson_Pilot_Data_*.zip> <study_data/<pull folder>> <out.csv>

Rescores every quiz from the raw logs (last non-empty answer per item) and checks
the total against the quiz app's own score. Never overwrites an existing file.
Standard library only.
"""
import csv, glob, json, os, statistics as st, zipfile, datetime, io, sys
if len(sys.argv) != 4:
    sys.exit(__doc__)
ZIP, NEWDIR, OUT = sys.argv[1:4]
if not ZIP.endswith('.zip') or not os.path.isdir(NEWDIR):
    sys.exit('first argument must be the pilot .zip, second the study_data pull folder')
if os.path.exists(OUT):
    sys.exit(f'refusing to overwrite existing file: {OUT}')
z=zipfile.ZipFile(ZIP); P='pilot_20261118\\'
kv=lambda s: dict(p.split("=",1) for p in s.split() if "=" in p)
rd=lambda text: list(csv.DictReader(io.StringIO(text)))
items=json.loads(z.read(P+'materials\\qiscit_items.json'))["items"]
key={i["number"]:(i["answer"],i["stretch"]) for i in items}
quiz={}  # (p,phase)->text
for n in z.namelist():
    b=n.split('\\')[-1]
    if '\\raw\\quiz\\' in n and b.endswith('.csv'): quiz[(b.split('_')[0], b.split('-')[1].split('_')[0])]=z.read(n).decode()
NEW=['P04','P05','P08','P09','P10']
for f in glob.glob(f'{NEWDIR}/quiz/P*_quiz-*.csv'):
    b=os.path.basename(f); p=b.split('_')[0]
    if p in NEW: quiz[(p,b.split('-')[1].split('_')[0])]=open(f).read()
sess={}
for n in z.namelist():
    b=n.split('\\')[-1]
    if ('\\raw\\quest\\' in n or '\\raw\\desktop\\' in n) and b.startswith('P'): sess[b.split('_')[0]]=z.read(n).decode()
for p in NEW:
    f=glob.glob(f'{NEWDIR}/{p}_C*.csv')[0]
    sess[p]=''.join(l for l in open(f) if ',quiz_' not in l)  # session rows only
T=lambda u: datetime.datetime.fromisoformat(u.replace('Z','+00:00'))
out=[]
for p in sorted(sess):
    rs=rd(sess[p]); cond=rs[0]['condition']; strat=rs[0]['stratum']
    ls=next(r for r in rs if r['event']=='lesson_start'); le=next(r for r in rs if r['event']=='lesson_end')
    boxes=[float(kv(r['fields'])['on_box']) for r in rs if r['event']=='box_next']
    corr=sum(kv(r['fields']).get('type')=='correct' for r in rs if r['event']=='feedback_shown')
    removals=sum(r['event']=='hmd_removed' for r in rs)
    sc={}
    for ph in ['pre','post']:
        q=rd(quiz[(p,ph)]); last={}; secs=[]
        for r in q:
            if r['event']=='quiz_answer':
                k=kv(r['fields'])
                if k.get('choice'): last[int(k['item'])]=k['choice']
        # time on items: per-item final seconds summed
        end=kv(next(r for r in q if r['event']=='quiz_end')['fields'])
        tot=sum(last.get(i)==a for i,(a,_) in key.items()); core=sum(last.get(i)==a for i,(a,s) in key.items() if not s)
        assert str(tot)==end['score'].split('/')[0], (p,ph)
        sc[ph]=(tot,core,float(end['seconds'])/60)
    out.append(dict(p=p,cond=cond,strat=strat,pre=sc['pre'][1],post=sc['post'][1],gain=sc['post'][1]-sc['pre'][1],
      pre_tot=sc['pre'][0],post_tot=sc['post'][0],lesson=(T(le['utc'])-T(ls['utc'])).total_seconds()/60,
      box=st.median(boxes),pred=corr,premin=sc['pre'][2],postmin=sc['post'][2],rem=removals,
      batch='pilot' if p not in NEW else 'new'))
w=csv.DictWriter(open(OUT,'x',newline=''),fieldnames=out[0].keys()); w.writeheader(); w.writerows(out)
for r in sorted(out,key=lambda r:(r['cond'],r['p'])): print({k:(round(v,1) if isinstance(v,float) else v) for k,v in r.items()})
def d(lbl,s):
    g=[r['gain'] for r in s]; sd=lambda v: st.stdev(v) if len(v)>1 else float('nan')
    print(f"{lbl} n={len(s)} pre {st.mean([r['pre'] for r in s]):.2f}({sd([r['pre'] for r in s]):.2f}) post {st.mean([r['post'] for r in s]):.2f}({sd([r['post'] for r in s]):.2f}) gain {st.mean(g):+.2f} sd {sd(g):.2f} mdn {st.median(g):+.1f} range {min(g)}..{max(g)} improved {sum(x>0 for x in g)}")
d('All',out)
for c in '123': d('C'+c,[r for r in out if r['cond']==c])
for s_ in ['math_literate','novice']: d(s_,[r for r in out if r['strat']==s_])
t=[r['lesson'] for r in out]; print('lesson mdn',st.median(t),min(t),max(t))
print('pred correct', sum(r['pred'] for r in out),'/',4*len(out))
for k in ['premin','postmin']: v=[r[k] for r in out]; print(k, round(st.median(v),1), round(min(v),1), round(max(v),1))
for c in '123': print('C'+c,'lesson mdn', round(st.median([r['lesson'] for r in out if r['cond']==c]),1))
