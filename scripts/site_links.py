"""Read-only public sitemap inventory. python site_links.py https://example.com/sitemap.xml inventory.json"""
import sys,json,subprocess,urllib.parse as U,urllib.robotparser as R,xml.etree.ElementTree as ET,re,time
from html.parser import HTMLParser
from concurrent.futures import ThreadPoolExecutor
seed,dst=sys.argv[1:3]
origin=U.urlsplit(seed).netloc
def allowed(u):
 p=U.urlsplit(u)
 return p.scheme=='https' and p.netloc==origin and not p.query and not re.search(r'/wp-admin|/wp-login|/logout|/checkout|/cart/|/feed/',p.path)
def get(u):
 if not allowed(u) or (robot and not robot.can_fetch('ContentLinkReview',u)):raise ValueError('excluded')
 time.sleep(.25)
 return subprocess.check_output(['curl','-fsS','--max-time','12','--max-filesize','4000000','-A','ContentLinkReview','--',u],stderr=subprocess.DEVNULL).decode('utf8','replace')
robot=None
raw=get('https://'+origin+'/robots.txt')
robot=R.RobotFileParser();robot.parse(raw.splitlines())
seen=set()
def sitemap(u):
 if u in seen:return []
 seen.add(u)
 root=ET.fromstring(get(u))
 links=[x.text.strip() for x in root.findall('./*/{*}loc')]
 return sum([sitemap(x) for x in links],[]) if root.tag.endswith('sitemapindex') else links
class Parse(HTMLParser):
 def __init__(self,u):
  super().__init__();self.u=u;self.main=0;self.skip=0;self.tags=[];self.parts=[];self.links=set();self.canon='';self.no=False
 def handle_starttag(self,t,attrs):
  a=dict(attrs)
  if t=='meta' and a.get('name')=='robots':self.no='noindex' in a.get('content','').lower()
  if t=='link' and a.get('rel')=='canonical':self.canon=U.urljoin(self.u,a.get('href',''))
  if t=='main':self.main+=1
  if t in ['nav','footer','script','style','aside']:self.skip+=1
  if self.main and not self.skip:
   if t in ['h1','h2','h3','p','li']:self.tags.append(t);self.parts.append([t,''])
   if t=='a' and a.get('href'):
    x=U.urljoin(self.u,a['href']).split('#')[0]
    if allowed(x) and x!=self.u:self.links.add(x)
 def handle_endtag(self,t):
  if t=='main':self.main-=1
  if t in ['nav','footer','script','style','aside']:self.skip-=1
  if self.tags and t==self.tags[-1]:self.tags.pop()
 def handle_data(self,s):
  if self.main and not self.skip and self.tags:self.parts[-1][1]+=s
def read(u):
 try:
  p=Parse(u);p.feed(get(u))
  parts=[[k,' '.join(v.split())] for k,v in p.parts if v.strip()]
  status='noindex' if p.no else 'canonical' if p.canon and p.canon!=u else 'ok' if parts else 'review'
  return dict(url=u,status=status,canonical=p.canon,links=sorted(p.links),parts=parts)
 except Exception as e:return dict(url=u,status=str(e))
urls=list(dict.fromkeys(sitemap(seed)))
if not urls:raise SystemExit("No URLs: check sitemap URL and redirects")
with ThreadPoolExecutor(4) as pool:pages=list(pool.map(read,urls))
index={p['url']:p for p in pages if p['status']=='ok'}
for u,p in index.items():
 p['backlinks']=[v for v,q in index.items() if u in q['links']]
 p['mutual']=sorted(set(p['links'])&set(p['backlinks']))
json.dump(pages,open(dst,'w'),ensure_ascii=False)
print(len(pages),len(index))
