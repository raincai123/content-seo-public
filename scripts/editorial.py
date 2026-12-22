import json,sys,re
from html.parser import HTMLParser
from pathlib import Path
from urllib.parse import urlsplit
def rank(url,cfg):
    p=urlsplit(url)
    h=(p.hostname or '').lower().rstrip('.')
    if not h or p.scheme not in ('http','https') or p.username is not None:return 'invalid'
    for group in ('blocked_domains','preferred_domains','neutral_forums'):
        for raw in cfg.get(group,[]):
            x=raw.strip().lower().strip('.')
            if x and (h==x or h.endswith('.'+x)):return group
    return 'review'
class Plan(HTMLParser):
    def __init__(self):
        super().__init__()
        self.parts=[];self.images=[];self.refs={};self.targets=set();self.stack=[]
        self.head={};self.temp=[];self.errors=[]
    def handle_starttag(self,t,attrs):
        a=dict(attrs)
        if 'id' in a:
            if a['id'] in self.targets:self.errors.append('Duplicate '+a['id'])
            self.targets.add(a['id'])
        if t not in 'area base br col embed hr img input link meta param source track wbr'.split():
            self.stack.append((t,a.get('id')))
        if re.fullmatch('h[1-6]',t):
            self.parts=[];self.temp=[]
        if t=='a' and a.get('href','').startswith('#'):
            for _,i in self.stack:
                if i:self.refs.setdefault(i,[]).append(a['href'][1:])
        if t=='img':
            ctx=' '.join(self.parts)
            shot='screenshot' in a.get('alt','').lower() or 'homepage' in a.get('alt','').lower()
            self.images.append(dict(n=len(self.images)+1,heading=list(self.head.values()),context=ctx,alt=a.get('alt',''),prompt='Capture actual website. Do not generate.' if shot else 'Documentary photograph, natural light, realistic materials and scale. No lettering, logos or overlays. Subject: '+a.get('alt','')+'. Context: '+ctx))
    def handle_data(self,d):
        if any(t in ['script','style','nav','figcaption','sup','footer'] for t,_ in self.stack):return
        if any(re.fullmatch('h[1-6]',t) for t,_ in self.stack):self.temp.append(d)
        if any(t in ['p','blockquote','li','td','th'] for t,_ in self.stack) and d.strip():self.parts.append(d.strip())
    def handle_endtag(self,t):
        if re.fullmatch('h[1-6]',t):
            self.head={k:v for k,v in self.head.items() if k<t}
            self.head[t]=''.join(self.temp).strip()
            self.parts=[self.head[t]]
        for n in range(len(self.stack)-1,-1,-1):
            if self.stack[n][0]==t:
                del self.stack[n:];break
    def check(self):
        pairs=[]
        for i,targets in self.refs.items():
            if not re.fullmatch(r'(?:c|src|cite-?)\d+(?:-\w+)?',i):continue
            for dest in targets:
                pairs.append([i,dest])
                if dest not in self.targets or i not in self.refs.get(dest,[]):self.errors.append(i+' missing backlink')
        return dict(images=self.images,footnotes=pairs,errors=self.errors)
if __name__=='__main__':
    mode,path,*opts=sys.argv[1:]
    if mode=='filter':
        cfg=json.loads((Path(opts[0]) if opts else Path(__file__).resolve().parents[1]/'references/source-settings.json').read_text(encoding='utf8'))
        data={u:rank(u,cfg) for u in json.loads(Path(path).read_text(encoding='utf8'))}
    elif mode=='plan':
        p=Plan();p.feed(Path(path).read_text(encoding='utf8'));data=p.check()
    else:raise SystemExit('plan | filter')
    print(json.dumps(data,ensure_ascii=False,indent=2))
