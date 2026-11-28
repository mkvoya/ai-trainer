import json,pathlib,csv,collections,hashlib
base=pathlib.Path(__file__).resolve().parents[1]
questions=json.loads((base/'data/questions-extracted.json').read_text())
answers=[]
for name in ['tf','single1','single2']:
 answers+=json.loads((base/f'data/{name}-answers.json').read_text())
assert len(answers)==750 and len({a['id'] for a in answers})==750
lookup={a['id']:a for a in answers}
def topic(q):
 n=q['number']
 if q['type']=='tf':
  ranges=[(13,'职业素养与伦理'),(30,'计算机与办公基础'),(50,'法律与信息安全'),(100,'数据采集与处理'),(160,'分类与机器学习'),(200,'数据标注与质检'),(250,'数据分析与 Excel')]
 else:
  ranges=[(25,'职业素养与伦理'),(60,'计算机与办公基础'),(100,'法律与信息安全'),(200,'数据采集与处理'),(320,'分类与机器学习'),(400,'数据标注与质检'),(500,'数据分析与 Excel')]
 return next(t for end,t in ranges if n<=end)
for q in questions:
 a=lookup[q['id']]
 if 'answer' in q:assert q['answer']==a['answer'],f'原卷答案变更: {q["id"]}'
 q.update(a);q['topic']=topic(q)
 assert q['answer'] in q['options'] or q['answer'] is None
 assert len(q['explanation'])>=20
 if q['answer'] is None:assert q.get('answerStatus')=='ambiguous' and q.get('caveat')
mock=json.loads((base/'data/mock-extracted.json').read_text())
byid={q['id']:q for q in questions}
for q in mock:assert byid[q['bankId']]['answer']==q['answer']
meta={'version':'1.0.0','preparedDate':'2026-11-28','count':750,'durationMinutes':90,'pointsPerQuestion':0.5,'originalIds':[q['bankId'] for q in mock],'counts':{'tf':250,'single':500},'ambiguousCount':sum(q['answer'] is None for q in questions),'caveatCount':sum(bool(q.get('caveat')) for q in questions),'sourceFiles':['第3部分-人工智能训练师_4级_理论知识复习题.docx','第5部分_人工智能训练师_4级_理论知识模拟试卷.docx']}
(base/'public/questions.json').write_text(json.dumps({'meta':meta,'questions':questions},ensure_ascii=False,indent=2))
def label(q,a):return '无唯一答案' if a is None else q['options'][a] if q['type']=='tf' else f'{a}. {q["options"][a]}'
with (base/'public/questions.csv').open('w',encoding='utf-8-sig',newline='') as f:
 w=csv.writer(f);w.writerow(['ID','题型','原题号','主题','题目','A/正确','B/错误','C','D','参考答案','答案来源','解析','辨析','实际概念答案','核对资料'])
 for q in questions:w.writerow([q['id'],'判断' if q['type']=='tf' else '单选',q['number'],q['topic'],q['text'],q['options'].get('A',q['options'].get('T','')),q['options'].get('B',q['options'].get('F','')),q['options'].get('C',''),q['options'].get('D',''),label(q,q['answer']),q['answerSource'],q['explanation'],q.get('caveat',''),label(q,q['conceptAnswer']) if 'conceptAnswer' in q else '', '\n'.join(q.get('sources',[]))])
md=['# 人工智能训练师（四级）题库与讲解','',f'完整收录复习题 750 道；模拟卷 200 道均在其中。{meta["ambiguousCount"]} 道无唯一解题不计分，{meta["caveatCount"]} 道附辨析。','', '答案来源标注为“模拟卷参考答案”的来自第5部分，其余为补充知识解答，并非官方答案。争议题保留原卷计分答案，并另列实际概念。原始题干与选项不改写。','']
for q in questions:
 md += [f'## {"判断题" if q["type"]=="tf" else "单选题"} {q["number"]}', '',q['text'],'']
 if q['type']=='single':md += [f'{k}. {v}' for k,v in q['options'].items()]+['']
 md += [f'**参考答案：{label(q,q["answer"])}**', '',f'来源：{q["answerSource"]}', '',q['explanation'],'']
 if q.get('caveat'):md += ['**题目辨析：** '+q['caveat'],'']
 if 'conceptAnswer' in q:md += ['按实际概念：'+label(q,q['conceptAnswer']),'']
 if q.get('sources'):md+=['核对资料：'+'；'.join(f'[资料{i+1}]({u})' for i,u in enumerate(q['sources'])),'']
(base/'public/question-bank.md').write_text('\n'.join(md))
(base/'data/audit.json').write_text(json.dumps({'meta':meta,'uniqueIds':len(byid),'originalAnswerMatches':len(mock),'answerDistribution':dict(collections.Counter(str(q['answer']) for q in questions)),'explanations':len(answers),'sourceTextSHA256':{f'part{i}.txt':hashlib.sha256((base/f'data/part{i}.txt').read_bytes()).hexdigest() for i in [3,5]}},ensure_ascii=False,indent=2))
print(json.dumps({k:v for k,v in meta.items() if k!='originalIds'},ensure_ascii=False,indent=2))
