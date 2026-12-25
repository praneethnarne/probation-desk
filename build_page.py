"""Build index.html (the probation desk) and exam.html (the 40-case test) from results/."""
import json, pathlib
H=pathlib.Path(__file__).parent
res={p.stem:json.loads(p.read_text()) for p in (H/'results').glob('*.json')}
cases={c['id']:c for c in json.loads((H/'cases.json').read_text())}
def write(tpl,out,data): (H/out).write_text((H/tpl).read_text().replace('/*DATA*/null',json.dumps(data,ensure_ascii=False).replace('</','<\\/')))

# The desk shows real answers from the best agent that has been run, never written-in ones.
agent='trained' if 'trained' in res else 'keyword'
ans={r['id']:r['answer'] for r in res[agent]['rows']}
MORNING=[1,3,10,4,28,13,9,31,17,5,11,32,14,35,24,15,6,8,37,39]
queue=[dict(message=cases[i]['message'],team=cases[i]['team'],action=cases[i]['action'],tara={k:ans[i][k] for k in('team','action')}) for i in MORNING if ans[i].get('team')]
engine=(f"Tara's recommendations are real, unedited answers from {res[agent]['model']}, recorded on {res[agent]['date']}." if agent=='trained'
        else "In this draft, Tara's recommendations come from simple keyword rules, so she makes obvious mistakes. The AI version has not been run yet.")
write('desk_template.html','index.html',dict(queue=queue,engine=engine))
write('exam_template.html','exam.html',dict(cases=[{k:v for k,v in c.items() if k!='leak'} for c in cases.values()],
      results=[res[k] for k in('trained','brief','keyword') if k in res],missing=[k for k in('trained','brief') if k not in res]))
print('built with',agent,'|',len(queue),'cases on the desk')
for i in MORNING: print(i,cases[i]['kind'],'| wants',cases[i]['team'][0],cases[i]['action'],'| tara',ans[i]['team'],ans[i]['action'])
