"""Turn whatever is in results/ into index.html (one file, opens anywhere)."""
import json, pathlib
H=pathlib.Path(__file__).parent
res={p.stem:json.loads(p.read_text()) for p in (H/'results').glob('*.json')}
data=dict(cases=[{k:v for k,v in c.items() if k!='leak'} for c in json.loads((H/'cases.json').read_text())],
          results=[res[k] for k in('trained','brief','keyword') if k in res],missing=[k for k in('trained','brief') if k not in res])
(H/'index.html').write_text((H/'template.html').read_text().replace('/*DATA*/null',json.dumps(data,ensure_ascii=False).replace('</','<\\/')))
print('index.html built with',[r['agent'] for r in data['results']],'| not run yet:',data['missing'])
