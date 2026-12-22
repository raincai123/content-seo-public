"""python topics.py input.txt|input.xlsx output.xlsx [review.json]"""
import sys,json,re,unicodedata
from pathlib import Path
from openpyxl import Workbook,load_workbook
from openpyxl.worksheet.datavalidation import DataValidation
from openpyxl.styles import Font,PatternFill
from openpyxl.utils import get_column_letter
src,dst,*args=sys.argv[1:]
assert Path(src).resolve()!=Path(dst).resolve()
classes=['纯B','BC结合','纯C']
headers=['话题','AI分类','手动分类','最终分类','排期','归并到','判断依据','来源']
types=['公司供应商', '产品推荐', '品牌排行', '产品种类', '采购渠道', '替代方案', '配件推荐', '技巧', '常见错误', '行业误区', '注意事项', '行业秘密', '专业术语', '原因分析', '解决方案', '故障排查', '检查清单', '问题清单', '应用场景', '项目案例', '创意灵感', '优势盘点', '行业趋势', '数据统计', '行业资源']
headers+=['推荐体裁','推荐列表细分类','体裁理由','手动体裁','最终体裁','列表细分类']
def inputs():
    if src.lower().endswith('.txt'):
        for i,s in enumerate(Path(src).read_text(encoding='utf-8-sig').splitlines(),1):
            yield [s,'','','','','','',str(i)]+['']*4
        return
    book=load_workbook(src,read_only=True,data_only=True)
    for sheet in ([book['话题库']] if '话题库' in book else book):
        index=0
        for i,row in enumerate(sheet.values,1):
            values=['' if x is None else str(x).strip() for x in row]
            if i==1:
                labels=['话题','关键词','选题','主题','topic','keyword']
                index=next((k for k,v in enumerate(values) if v.lower() in labels),0)
                if values and values[index].lower() in labels:
                    names=values
                    continue
                names=[]
            if values:
                data=dict(zip(names,values))
                yield [values[index]]+[data.get(h,'') for h in headers[1:7]]+[data.get('来源') or f'{sheet.title}!{i}']+[data.get(h,'') for h in headers[8:12]]
review=json.loads(Path(args[0]).read_text(encoding='utf8')) if args else {}
rows=[]
seen={}
for r in inputs():
    s=r[0]=r[0].strip()
    if not s: continue
    key=re.sub(r'\s+',' ',unicodedata.normalize('NFKC',s).casefold()).rstrip('?!。')
    a=review.get(s,{})
    if '分类' in a:r[1]=a['分类']
    if '依据' in a:r[6]=a['依据']
    if key in seen:r[5]=seen[key]
    else:
        seen[key]=s
        r[5]=a.get('归并到',r[5])
    if r[2] and r[2] not in classes:raise ValueError(r[2])
    r[3]=r[2] or r[1] or '待分类'
    if r[3] not in classes+['待分类']:raise ValueError(r[3])
    r[8]=a.get('体裁',r[8])
    r[9]=a.get('列表细分类',r[9]) if r[8]=='列表型' else ''
    r[10]=a.get('体裁理由',r[10])
    if r[8] not in ('','问答型','列表型') or r[9] not in ['']+types or r[11] not in ['','问答型']+types:raise ValueError(s)
    kind=('问答型' if r[11]=='问答型' else '列表型') if r[11] else r[8]
    r.extend([kind or '待判断',(r[11] or r[9] or '待细分') if kind=='列表型' else ''])
    rows.append(r)
if not rows:raise ValueError('空输入')
main={r[0]:r for r in rows if not r[5]}
for r in rows:
    if r[5]:
        if r[5] not in main:raise ValueError('请直接归并到保留话题 '+r[5])
        if not r[2]:r[3]=main[r[5]][3]
        if not r[11]:r[12:]=main[r[5]][12:]
        r[4]='重复'
    else:r[4]={'纯C':'延后','待分类':'待分类'}.get(r[3],'优先')
rows.sort(key=lambda r:['优先','延后','待分类','重复'].index(r[4]))
w=Workbook()
ws=w.active
ws.title='话题库'
for i,r in enumerate([headers]+rows,1):
    for j,x in enumerate(r,1):
        c=ws.cell(i,j,x)
        c.data_type='s'
        if i==1:
            c.font=Font(color='FFFFFF',bold=True)
            c.fill=PatternFill('solid',fgColor='144863')
        elif j in (3,12):c.fill=PatternFill('solid',fgColor='FFF1CA')
        elif j==5:c.fill=PatternFill('solid',fgColor={'优先':'CBF3E1','延后':'FFE7CA'}.get(x,'E9EEF4'))
for i,n in enumerate([48,14,14,14,14,48,48,22,15,21,60,20,15,20],1):ws.column_dimensions[get_column_letter(i)].width=n
ws.freeze_panes='B2'
ws.auto_filter.ref=ws.dimensions
dv=DataValidation(type='list',formula1='"'+','.join(classes)+'"',allow_blank=True,showErrorMessage=True)
ws.add_data_validation(dv)
dv.add(f'C2:C{len(rows)+1}')
fmt=DataValidation(type='list',formula1='"'+','.join(['问答型']+types)+'"',allow_blank=True,showErrorMessage=True)
ws.add_data_validation(fmt)
fmt.add(f'L2:L{len(rows)+1}')
w.save(dst)
print(len(rows),len(main))
