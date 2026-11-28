import re,json,pathlib,zipfile,xml.etree.ElementTree as E
BASE=pathlib.Path(__file__).resolve().parents[1]
import argparse
parser=argparse.ArgumentParser()
parser.add_argument('--source-dir',type=pathlib.Path)
args=parser.parse_args()
if args.source_dir:
 for part in [3,5]:
  source=next(args.source_dir.glob(f'第{part}部分*.docx'))
  with zipfile.ZipFile(source) as z:root=E.fromstring(z.read('word/document.xml'))
  ns={'w':'http://schemas.openxmlformats.org/wordprocessingml/2006/main'}
  lines=[''.join(t.text or '' for t in para.findall('.//w:t',ns)) for para in root.findall('.//w:p',ns)]
  (BASE/f'data/part{part}.txt').write_text('\n'.join(lines))
def parse(part):
 lines=(BASE/f'data/part{part}.txt').read_text().splitlines();out=[];q=None;mode='tf'
 for s in lines:
  if '试卷答案' in s: break
  if ('单选题' in s and '选择' in s):mode='single'
  m=re.match(r'^\(\s*\)\s*(\d+)\.\s*(.*)',s) if mode=='tf' else re.match(r'^(\d+)\.\s*(.*)',s)
  if m:
   q={'id':f'p{part}-{mode}-{m[1]}','part':part,'number':int(m[1]),'type':mode,'text':m[2],'options':{'T':'正确','F':'错误'} if mode=='tf' else {}};out.append(q)
  elif q and (m:=re.match(r'^[（(]([ABCD])[）)]\s*(.*)',s)):q['options'][m[1]]=m[2]
 return out
qs=parse(3); sim=parse(5)
text=(BASE/'data/part5.txt').read_text(); tf=re.findall(r'[（(]([√×])[）)]',text.split('判断题参考答案')[1].split('单选题参考答案')[0]); abc=''.join(re.findall(r'[A-D]',text.split('单选题参考答案')[1]));assert len(tf)==50 and len(abc)==150
for q in sim:q['answer']=({'√':'T','×':'F'}[tf[q['number']-1]] if q['type']=='tf' else abc[q['number']-1]);q['answerSource']='模拟卷参考答案'
def norm(t):return re.sub(r'[\s（）()，,。.]','',t)
lookup={(q['type'],norm(q['text'])):q for q in qs}
for q in sim:
 orig=lookup.get((q['type'],norm(q['text'])))
 if orig and orig['options']==q['options']:
  orig['answer']=q['answer'];orig['answerSource']=q['answerSource'];q['bankId']=orig['id']
for q in qs:q.setdefault('answerSource','知识解答（非原文答案）')
(BASE/'data/questions-extracted.json').write_text(json.dumps(qs,ensure_ascii=False,indent=2))
(BASE/'data/mock-extracted.json').write_text(json.dumps(sim,ensure_ascii=False,indent=2))
print('bank',len(qs),'mock',len(sim),'matched',sum('bankId' in q for q in sim))
for name,subset in [('tf',qs[:250]),('single1',qs[250:500]),('single2',qs[500:])]:
 (BASE/f'data/{name}-work.json').write_text(json.dumps(subset,ensure_ascii=False,indent=2))
