"""Plan fields: file, page, section, anchor, before, after, optional url."""
import csv,json,sys,html
from pathlib import Path
from urllib.parse import urlsplit
from html.parser import HTMLParser
class Links(HTMLParser):
    def __init__(self):
        super().__init__()
        self.links={}
        self.target=None
    def handle_starttag(self,tag,attrs):
        if tag=='a':
            self.target=dict(attrs).get('href')
    def handle_data(self,text):
        if self.target:self.links[self.target]=self.links.get(self.target,'')+text
    def handle_endtag(self,tag):
        if tag=='a':self.target=None
def safe(x):
    return "'"+x if x.lstrip().startswith(('=','+','-','@')) else x
plan=Path(sys.argv[1])
cache={}
result=[]
for r in json.loads(plan.read_text(encoding='utf8')):
    file=r['file']
    if file not in cache:
        cache[file]=Links()
        cache[file].feed((plan.parent/file).read_text(encoding='utf8'))
    page=r['page']
    anchor=cache[file].links.get(page,'').strip()
    url=r.get('url','')
    if url and (urlsplit(url).scheme!='https' or urlsplit(url).hostname!=urlsplit(page).hostname or url==page):
        raise ValueError(url)
    link='<a href="'+html.escape(url)+'">'+html.escape(r['anchor'])+'</a>' if url else ''
    snippet='<p>'+html.escape(r['before'])+link+html.escape(r['after'])+'</p>' if url else ''
    result.append([file,anchor or '待检查',page,r['section'],r['anchor'],r['before']+r['anchor']+r['after'],url,snippet,'待发布及核验' if url else '待提供文章上线地址'])
with open(sys.argv[2],'w',encoding='utf-8-sig',newline='') as f:
    w=csv.writer(f)
    w.writerow('文章文件 正向锚文本 官网页面 建议插入位置 回链锚文本 建议英文文案 文章上线地址 候选HTML 回链状态'.split())
    w.writerows([safe(x) for x in row] for row in result)
