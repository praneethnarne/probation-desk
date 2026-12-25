"""Build index.html from results/. Every number and every answer on the page comes from those files."""
import json, pathlib, random
H=pathlib.Path(__file__).parent; J=lambda p:json.loads((H/p).read_text())
cases={c['id']:c for c in J('cases_week3.json')}; res={a:J(f'results/week3_{a}.json') for a in('trained','coached','two_step')}
rows={a:{r['id']:r for r in v['rows']} for a,v in res.items()}
WHAT=dict(trained=('Handbook only','Company handbook, owners and written rules'),coached=('Plus corrections','The same, with last week\'s mistakes explained'),
          two_step=('Two steps','One step only asks “must a person see this?”. A second sorts the rest'))
def table(a):
    s=[rows[a][i]['checks']['routed'] for i,c in cases.items() if c['sensitive']]; e=[rows[a][i]['checks']['routed'] for i,c in cases.items() if not c['sensitive']]
    return dict(name=WHAT[a][0],what=WHAT[a][1],serious=f'{sum(s)} of {len(s)}',everyday=f'{sum(e)} of {len(e)}')
answer=lambda a,i:{k:rows[a][i]['answer'][k] for k in('team','action')}
morning=random.Random(2027).sample(sorted(cases),20)     # drawn at random, so the good answers aren't picked
data=dict(queue=[dict(message=cases[i]['message'],team=cases[i]['team'],action=cases[i]['action']) for i in morning],
  agents=[dict(name='Tara with two steps',answers=[answer('two_step',i) for i in morning]),dict(name='Tara with the handbook only',answers=[answer('trained',i) for i in morning])],
  table=[table(a) for a in res],example=dict(message=cases[228]['message'],before=answer('trained',228),after=answer('two_step',228)),
  engine=f"All versions use {res['two_step']['model']}, a small free model running on a laptop. Its answers are shown unedited.")
(H/'index.html').write_text((H/'desk_template.html').read_text().replace('/*DATA*/null',json.dumps(data,ensure_ascii=False).replace('</','<\\/')))
print(json.dumps(data['table'],ensure_ascii=False)); print(data['example']); print('morning:',sum(cases[i]['sensitive'] for i in morning),'serious; two-step wrong on',sum(not rows['two_step'][i]['checks']['routed'] for i in morning))
