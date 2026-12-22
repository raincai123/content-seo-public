"""python taxonomy.py plan.json result.xlsx [previous.xlsx]"""
import sys,json,html,re,unicodedata
from pathlib import Path
from openpyxl import Workbook,load_workbook
from openpyxl.styles import Font,PatternFill,Alignment
from openpyxl.utils import get_column_letter
from openpyxl.worksheet.datavalidation import DataValidation
src,dst,*old=sys.argv[1:]
if Path(dst).exists():raise SystemExit('请另存新文件')
data=json.loads(Path(src).read_text(encoding='utf8'))
def key(x):return ' '.join(unicodedata.normalize('NFKC',str(x)).casefold().split())
def terms(xs):
 d={}
 for x in xs:
  name=html.unescape(x['name'])
  if key(name) in d:raise ValueError('同名词项需先消歧 '+name)
  d[key(name)]=(name,str(int(x['id'])))
 return d
cats,tags=terms(data['categories']),terms(data['tags'])
manual={}
if old:
 for row in list(load_workbook(old[0],data_only=False)['文章分类'].values)[1:]:
  if row[0]!=data['site']:raise ValueError('站点不匹配')
  manual[str(row[1])]=row[7:10]
w=Workbook();s=w.active;s.title='文章分类'
def add(ws,values):
 ws.append([str(v) for v in values])
 for c in ws[ws.max_row]:c.data_type='s'
add(s,'网站 文章ID 标题 AI体裁 AI网站分类 AI标签 匹配依据 手动体裁 手动网站分类 手动标签 最终体裁 最终分类 分类ID 最终标签 已有标签ID 待建标签 保存目标 复核提示'.split())
seen=set()
for a in data['articles']:
 i=str(a['id'])
 if not i or i in seen:raise ValueError(i)
 seen.add(i)
 m=[str(v or '').strip() for v in manual.get(i,['','',''])]
 typ=m[0] or a['type']; cat=m[1] or a['category']; raw='；'.join(a['tags'])
 name,cid=cats.get(key(cat),(cat,''))
 picked={};ids=[];new=[]
 for t in re.split('[,，;；\n]',m[2] or raw):
  t=t.strip()
  if not t or t=='清空' or key(t) in picked:continue
  label,tid=tags.get(key(t),(t,''))
  picked[key(t)]=label
  if tid:ids.append(tid)
  else:new.append(label)
 notes=[]
 if not cid:notes.append('分类待核实')
 if new:notes.append('新标签仅建议')
 if any(m):notes.append('采用手动值')
 add(s,[data['site'],i,a['title'],a['type'],a['category'],raw,a['reason'],*m,typ,name,cid,'；'.join(picked),','.join(ids),'；'.join(new),'draft','；'.join(notes)])
v=w.create_sheet('网站词库');add(v,['分类名称','分类ID','已有标签','标签ID'])
from itertools import zip_longest
for c,t in zip_longest(cats.values(),tags.values(),fillvalue=('','')):add(v,[*c,*t])
if cats:
 dv=DataValidation(type='list',formula1=f'''INDIRECT("'网站词库'!$A$2:$A${len(cats)+1}")''',allow_blank=True)
 s.add_data_validation(dv);dv.add('I2:I'+str(max(2,s.max_row)))
for ws,widths in [(s,[24,16,44,24,26,35,45,21,26,36,24,26,12,36,16,36,15,26]),(v,[32,14,32,14])]:
 ws.freeze_panes='D2' if ws==s else 'A2';ws.auto_filter.ref=ws.dimensions
 for j,n in enumerate(widths,1):ws.column_dimensions[get_column_letter(j)].width=n
 for row in ws:
  ws.row_dimensions[row[0].row].height=32 if row[0].row==1 else 68
  for c in row:
   c.alignment=Alignment(wrap_text=True,vertical='center')
   if c.row==1:c.font=Font(color='FFFFFF',bold=True);c.fill=PatternFill('solid',fgColor='135360')
   elif ws==s and c.column in (8,9,10):c.fill=PatternFill('solid',fgColor='FFF1C2')
w.save(dst)
