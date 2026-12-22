import csv,sys,json,math
from collections import Counter
mode,path=sys.argv[1:]
if mode not in ('seo','geo'): raise SystemExit('seo|geo input.csv')
with open(path,encoding='utf-8-sig',newline='') as f:
    rows=list(csv.DictReader(f))
if not rows: raise SystemExit('没有数据')
seen=set()
out={'rows':len(rows)}
groups=Counter()
evidence=[]
clicks=views=linked=checked=0
skip=[]
for r in rows:
    i=r['id'].strip()
    if not i or i in seen: raise ValueError('invalid id '+i)
    seen.add(i)
    if mode=='seo':
        c,n=int(r['clicks']),int(r['impressions'])
        p=float(r['position']) if r.get('position','').strip() else None
        if not 0<=c<=n or (p is not None and (not math.isfinite(p) or p<=0)): raise ValueError(i)
        clicks+=c
        views+=n
        evidence.append(dict(id=i,query=r['query'],clicks=c,impressions=n,ctr=c/n if n else None,position=p))
    else:
        a,b,h=[r[k].strip() for k in ('own','rival','official')]
        if any(x not in ('','0','1') for x in (a,b,h)):raise ValueError(i)
        if not r['answer'].strip() or not r['question'].strip():
            skip.append(i)
            continue
        if h:
            checked+=1
            linked+=int(h)
        if not a or not b:
            skip.append(i)
            continue
        label={'00':'neither','01':'rival','10':'own','11':'both'}[a+b]
        groups[label]+=1
        evidence.append(dict(id=i,group=label))
if mode=='seo':
    out.update(clicks=clicks,impressions=views,ctr=clicks/views if views else None)
    evidence.sort(key=lambda x:-x['impressions'])
else:
    n=sum(groups.values())
    out.update(groups=groups,classified=n,unclassified_ids=skip,own_rate=(groups['both']+groups['own'])/n if n else None,official_count=linked,official_checked=checked,official_rate=linked/checked if checked else None)
print(json.dumps(dict(out,evidence=evidence),ensure_ascii=False))
